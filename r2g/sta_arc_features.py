"""Shared CTS-only arc features for persisted graphs and the training view.

Never reads SDF, Route coordinates, measured Slew or timing labels. HPWL and
distances are CTS geometric estimates, not routed wirelength or extracted RC.
"""
from __future__ import annotations

from collections import defaultdict
from functools import lru_cache
import math
from pathlib import Path
import re
from typing import Any

import torch

VERSION = "cts_arc_features_v2"
ROLE_IDS = {"wire": 0, "combinational": 1, "rising_edge": 2,
            "falling_edge": 3, "preset_clear": 4, "other": 5}
NET_ARC_FEATURES = [
    "abs_dx_um", "abs_dy_um", "manhattan_um", "euclidean_um",
    "driver_fanout", "sink_cap_fF", "total_sink_cap_fF", "net_hpwl_um",
    "net_bbox_width_um", "net_bbox_height_um", "net_position_coverage",
    "driver_drive_strength", "driver_is_buffer", "driver_is_inverter",
]
CELL_ARC_FEATURES = [
    "input_pin_cap_fF", "output_net_sink_cap_fF", "output_net_fanout",
    "cell_drive_strength", "cell_area_um2", "cell_width_um", "cell_height_um",
    "is_buffer_cell", "is_inverter_cell", "is_sequential_cell",
    "positive_unate", "negative_unate", "non_unate",
    "is_combinational_arc", "is_rising_edge_arc", "is_falling_edge_arc",
    "is_preset_clear_arc",
    *[f"lib_{table}_{stat}_ns" for table in
      ("cell_rise", "cell_fall", "rise_transition", "fall_transition")
      for stat in ("min", "max", "mean")],
]
EDGE_SCHEMAS = {"net_arc": NET_ARC_FEATURES, "cell_arc": CELL_ARC_FEATURES}
NUMBER = r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?"


def named_blocks(text: str, kind: str):
    """Balanced Liberty groups; braces inside quoted strings are ignored."""
    for match in re.finditer(r"\b" + kind + r"\s*\(\s*([^)]*)\)\s*\{", text):
        depth, end, quoted, escaped = 1, match.end(), False, False
        while depth and end < len(text):
            char = text[end]
            if escaped:
                escaped = False
            elif char == "\\" and quoted:
                escaped = True
            elif char == '"':
                quoted = not quoted
            elif not quoted:
                depth += (char == "{") - (char == "}")
            end += 1
        if depth:
            raise ValueError(f"Unclosed Liberty {kind} group")
        yield match.group(1).strip().strip('"'), text[match.end():end - 1]


def attribute(body: str, key: str, default: str = "") -> str:
    match = re.search(r"\b" + key + r'\s*:\s*("[^"]*"|[^;]+)\s*;', body)
    return match[1].strip().strip('"') if match else default


def role_name(timing_type: str) -> str:
    if timing_type in ("rising_edge", "falling_edge"):
        return timing_type
    if timing_type in ("preset", "clear"):
        return "preset_clear"
    return "combinational" if timing_type.startswith("combinational") else "other"


@lru_cache(maxsize=16)
def timing_library(paths: tuple[str, ...]) -> dict:
    """Static arc identity/sense and LUT summaries, including macro bus bits.

    Conditional tables for the same input/output pair are summarized together;
    these are static characterization features, NOT evaluated Cell Delay labels.
    """
    variants = defaultdict(list)
    for path in paths:
        text = re.sub(r"/\*.*?\*/|//[^\n]*", "", Path(path).read_text(), flags=re.S)
        unit = attribute(text, "time_unit", "1ns")
        match = re.fullmatch(rf"({NUMBER})\s*(fs|ps|ns|us|ms|s)", unit)
        if not match:
            raise ValueError(f"Unsupported Liberty time_unit {unit!r}: {path}")
        scale = float(match[1]) * {"fs": 1e-6, "ps": 1e-3, "ns": 1., "us": 1e3, "ms": 1e6, "s": 1e9}[match[2]]
        types = {}
        for name, body in named_blocks(text, "type"):
            first, last = attribute(body, "bit_from"), attribute(body, "bit_to")
            if first and last:
                a, b = int(first), int(last)
                types[name] = list(range(a, b + (1 if b >= a else -1), 1 if b >= a else -1))
        for cell, body in named_blocks(text, "cell"):
            groups = list(named_blocks(body, "pin"))
            buses = list(named_blocks(body, "bus"))
            bus_names = {name: [f"{name}[{i}]" for i in types.get(attribute(content, "bus_type"), ())]
                         for name, content in buses}
            for target, pin_body in [*groups, *buses]:
                for _, timing in named_blocks(pin_body, "timing"):
                    if not re.search(r"\bcell_(?:rise|fall)\s*\(", timing):
                        continue  # Not a setup/hold check or internal-power group.
                    related = attribute(timing, "related_pin")
                    if not related:
                        continue
                    role = role_name(attribute(timing, "timing_type", "combinational"))
                    sense = attribute(timing, "timing_sense")
                    entry = {"role": role, "sense": sense, "tables": {}}
                    for table in ("cell_rise", "cell_fall", "rise_transition", "fall_transition"):
                        values = []
                        for _, table_body in named_blocks(timing, table):
                            for values_body in re.findall(r"\bvalues\s*\((.*?)\)\s*;", table_body, re.S):
                                values.extend(float(v) * scale for v in re.findall(NUMBER, values_body))
                        if values:
                            entry["tables"][table] = values
                    for src in related.split():
                        for expanded_src in bus_names.get(src, [src]):
                            for expanded_dst in bus_names.get(target, [target]):
                                variants[(cell.upper(), expanded_src, expanded_dst)].append(entry)
    result = {}
    for key, entries in variants.items():
        features = {}
        for sense in ("positive_unate", "negative_unate", "non_unate"):
            features[sense] = float(any(e["sense"] == sense for e in entries))
        for role in ("combinational", "rising_edge", "falling_edge", "preset_clear"):
            features[f"is_{role}_arc"] = float(any(e["role"] == role for e in entries))
        for table in ("cell_rise", "cell_fall", "rise_transition", "fall_transition"):
            values = [v for e in entries for v in e["tables"].get(table, ())]
            if values:
                for stat, value in (("min", min(values)), ("max", max(values)), ("mean", sum(values) / len(values))):
                    features[f"lib_{table}_{stat}_ns"] = value
        result[key] = {"features": features, "roles": sorted({ROLE_IDS[e["role"]] for e in entries})}
    return result


