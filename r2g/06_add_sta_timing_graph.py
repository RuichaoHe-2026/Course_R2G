#!/usr/bin/env python3
"""把完整OpenSTA/SDF时序子图加入v4四阶段异构图。

v4的综合网表Pin保持不变；v6增加布线后STA Pin/Port节点、唯一Cell/Net Arc、
四通道延时标签，以及path_id到arc_id的有序出现关系。这样不会因收缩CTS/布线
插入单元而丢失物理时序弧，也不会在多条代表路径之间复制同一物理弧。

对正式Route图，本步骤还会直接把CTS阶段可用的STA节点输入特征写入
sta_pin/sta_port.x。最终只保存一次Route heterograph.pt，不需要独立第07步，
也不会生成重复的cts_to_route图。
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.util
import json
import math
import re
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Iterator

import torch
import sta_slew_quality as SQ


ROOT = Path(__file__).resolve().parent


STAGES = ("floorplan", "placement", "cts", "route")
CHANNELS = ("early_rise", "early_fall", "late_rise", "late_fall")
NODE_QUANTITIES = ("arrival", "required", "slack", "slew")
NODE_Y_SCHEMA = [
    f"{channel}_{quantity}_ns"
    for quantity in NODE_QUANTITIES
    for channel in CHANNELS
]
ARC_Y_SCHEMA = [f"{channel}_delay_ns" for channel in CHANNELS]
PATH_CHANNEL_ID = {name: index for index, name in enumerate(CHANNELS)}
PATH_REPORT_DEFAULTS = {
    "early_rise": "paths_early_rise.rpt",
    "early_fall": "paths_early_fall.rpt",
    "late_rise": "paths_late_rise.rpt",
    "late_fall": "paths_late_fall.rpt",
}
NUMBER = r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?"
PAIR_RE = re.compile(
    rf"\br\s+({NUMBER}):({NUMBER})\s+f\s+({NUMBER}):({NUMBER})"
)
SLEW_RE = re.compile(
    rf"\^\s+({NUMBER}):({NUMBER})\s+v\s+({NUMBER}):({NUMBER})"
)
START_RE = re.compile(r"^Startpoint:\s+(\S+)", re.MULTILINE)
END_RE = re.compile(r"^Endpoint:\s+(\S+)", re.MULTILINE)
TYPE_RE = re.compile(r"^Path Type:\s+(max|min)\s*$", re.MULTILINE)
SLACK_RE = re.compile(
    rf"^\s*({NUMBER})\s+slack(?:\s+\((?:MET|VIOLATED)\))?\s*$",
    re.MULTILINE,
)
POINT_RE = re.compile(
    rf"^\s*(?P<values>{NUMBER}(?:\s+{NUMBER})*)"
    rf"\s+[\^v]\s+(?P<name>\S+)\s+\([^()]*\)\s*$"
)
INTERCONNECT_RE = re.compile(
    r"\(INTERCONNECT\s+(\S+)\s+(\S+)\s+"
    r"(\([^()]*\))(?:\s+(\([^()]*\)))?"
)
IOPATH_RE = re.compile(
    r"\(IOPATH\s+(?:\((?:posedge|negedge)\s+)?"
    r"([^\s\)]+)\)?\s+([^\s\)]+)\s+"
    r"(\([^()]*\))(?:\s+(\([^()]*\)))?"
)


@dataclass(frozen=True)
class Point:
    name: str
    delay_ns: float
    arrival_ns: float


@dataclass
class Arc:
    arc_id: int
    arc_type: str
    src: str
    dst: str
    values: list[float]
    valid: list[bool]
    instance_name: str = ""
    cell_type: str = ""
    role: str = "wire"
    variant_count: int = 1


def canonical_name(value: str) -> str:
    clean = value.strip()
    clean = clean.replace(r"\.", ".").replace(r"\[", "[").replace(r"\]", "]")
    clean = clean.replace("\\", "")
    return clean.replace("/", ".")


def canonical_point(value: str) -> str:
    clean = value.strip()
    clean = clean.replace(r"\.", ".").replace(r"\[", "[").replace(r"\]", "]")
    clean = clean.replace("\\", "")
    if "/" not in clean:
        return clean
    instance, pin = clean.rsplit("/", 1)
    return f"{instance.replace('/', '.')}/{pin}"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def resolve_path(config_path: Path, value: str) -> Path:
    path = Path(value)
    return path.resolve() if path.is_absolute() else (config_path.parent / path).resolve()


def output_root(config_path: Path, cfg: dict[str, Any]) -> Path:
    return resolve_path(config_path, str(cfg["output_dir"]))


def atomic_torch_save(value: Any, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, suffix=".tmp", delete=False) as handle:
        temporary = Path(handle.name)
    try:
        torch.save(value, temporary)
        temporary.replace(path)
    finally:
        if temporary.exists():
            temporary.unlink()


def load_cts_feature_helpers() -> Any:
    """加载CTS特征实现；它是辅助模块，不是独立流水线步骤。"""

    path = ROOT / "cts_sta_feature_helpers.py"
    spec = importlib.util.spec_from_file_location("r2g_v6_cts_sta_features", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"无法加载CTS STA特征函数: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write_csv(path: Path, rows: list[dict[str, Any]], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    temporary.replace(path)


def report_blocks(path: Path) -> Iterator[str]:
    lines: list[str] = []
    with path.open(encoding="utf-8", errors="replace") as stream:
        for line in stream:
            if line.startswith("Startpoint:") and lines:
                yield "".join(lines)
                lines = []
            if lines or line.startswith("Startpoint:"):
                lines.append(line)
    if lines:
        yield "".join(lines)


def path_points(block: str) -> tuple[str, str, float, list[Point]] | None:
    start = START_RE.search(block)
    end = END_RE.search(block)
    path_type = TYPE_RE.search(block)
    slack = SLACK_RE.search(block)
    if not all((start, end, path_type, slack)):
        return None
    all_points: list[Point] = []
    for line in block.splitlines():
        if "data arrival time" in line:
            break
        match = POINT_RE.match(line)
        if not match:
            continue
        values = [float(value) for value in match.group("values").split()]
        if len(values) >= 2:
            all_points.append(
                Point(canonical_point(match.group("name")), values[-2], values[-1])
            )
    start_name = canonical_point(start.group(1))
    end_name = canonical_point(end.group(1))
    end_indices = [
        index
        for index, point in enumerate(all_points)
        if point.name == end_name or point.name.startswith(end_name + "/")
    ]
    if not end_indices:
        return None
    end_index = end_indices[-1]
    start_indices = [
        index
        for index, point in enumerate(all_points[:end_index])
        if point.name == start_name or point.name.startswith(start_name + "/")
    ]
    if not start_indices:
        return None
    selected = all_points[start_indices[-1] : end_index + 1]
    return path_type.group(1), end_name, float(slack.group(1)), selected


def aggregate(values: list[list[float]], quantity: str) -> list[float]:
    if not values:
        return [math.nan] * 4
    columns = list(zip(*values))
    if quantity == "slack":
        return [min(column) for column in columns]
    return [min(columns[0]), min(columns[1]), max(columns[2]), max(columns[3])]


def parse_pin_timing(path: Path) -> tuple[dict[str, dict[str, list[float]]], set[str], dict[str, Any]]:
    records: dict[str, dict[str, list[list[float]]]] = {}
    ports: set[str] = set()
    current = ""
    section = ""
    kind = ""
    complete = False
    with path.open(encoding="utf-8", errors="replace") as stream:
        for raw in stream:
            line = raw.strip()
            begin = re.match(r"@@(PIN|PORT)_BEGIN\s+(.+)$", line)
            if begin:
                kind = begin.group(1).lower()
                current = canonical_point(begin.group(2))
                if kind == "port":
                    ports.add(current)
                records.setdefault(current, {name: [] for name in NODE_QUANTITIES})
                section = ""
                continue
            if line == "@@R2G_PIN_EXPORT_COMPLETE":
                complete = True
            if line in {"@@ARRIVAL", "@@REQUIRED", "@@SLACK", "@@SLEW"}:
                section = line[2:].lower()
                continue
            if line.startswith("@@"):
                if "_END " in line:
                    current = ""
                    section = ""
                continue
            if not current or not section:
                continue
            match = SLEW_RE.search(line) if section == "slew" else PAIR_RE.search(line)
            if match:
                early_rise, late_rise, early_fall, late_fall = map(float, match.groups())
                records[current][section].append(
                    [early_rise, early_fall, late_rise, late_fall]
                )
    if not complete:
        raise ValueError(f"pin timing报告没有完成标记: {path}")
    flattened = {
        name: {
            quantity: aggregate(samples, quantity)
            for quantity, samples in quantities.items()
        }
        for name, quantities in records.items()
    }
    return flattened, ports, {
        "record_count": len(flattened),
        "port_count": len(ports),
        "source": str(path),
        "sha256": sha256(path),
    }


def triplet(value: str) -> tuple[float, float, float]:
    parts = value.strip()[1:-1].split(":")
    numbers = [float(part) for part in parts if part != ""]
    if not numbers:
        return math.nan, math.nan, math.nan
    if len(numbers) == 1:
        return numbers[0], numbers[0], numbers[0]
    if len(numbers) == 2:
        return numbers[0], numbers[0], numbers[1]
    return numbers[0], numbers[1], numbers[-1]


def conservative_merge(old: list[float], new: list[float]) -> list[float]:
    merged: list[float] = []
    for index, (left, right) in enumerate(zip(old, new)):
        finite = [value for value in (left, right) if math.isfinite(value)]
        if not finite:
            merged.append(math.nan)
        elif index < 2:
            merged.append(min(finite))
        else:
            merged.append(max(finite))
    return merged


def parse_edge_roles(path: Path | None) -> dict[tuple[str, str], str]:
    if path is None or not path.is_file():
        return {}
    roles: dict[tuple[str, str], str] = {}
    source = ""
    with path.open(encoding="utf-8", errors="replace") as stream:
        for raw in stream:
            line = raw.strip()
            marker = re.match(r"@@SOURCE_(?:PIN|PORT)_BEGIN\s+(.+)$", line)
            if marker:
                source = canonical_point(marker.group(1))
                continue
            if line.startswith("@@SOURCE_"):
                source = ""
                continue
            edge = re.match(r"(\S+)\s+->\s+(\S+)\s+(.+)$", line)
            if not source or not edge or edge.group(1) in {"^", "v"}:
                continue
            target_raw, role = edge.group(2), edge.group(3).strip()
            if role == "wire":
                target = canonical_point(target_raw)
            elif "/" in source:
                target = f"{source.rsplit('/', 1)[0]}/{canonical_name(target_raw)}"
            else:
                continue
            roles[(source, target)] = role
    return roles


def parse_sdf(path: Path, roles: dict[tuple[str, str], str]) -> tuple[list[Arc], dict[str, Any]]:
    arcs_by_key: dict[tuple[str, str, str], Arc] = {}
    current_instance = ""
    current_cell_type = ""
    parsed_interconnect = 0
    parsed_iopath = 0
    with path.open(encoding="utf-8", errors="replace") as stream:
        for raw in stream:
            line = raw.strip()
            cell_type = re.match(r"\(CELLTYPE\s+\"([^\"]+)\"\)", line)
            if cell_type:
                current_cell_type = cell_type.group(1)
                continue
            instance = re.match(r"\(INSTANCE(?:\s+(.+?))?\)", line)
            if instance:
                current_instance = canonical_name(instance.group(1) or "")
                continue
            match = INTERCONNECT_RE.search(line)
            arc_type = "net"
            if match:
                src = canonical_point(match.group(1))
                dst = canonical_point(match.group(2))
                rise = triplet(match.group(3))
                fall = triplet(match.group(4)) if match.group(4) else rise
                parsed_interconnect += 1
                instance_name = ""
                cell_name = ""
                role = "wire"
            else:
                match = IOPATH_RE.search(line)
                if not match or not current_instance:
                    continue
                src = f"{current_instance}/{canonical_name(match.group(1))}"
                dst = f"{current_instance}/{canonical_name(match.group(2))}"
                rise = triplet(match.group(3))
                fall = triplet(match.group(4)) if match.group(4) else rise
                parsed_iopath += 1
                arc_type = "cell"
                instance_name = current_instance
                cell_name = current_cell_type
                role = roles.get((src, dst), "cell_iopath")
            values = [rise[0], fall[0], rise[-1], fall[-1]]
            key = (arc_type, src, dst)
            if key in arcs_by_key:
                arc = arcs_by_key[key]
                arc.values = conservative_merge(arc.values, values)
                arc.valid = [math.isfinite(value) for value in arc.values]
                arc.variant_count += 1
            else:
                arcs_by_key[key] = Arc(
                    arc_id=-1,
                    arc_type=arc_type,
                    src=src,
                    dst=dst,
                    values=values,
                    valid=[math.isfinite(value) for value in values],
                    instance_name=instance_name,
                    cell_type=cell_name,
                    role=role,
                )
    arcs = list(arcs_by_key.values())
    for arc_id, arc in enumerate(arcs):
        arc.arc_id = arc_id
    if not arcs or not parsed_interconnect or not parsed_iopath:
        raise ValueError(
            f"SDF没有形成完整Cell/Net Arc: interconnect={parsed_interconnect}, "
            f"iopath={parsed_iopath}"
        )
    return arcs, {
        "source": str(path),
        "sha256": sha256(path),
        "raw_interconnect_count": parsed_interconnect,
        "raw_iopath_count": parsed_iopath,
        "unique_net_arc_count": sum(arc.arc_type == "net" for arc in arcs),
        "unique_cell_arc_count": sum(arc.arc_type == "cell" for arc in arcs),
        "duplicate_or_conditional_variants_merged": sum(arc.variant_count - 1 for arc in arcs),
        "delay_semantics": "SDF min/max triplet at exported PVT; not independent MCMM corners",
    }


def parse_paths(
    reports: dict[str, Path], arc_lookup: dict[tuple[str, str], int]
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    paths: list[dict[str, Any]] = []
    occurrences: list[dict[str, Any]] = []
    skipped = 0
    missing_arc_occurrences = 0
    for channel in CHANNELS:
        report = reports[channel]
        expected_type = "min" if channel.startswith("early") else "max"
        for block in report_blocks(report):
            parsed = path_points(block)
            if parsed is None or parsed[0] != expected_type:
                skipped += 1
                continue
            path_type, endpoint, slack, points = parsed
            path_id = len(paths)
            mapped = 0
            for edge_index, (source, target) in enumerate(zip(points, points[1:])):
                arc_id = arc_lookup.get((source.name, target.name))
                if arc_id is None:
                    missing_arc_occurrences += 1
                    continue
                occurrences.append(
                    {
                        "path_id": path_id,
                        "path_edge_index": edge_index,
                        "arc_id": arc_id,
                        "channel_id": PATH_CHANNEL_ID[channel],
                        "channel": channel,
                        "src_name": source.name,
                        "dst_name": target.name,
                        "source_point_arrival_ns": source.arrival_ns,
                        "target_point_arrival_ns": target.arrival_ns,
                        "report_incremental_delay_ns": target.delay_ns,
                    }
                )
                mapped += 1
            paths.append(
                {
                    "path_id": path_id,
                    "channel_id": PATH_CHANNEL_ID[channel],
                    "channel": channel,
                    "path_type": path_type,
                    "startpoint_name": points[0].name,
                    "endpoint_name": endpoint,
                    "startpoint_arrival_ns": points[0].arrival_ns,
                    "endpoint_arrival_ns": points[-1].arrival_ns,
                    "slack_ns": slack,
                    "point_count": len(points),
                    "arc_count": max(0, len(points) - 1),
                    "mapped_arc_count": mapped,
                    "mapping_valid": int(mapped == max(0, len(points) - 1)),
                    "source_report": str(report),
                }
            )
    return paths, occurrences, {
        "path_count": len(paths),
        "path_occurrence_count": len(occurrences),
        "skipped_blocks": skipped,
        "missing_arc_occurrences": missing_arc_occurrences,
        "fully_mapped_path_count": sum(row["mapping_valid"] for row in paths),
        "path_count_by_channel": {
            channel: sum(row["channel"] == channel for row in paths)
            for channel in CHANNELS
        },
    }


def labels_for(name: str, timing: dict[str, dict[str, list[float]]]) -> tuple[list[float], list[bool]]:
    record = timing.get(name, {})
    values: list[float] = []
    valid: list[bool] = []
    for quantity in NODE_QUANTITIES:
        channel_values = record.get(quantity, [math.nan] * 4)
        values.extend(channel_values)
        valid.extend(math.isfinite(value) and abs(value) <= torch.finfo(torch.float32).max for value in channel_values)
    return values, valid


def relation_for(arc: Arc, ports: set[str]) -> tuple[str, str, str]:
    src_type = "sta_port" if arc.src in ports else "sta_pin"
    dst_type = "sta_port" if arc.dst in ports else "sta_pin"
    return src_type, f"{arc.arc_type}_arc", dst_type


def tensor_rows(rows: list[list[float]], columns: int) -> torch.Tensor:
    return torch.tensor(rows, dtype=torch.float32) if rows else torch.empty((0, columns), dtype=torch.float32)


def enrich_graph(
    graph: Any,
    timing: dict[str, dict[str, list[float]]],
    ports: set[str],
    arcs: list[Arc],
    paths: list[dict[str, Any]],
    occurrences: list[dict[str, Any]],
    report_dir: Path,
    keep_legacy: bool,
) -> Any:
    # Re-enriching an existing Route PT must not retain an obsolete relation.
    for edge_type in list(graph.edge_types):
        if edge_type[1] in {"cell_arc", "net_arc"}:
            del graph[edge_type]
    arc_names = {arc.src for arc in arcs} | {arc.dst for arc in arcs}
    all_names = set(timing) | arc_names
    port_names = sorted(name for name in all_names if name in ports)
    pin_names = sorted(all_names - set(port_names))
    pin_map = {name: index for index, name in enumerate(pin_names)}
    port_map = {name: index for index, name in enumerate(port_names)}

    r2g_pin_map = {
        f"{instance}/{pin}": index
        for index, (instance, pin) in enumerate(zip(graph["pin"].inst_name, graph["pin"].pin_name))
    }
    r2g_port_map = {name: index for index, name in enumerate(graph["io_pin"].iopin_name)}

    for node_type, names, mapping in (
        ("sta_pin", pin_names, r2g_pin_map),
        ("sta_port", port_names, r2g_port_map),
    ):
        labels = [labels_for(name, timing) for name in names]
        y_rows = [row[0] for row in labels]
        mask_rows = [row[1] for row in labels]
        mapped_indices = [mapping.get(name, -1) for name in names]
        graph[node_type].x = tensor_rows(
            [
                [
                    float(index >= 0),
                    float(any(mask[:4])),
                    float(any(mask[4:8])),
                    float(any(mask[12:16])),
                ]
                for index, (_, mask) in zip(mapped_indices, labels)
            ],
            4,
        )
        graph[node_type].x_schema = [
            "has_r2g_node_mapping",
            "arrival_label_available",
            "required_label_available",
            "slew_label_available",
        ]
        graph[node_type].y = tensor_rows(y_rows, len(NODE_Y_SCHEMA))
        graph[node_type].y_valid_mask = (
            torch.tensor(mask_rows, dtype=torch.bool)
            if mask_rows
            else torch.empty((0, len(NODE_Y_SCHEMA)), dtype=torch.bool)
        )
        graph[node_type].y_schema = list(NODE_Y_SCHEMA)
        graph[node_type].y_valid_mask_schema = list(NODE_Y_SCHEMA)
        graph[node_type].y_unit = ["ns"] * len(NODE_Y_SCHEMA)
        graph[node_type].label_transform = "none"
        graph[node_type].name = names
        graph[node_type].r2g_node_index = torch.tensor(mapped_indices, dtype=torch.long)
        graph[node_type].mapping_semantics = "-1 means no matching v4 synthesized node"
    graph["sta_pin"].instance_name = [name.rsplit("/", 1)[0] for name in pin_names]
    graph["sta_pin"].pin_name = [name.rsplit("/", 1)[1] for name in pin_names]
    graph["sta_port"].port_name = port_names

    grouped: dict[tuple[str, str, str], list[Arc]] = {}
    for arc in arcs:
        grouped.setdefault(relation_for(arc, ports), []).append(arc)
    new_edge_types: list[tuple[str, str, str]] = []
    role_names = sorted({arc.role for arc in arcs})
    role_ids = {name: index for index, name in enumerate(role_names)}
    node_maps = {"sta_pin": pin_map, "sta_port": port_map}
    for edge_type, relation_arcs in grouped.items():
        source_map, target_map = node_maps[edge_type[0]], node_maps[edge_type[2]]
        graph[edge_type].edge_index = torch.tensor(
            [
                [source_map[arc.src] for arc in relation_arcs],
                [target_map[arc.dst] for arc in relation_arcs],
            ],
            dtype=torch.long,
        )
        graph[edge_type].edge_attr = torch.empty((len(relation_arcs), 0), dtype=torch.float32)
        graph[edge_type].edge_schema = []
        graph[edge_type].edge_y = tensor_rows([arc.values for arc in relation_arcs], 4)
        graph[edge_type].edge_y_mask = torch.tensor(
            [arc.valid for arc in relation_arcs], dtype=torch.bool
        )
        graph[edge_type].edge_y_schema = list(ARC_Y_SCHEMA)
        graph[edge_type].edge_y_unit = ["ns"] * 4
        graph[edge_type].arc_id = torch.tensor([arc.arc_id for arc in relation_arcs], dtype=torch.long)
        graph[edge_type].arc_role_id = torch.tensor(
            [role_ids[arc.role] for arc in relation_arcs], dtype=torch.int16
        )
        graph[edge_type].variant_count = torch.tensor(
            [arc.variant_count for arc in relation_arcs], dtype=torch.int16
        )
        graph[edge_type].arc_id_scope = "unique_within_graph_id_across_all_cell_and_net_relations"
        graph[edge_type].delay_source_semantics = "SDF rise/fall min/max triplet; labels are not edge_attr"
        graph[edge_type].label_transform = "none"
        new_edge_types.append(edge_type)

    if not keep_legacy:
        for edge_type in list(graph.edge_types):
            if edge_type[1] == "timing_path":
                del graph[edge_type]

    graph.timing_v6_schema = "r2g2_sta_timing_graph_v1"
    graph.timing_v6_report_dir = str(report_dir)
    graph.timing_v6_arc_count = len(arcs)
    graph.timing_v6_arc_id_scope = "unique_within_graph_id"
    graph.timing_v6_arc_channel_id_map = dict(PATH_CHANNEL_ID)
    graph.timing_v6_arc_delay_schema = list(ARC_Y_SCHEMA)
    graph.timing_v6_node_label_schema = list(NODE_Y_SCHEMA)
    graph.timing_v6_arc_role_id_map = role_ids
    graph.timing_v6_path_count = len(paths)
    graph.timing_v6_path_occurrence_count = len(occurrences)
    graph.timing_v6_path_id = torch.tensor(
        [row["path_id"] for row in occurrences], dtype=torch.long
    )
    graph.timing_v6_path_edge_index = torch.tensor(
        [row["path_edge_index"] for row in occurrences], dtype=torch.long
    )
    graph.timing_v6_path_arc_id = torch.tensor(
        [row["arc_id"] for row in occurrences], dtype=torch.long
    )
    graph.timing_v6_path_channel_id = torch.tensor(
        [row["channel_id"] for row in occurrences], dtype=torch.int8
    )
    graph.timing_v6_path_source_arrival_ns = torch.tensor(
        [row["source_point_arrival_ns"] for row in occurrences], dtype=torch.float32
    )
    graph.timing_v6_path_target_arrival_ns = torch.tensor(
        [row["target_point_arrival_ns"] for row in occurrences], dtype=torch.float32
    )
    graph.timing_v6_path_incremental_delay_ns = torch.tensor(
        [row["report_incremental_delay_ns"] for row in occurrences], dtype=torch.float32
    )
    graph.timing_v6_path_occurrence_schema = [
        "path_id", "path_edge_index", "arc_id", "channel_id",
        "source_point_arrival_ns", "target_point_arrival_ns",
        "report_incremental_delay_ns",
    ]
    graph.timing_v6_contract = (
        "one physical SDF arc is stored once; representative OpenSTA paths reference "
        "that arc through ordered graph-level path occurrence tensors"
    )
    auxiliary = {
        tuple(value.split("|"))
        for value in graph.auxiliary_edge_types
        if value.split("|")[1] not in {"timing_path", "cell_arc", "net_arc"}
    }
    supervision = {
        tuple(value.split("|"))
        for value in graph.supervision_edge_types
        if value.split("|")[1] not in {"timing_path", "cell_arc", "net_arc"}
    }
    auxiliary.update(new_edge_types)
    supervision.update(new_edge_types)
    graph.auxiliary_edge_types = ["|".join(value) for value in sorted(auxiliary)]
    graph.supervision_edge_types = ["|".join(value) for value in sorted(supervision)]
    return graph


def export_tables(
    out: Path,
    timing: dict[str, dict[str, list[float]]],
    ports: set[str],
    arcs: list[Arc],
    paths: list[dict[str, Any]],
    occurrences: list[dict[str, Any]],
) -> None:
    node_rows: list[dict[str, Any]] = []
    for name in sorted(timing):
        values, mask = labels_for(name, timing)
        row: dict[str, Any] = {"name": name, "node_type": "sta_port" if name in ports else "sta_pin"}
        for column, value, valid in zip(NODE_Y_SCHEMA, values, mask):
            row[column] = value
            row[column.replace("_ns", "_valid")] = int(valid)
        node_rows.append(row)
    node_fields = ["name", "node_type"]
    for column in NODE_Y_SCHEMA:
        node_fields.extend([column, column.replace("_ns", "_valid")])
    write_csv(out / "nodes_sta_timing.csv", node_rows, node_fields)

    arc_rows = [
        {
            "arc_id": arc.arc_id,
            "arc_type": arc.arc_type,
            "src_name": arc.src,
            "dst_name": arc.dst,
            "instance_name": arc.instance_name,
            "cell_type": arc.cell_type,
            "arc_role": arc.role,
            "variant_count": arc.variant_count,
            **{column: value for column, value in zip(ARC_Y_SCHEMA, arc.values)},
        }
        for arc in arcs
    ]
    write_csv(
        out / "timing_arcs.csv",
        arc_rows,
        [
            "arc_id", "arc_type", "src_name", "dst_name", "instance_name",
            "cell_type", "arc_role", "variant_count", *ARC_Y_SCHEMA,
        ],
    )
    write_csv(
        out / "timing_paths.csv",
        paths,
        [
            "path_id", "channel_id", "channel", "path_type", "startpoint_name",
            "endpoint_name", "startpoint_arrival_ns", "endpoint_arrival_ns",
            "slack_ns", "point_count", "arc_count",
            "mapped_arc_count", "mapping_valid", "source_report",
        ],
    )
    write_csv(
        out / "path_arc_occurrences.csv",
        occurrences,
        [
            "path_id", "path_edge_index", "arc_id", "channel_id", "channel",
            "src_name", "dst_name", "source_point_arrival_ns",
            "target_point_arrival_ns", "report_incremental_delay_ns",
        ],
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True)
    parser.add_argument("--graph", default="", help="只升级指定pt，便于单图测试")
    parser.add_argument("--out", default="", help="与--graph配合；默认原子覆盖输入pt")
    parser.add_argument("--stage", choices=STAGES, default="")
    args = parser.parse_args()

    config_path = Path(args.config).resolve()
    cfg = json.loads(config_path.read_text(encoding="utf-8"))
    if not bool(cfg.get("timing_v6_enabled", False)):
        print("[timing-v6] disabled by config; skipped")
        return
    report_dir = resolve_path(config_path, str(cfg["timing_v6_report_dir"]))
    fixed_dir = ROOT / "OpenSTA" / "output_fixed" / f"{cfg.get('design_family', '')}_{cfg.get('version', '')}"
    if cfg.get("timing_v6_fixed_report_dir"):
        fixed_dir = resolve_path(config_path, str(cfg["timing_v6_fixed_report_dir"]))
    if (fixed_dir / "timing_source_manifest.json").is_file():
        report_dir = fixed_dir
    pin_report = report_dir / str(cfg.get("timing_v6_pin_report", "pin_timing.rpt"))
    sdf = report_dir / str(cfg.get("timing_v6_sdf", "timing.sdf"))
    edge_report = report_dir / str(cfg.get("timing_v6_edge_report", "timing_edges.rpt"))
    report_overrides = cfg.get("timing_v6_path_reports", {})
    path_reports = {
        channel: report_dir / str(report_overrides.get(channel, filename))
        for channel, filename in PATH_REPORT_DEFAULTS.items()
    }
    required = [pin_report, sdf, *path_reports.values()]
    missing = [str(path) for path in required if not path.is_file()]
    if missing:
        raise FileNotFoundError(f"v6时序输入缺失: {missing}")

    expected_inputs = [resolve_path(config_path, str(cfg[key])) for key in ("route_def", "sdc", "spef")]
    for key in ("lib", "lef"):
        values = cfg[key] if isinstance(cfg[key], list) else [cfg[key]]
        expected_inputs.extend(resolve_path(config_path, str(value)) for value in values)
    slew_source = SQ.verify_report_source(report_dir, required, expected_inputs)
    if not slew_source["verified"] and not cfg.get("timing_v6_allow_unverified_slew", False):
        raise ValueError(
            "旧OpenSTA Slew来源未经修复回归验证。请先运行 "
            f"OpenSTA/scripts/export_fixed_timing.py --config '{config_path}'；"
            "若仅需非Slew任务，可显式设置timing_v6_allow_unverified_slew=true，"
            "该模式会屏蔽全部旧Slew标签，绝不保留异常有限值。"
        )
    timing, ports, pin_stats = parse_pin_timing(pin_report)
    slew_quality = SQ.filter_records(timing, slew_source["verified"])
    roles = parse_edge_roles(edge_report if edge_report.is_file() else None)
    arcs, sdf_stats = parse_sdf(sdf, roles)
    arc_lookup = {(arc.src, arc.dst): arc.arc_id for arc in arcs}
    paths, occurrences, path_stats = parse_paths(path_reports, arc_lookup)
    if bool(cfg.get("timing_v6_keep_legacy_path_edges", False)):
        raise ValueError(
            "v6纯STA弧模式禁止保留旧timing_path关系；"
            "请将timing_v6_keep_legacy_path_edges设为false"
        )
    keep_legacy = False

    root = output_root(config_path, cfg)
    table_dir = root / "labels" / "timing_v6"
    export_tables(table_dir, timing, ports, arcs, paths, occurrences)
    summary = {
        "schema": "r2g2_sta_timing_graph_summary_v1",
        "graph_id": cfg.get("design_name", config_path.stem),
        "pin_timing": pin_stats,
        "slew_source": slew_source,
        "slew_quality": slew_quality,
        "sdf_arcs": sdf_stats,
        "paths": path_stats,
        "sta_pin_count": sum(name not in ports for name in set(timing) | {a.src for a in arcs} | {a.dst for a in arcs}),
        "sta_port_count": len(ports),
        "legacy_timing_path_edges_retained": keep_legacy,
    }
    (table_dir / "timing_v6.summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    if args.graph:
        graph_paths = [(Path(args.graph).resolve(), Path(args.out).resolve() if args.out else Path(args.graph).resolve())]
    elif args.stage:
        path = root / "stages" / args.stage / "heterograph.pt"
        graph_paths = [(path, path)]
    else:
        graph_paths = [
            (root / "stages" / stage / "heterograph.pt", root / "stages" / stage / "heterograph.pt")
            for stage in STAGES
        ]
    cts_feature_helpers = None
    cts_features_enabled = bool(cfg.get("cts_sta_nodes_enabled", True))
    for source, destination in graph_paths:
        if not source.is_file():
            raise FileNotFoundError(source)
        graph = torch.load(source, map_location="cpu", weights_only=False)
        graph = enrich_graph(
            graph, timing, ports, arcs, paths, occurrences, report_dir, keep_legacy
        )
        graph.timing_slew_quality_schema = SQ.SCHEMA if slew_source["verified"] else "legacy_slew_masked"
        graph.timing_slew_quality = slew_quality
        graph.timing_slew_source = slew_source
        # 仅Route图使用CTS时点可见的输入特征，Route SDF/OpenSTA仍只作为监督标签。
        # destination.parent.name判断也支持--graph/--out的隔离单图测试。
        if cts_features_enabled and destination.parent.name == "route":
            if cts_feature_helpers is None:
                cts_feature_helpers = load_cts_feature_helpers()
            graph, _ = cts_feature_helpers.add_cts_features_to_route_graph(
                graph, config_path, cfg, destination, source
            )
        atomic_torch_save(graph, destination)
        print(f"[timing-v6] saved: {destination}")
    print(
        f"[timing-v6] arcs={len(arcs)} paths={len(paths)} "
        f"occurrences={len(occurrences)} tables={table_dir}"
    )


if __name__ == "__main__":
    main()