def row_values(relation: str, src: dict | None, dst: dict | None, library: dict) -> dict:
    """Missing CTS nodes/pairs are masked, never filled with Route geometry."""
    if not src or not dst or not src.get("exists_at_cts", 1) or not dst.get("exists_at_cts", 1):
        return {}
    if relation == "net_arc":
        if not src.get("net_name") or src.get("net_name") != dst.get("net_name"):
            return {}
        if not src.get("is_driver_pin") or not dst.get("is_sink_pin"):
            return {}
        dx = abs(src.get("pin_x_um", math.nan) - dst.get("pin_x_um", math.nan))
        dy = abs(src.get("pin_y_um", math.nan) - dst.get("pin_y_um", math.nan))
        values = dict(abs_dx_um=dx, abs_dy_um=dy, manhattan_um=dx + dy,
                      euclidean_um=math.hypot(dx, dy),
                      driver_fanout=src.get("net_fanout", math.nan),
                      total_sink_cap_fF=src.get("net_total_sink_cap_fF", math.nan) if src.get("net_sink_cap_complete", 1) else math.nan,
                      net_hpwl_um=src.get("net_hpwl_estimate_um", math.nan),
                      net_bbox_width_um=src.get("net_bbox_width_um", math.nan),
                      net_bbox_height_um=src.get("net_bbox_height_um", math.nan),
                      net_position_coverage=src.get("net_position_coverage", math.nan))
        if dst.get("lib_pin_valid"):
            values["sink_cap_fF"] = dst.get("pin_cap_fF", math.nan)
        if src.get("lib_cell_valid"):
            values.update(driver_drive_strength=src.get("owner_drive_strength", math.nan),
                          driver_is_buffer=max(src.get("is_buffer_cell", 0), src.get("is_clock_buffer_cell", 0)),
                          driver_is_inverter=src.get("is_inverter_cell", 0))
        return values
    if relation != "cell_arc" or src.get("instance_name") != dst.get("instance_name"):
        return {}
    arc = library.get((str(src.get("master", "")).upper(), src.get("pin_name"), dst.get("pin_name")))
    if not arc:
        return {}
    values = dict(arc["features"])
    if src.get("lib_pin_valid"):
        values["input_pin_cap_fF"] = src.get("pin_cap_fF", math.nan)
    values.update(output_net_sink_cap_fF=dst.get("net_total_sink_cap_fF", math.nan) if dst.get("net_sink_cap_complete", 1) else math.nan,
                  output_net_fanout=dst.get("net_fanout", math.nan))
    for column, key in (("cell_drive_strength", "owner_drive_strength"), ("cell_area_um2", "cell_area_um2"),
                        ("is_buffer_cell", "is_buffer_cell"), ("is_inverter_cell", "is_inverter_cell"),
                        ("is_sequential_cell", "is_sequential_cell")):
        if src.get("lib_cell_valid"):
            values[column] = src.get(key, math.nan)
    if src.get("lef_cell_valid"):
        values.update(cell_width_um=src.get("owner_width_um", math.nan),
                      cell_height_um=src.get("owner_height_um", math.nan))
    return values


def attach_arc_features(graph: Any, pin_rows: list[dict], port_rows: list[dict], paths: tuple[str, ...]) -> dict:
    library = timing_library(paths)
    rows = {"sta_pin": {r["name"]: r for r in pin_rows}, "sta_port": {r["name"]: r for r in port_rows}}
    summary = {}
    for rel in graph.edge_types:
        if rel[1] not in EDGE_SCHEMAS:
            continue
        store, schema = graph[rel], EDGE_SCHEMAS[rel[1]]
        names_src, names_dst = graph[rel[0]].name, graph[rel[2]].name
        data = [row_values(rel[1], rows[rel[0]].get(names_src[a]), rows[rel[2]].get(names_dst[b]), library)
                for a, b in store.edge_index.t().tolist()]
        raw = torch.tensor([[r.get(c, math.nan) for c in schema] for r in data], dtype=torch.float32).reshape(-1, len(schema))
        store.edge_attr_valid_mask = torch.isfinite(raw)
        store.edge_attr = torch.nan_to_num(raw, nan=0., posinf=0., neginf=0.)
        store.edge_schema = list(schema)
        store.edge_attr_schema = list(schema)
        store.edge_attr_unit = ["fF" if c.endswith("_fF") else "ns" if c.endswith("_ns") else
                                "um2" if c.endswith("_um2") else "um" if c.endswith("_um") else "unitless" for c in schema]
        store.edge_feature_source_stage = "cts"
        store.edge_feature_contract = "CTS DEF + static Liberty/LEF only; no Route RC, Slew or labels"
        store.cts_arc_feature_available = store.edge_attr_valid_mask.any(dim=1)
        summary["|".join(rel)] = dict(edges=store.num_edges, features=len(schema),
                                    matched_cts_arcs=int(store.cts_arc_feature_available.sum()))
    graph.sta_arc_feature_schema = VERSION
    return summary
