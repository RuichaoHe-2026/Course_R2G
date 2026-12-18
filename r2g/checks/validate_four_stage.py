#!/usr/bin/env python3
"""验证四阶段CSV、共享拓扑、共享标签及feature来源边界。"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import sys
from pathlib import Path
from typing import Any

import torch
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sta_arc_features import EDGE_SCHEMAS


STAGES = ("floorplan", "placement", "cts", "route")
PROJECT_ROOT = Path(__file__).resolve().parents[2]
PUBLIC_ROOT = "${COURSE_ROOT}"
SNAPSHOT_CUTOFFS = {
    "floorplan": "post_yosys",
    "placement": "post_floorplan",
    "cts": "post_placement",
    "route": "post_cts",
}
TABLE_KEYS = {
    "metadata.csv": ("graph_id",),
    "nodes_gate.csv": ("inst_name",),
    "nodes_net.csv": ("net_name",),
    "nodes_iopin.csv": ("iopin_name",),
    "nodes_pin.csv": ("inst_name", "pin_name"),
    "edges_gate_pin.csv": ("inst_name", "pin_name"),
    "edges_pin_net.csv": ("inst_name", "pin_name", "net_name"),
    "edges_iopin_net.csv": ("iopin_name", "net_name"),
}


def resolve_recorded_path(value: str, config_path: Path) -> Path:
    if value == PUBLIC_ROOT:
        return PROJECT_ROOT
    if value.startswith(PUBLIC_ROOT + "/"):
        return (PROJECT_ROOT / value[len(PUBLIC_ROOT) + 1:]).resolve()
    path = Path(value)
    return path.resolve() if path.is_absolute() else (config_path.parent / path).resolve()


LOGICAL_EDGE_TYPES = (
    ("gate", "has", "pin"),
    ("pin", "connects_to", "net"),
    ("io_pin", "connects_to", "net"),
)
STAGE_SPECIFIC_EDGE_TYPES = (("gate", "congestion_geom", "gate"),)
LABEL_NODE_TYPES = ("gate", "net", "pin", "io_pin")
AUXILIARY_RELATIONS = {
    "congestion_geom",
    "timing_path",
    "cell_arc",
    "net_arc",
    "rc_coupling",
    "rc_resistance",
}
SUPERVISION_RELATIONS = {
    "timing_path", "cell_arc", "net_arc", "rc_coupling", "rc_resistance"
}
AUXILIARY_LABEL_COLUMNS = {
    "setup_delay_ns",
    "hold_delay_ns",
    "early_rise_delay_ns",
    "early_fall_delay_ns",
    "late_rise_delay_ns",
    "late_fall_delay_ns",
    "effective_resistance_ohm",
    "coupling_cap_pF",
}
TIMING_NODE_Y_SCHEMA = [
    "setup_slack_ns",
    "hold_slack_ns",
    "setup_point_arrival_ns",
    "hold_point_arrival_ns",
    "setup_path_id",
    "hold_path_id",
]
TIMING_NODE_VALID_COLUMNS = {
    "setup_valid",
    "hold_valid",
    "setup_arrival_valid",
    "hold_arrival_valid",
    "setup_path_id_valid",
    "hold_path_id_valid",
}
TIMING_PATH_COLUMNS = {
    "graph_id",
    "path_id",
    "path_type",
    "path_type_id",
    "point_count",
    "aligned_edge_count",
    "path_alignment_valid",
}
TIMING_EDGE_PATH_COLUMNS = {
    "graph_id",
    "path_id",
    "path_type",
    "path_type_id",
    "path_edge_index",
    "setup_delay_ns",
    "hold_delay_ns",
    "setup_valid",
    "hold_valid",
}


def read_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        return list(reader.fieldnames or []), list(reader)


def keys(rows: list[dict[str, str]], columns: tuple[str, ...]) -> list[Any]:
    values = [tuple(row[column] for column in columns) for row in rows]
    return [value[0] if len(value) == 1 else value for value in values]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def same_tensor(left: torch.Tensor, right: torch.Tensor) -> bool:
    return left.shape == right.shape and torch.equal(left, right)


def same_float_tensor(left: torch.Tensor, right: torch.Tensor) -> bool:
    return left.shape == right.shape and torch.allclose(
        left, right, equal_nan=True
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True)
    args = parser.parse_args()

    config_path = Path(args.config).resolve()
    cfg = json.loads(config_path.read_text(encoding="utf-8"))
    output = Path(cfg["output_dir"])
    if not output.is_absolute():
        output = (config_path.parent / output).resolve()

    reference_headers: dict[str, list[str]] = {}
    reference_keys: dict[str, list[Any]] = {}
    stage_stats: dict[str, Any] = {}
    route_label_path = resolve_recorded_path(
        str(cfg.get("label_def") or cfg.get("route_def")), config_path
    )

    for stage in STAGES:
        feature_dir = output / "stages" / stage / "features"
        per_stage: dict[str, Any] = {}
        for filename, key_columns in TABLE_KEYS.items():
            header, rows = read_csv(feature_dir / filename)
            row_keys = keys(rows, key_columns)
            if len(row_keys) != len(set(row_keys)):
                raise ValueError(f"{stage}/{filename}存在重复实体键")
            if stage == STAGES[0]:
                reference_headers[filename] = header
                reference_keys[filename] = row_keys
            else:
                if header != reference_headers[filename]:
                    raise ValueError(f"{stage}/{filename}表头与floorplan不一致")
                if row_keys != reference_keys[filename]:
                    raise ValueError(f"{stage}/{filename}实体键或顺序不一致")
            per_stage[filename] = len(rows)

        _, metadata_rows = read_csv(feature_dir / "metadata.csv")
        metadata = metadata_rows[0]
        if metadata.get("prediction_stage") != stage:
            raise ValueError(f"{stage} metadata prediction_stage错误")
        feature_source = metadata.get("feature_source_path", "")
        if feature_source and resolve_recorded_path(feature_source, config_path) == route_label_path:
            raise ValueError(f"{stage} feature读取了Route DEF")
        if stage != "floorplan":
            grid_step = float(metadata["congestion_grid_step_x_um"])
            if not math.isclose(grid_step, 2.1, abs_tol=1e-12):
                raise ValueError(f"{stage}拥塞特征网格不是固定2.1um")
            if int(float(metadata["congestion_grid_step_dbu"])) != 4200:
                raise ValueError(f"{stage}拥塞特征网格不是4200DBU")
        expected_coordinate_trust = int(stage in {"cts", "route"})
        if int(float(metadata["standard_cell_coordinates_trusted"])) != (
            expected_coordinate_trust
        ):
            raise ValueError(f"{stage}标准单元坐标可信性标记错误")
        if int(float(metadata["gate_geom_edge_eligible"])) != (
            expected_coordinate_trust
        ):
            raise ValueError(f"{stage} Gate-Gate阶段资格标记错误")
        for field in ("hpwl_feature_eligible", "congestion_feature_eligible"):
            if int(float(metadata[field])) != expected_coordinate_trust:
                raise ValueError(f"{stage} {field}阶段资格标记错误")

        _, gate_rows = read_csv(feature_dir / "nodes_gate.csv")
        invalid_nan_pairs = 0
        congestion_columns = (
            "congestion_pin_density",
            "congestion_cell_density",
            "congestion_net_density",
            "congestion_rudy",
            "congestion_rudy_pin",
        )
        for row in gate_rows:
            valid = int(float(row["placement_valid"]))
            values = [float(row[column]) for column in ("x_um", "y_um")]
            if valid == 0 and not all(math.isnan(value) for value in values):
                invalid_nan_pairs += 1
            congestion_valid = int(float(row["congestion_feature_valid"]))
            congestion_values = [float(row[column]) for column in congestion_columns]
            if congestion_valid and not all(
                math.isfinite(value) for value in congestion_values
            ):
                raise ValueError(f"{stage}有效Gate拥塞特征包含NaN/Inf")
            if congestion_valid and abs(
                float(row["congestion_rudy_pin"])
            ) >= 1.0e9:
                raise ValueError(
                    f"{stage} congestion_rudy_pin疑似近零跨度除法溢出"
                )
            if congestion_valid == 0 and not all(
                math.isnan(value) for value in congestion_values
            ):
                raise ValueError(f"{stage}无效Gate拥塞特征没有写NaN")
            if not expected_coordinate_trust and (
                congestion_valid != 0
                or not all(math.isnan(value) for value in congestion_values)
            ):
                raise ValueError(f"{stage}在Placement完成前出现Gate拥塞输入特征")
        if invalid_nan_pairs:
            raise ValueError(
                f"{stage}有{invalid_nan_pairs}个无效Gate位置没有写NaN"
            )
        _, net_rows = read_csv(feature_dir / "nodes_net.csv")
        hpwl_columns = (
            "net_bbox_width_um",
            "net_bbox_height_um",
            "hpwl_um",
            "stage_segment_total_hpwl_um",
            "stage_segment_max_hpwl_um",
            "stage_segment_mean_hpwl_um",
        )
        for row in net_rows:
            hpwl_valid = int(float(row["hpwl_valid"]))
            segment_valid = int(float(row["stage_segment_hpwl_valid"]))
            hpwl_values = [float(row[column]) for column in hpwl_columns]
            if not expected_coordinate_trust and (
                hpwl_valid != 0
                or segment_valid != 0
                or not all(math.isnan(value) for value in hpwl_values)
            ):
                raise ValueError(f"{stage}在Placement完成前出现HPWL输入特征")
        per_stage["feature_source"] = feature_source or "post_yosys"
        snapshot_path = output / "stages" / stage / "stage_snapshot.json"
        snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
        if snapshot.get("schema") != "r2g2_target_stage_snapshot_v1":
            raise ValueError(f"{stage}/stage_snapshot.json schema错误")
        if snapshot.get("prediction_stage") != stage:
            raise ValueError(f"{stage}/stage_snapshot.json阶段错误")
        if snapshot.get("model_input_feature_cutoff") != SNAPSHOT_CUTOFFS[stage]:
            raise ValueError(f"{stage}/stage_snapshot.json特征截止点错误")
        snapshot_feature_policy = snapshot.get(
            "model_input_physical_feature_policy", {}
        )
        expected_physical_feature = stage in {"cts", "route"}
        for field in ("hpwl", "congestion_inputs", "gate_gate_geometry"):
            if bool(snapshot_feature_policy.get(field)) != expected_physical_feature:
                raise ValueError(
                    f"{stage}/stage_snapshot.json {field}阶段策略错误"
                )
        if not bool(snapshot_feature_policy.get("all_route_derived_labels_shared")):
            raise ValueError(f"{stage}/stage_snapshot.json共享标签策略错误")
        if "must_not_be_loaded_as_prediction_input" not in str(
            snapshot.get("snapshot_semantics", "")
        ):
            raise ValueError(f"{stage}/stage_snapshot.json缺少防泄漏声明")
        after_path = resolve_recorded_path(
            snapshot["transition"]["after"]["path"], config_path
        )
        expected_after_key = {
            "floorplan": "floorplan_def",
            "placement": "place_def",
            "cts": "cts_def",
            "route": "route_def",
        }[stage]
        expected_after_path = resolve_recorded_path(
            str(cfg[expected_after_key]), config_path
        )
        if after_path != expected_after_path:
            raise ValueError(f"{stage}/stage_snapshot.json after来源错误")
        per_stage["snapshot"] = {
            "path": str(snapshot_path),
            "component_delta": snapshot["component_delta"]["summary"],
            "net_lineage": snapshot["net_lineage"]["summary"],
        }
        stage_stats[stage] = per_stage

    direct_snapshot_stats: dict[str, Any] = {}
    for physical_stage in ("placement", "route"):
        snapshot_path = (
            output
            / "snapshots"
            / f"base_to_{physical_stage}_snapshot.json"
        )
        snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
        if (
            snapshot.get("schema")
            != "r2g2_base_to_physical_stage_snapshot_v1"
            or snapshot.get("physical_stage") != physical_stage
        ):
            raise ValueError(f"base_to_{physical_stage}_snapshot.json错误")
        lineage_summary = snapshot["net_lineage"]["summary"]
        direct_snapshot_stats[physical_stage] = {
            "path": str(snapshot_path),
            "lineage_summary": lineage_summary,
        }

    graphs = {
        stage: torch.load(
            output / "stages" / stage / "heterograph.pt",
            map_location="cpu",
            weights_only=False,
        )
        for stage in STAGES
    }
    expect_irdrop = bool(cfg.get("irdrop_sp"))
    expect_timing = bool(cfg.get("timing_enabled", False))
    expect_timing_edges = expect_timing and bool(
        cfg.get("timing_use_report_path_edges", False)
    )
    timing_path_rows: list[dict[str, str]] = []
    timing_edge_rows: list[dict[str, str]] = []
    timing_paths_by_id: dict[int, dict[str, str]] = {}
    timing_edge_indices_by_path: dict[int, list[int]] = {}
    if expect_timing:
        for filename in ("pin_timing.csv", "iopin_timing.csv"):
            header, _ = read_csv(output / "labels" / filename)
            missing = set(TIMING_NODE_Y_SCHEMA) | TIMING_NODE_VALID_COLUMNS
            missing -= set(header)
            if missing:
                raise ValueError(
                    f"{filename}缺少v4 point-arrival字段: {sorted(missing)}"
                )
    if expect_timing_edges:
        path_header, timing_path_rows = read_csv(
            output / "labels" / "timing_paths.csv"
        )
        edge_header, timing_edge_rows = read_csv(
            output / "labels" / "edges_timing_path.csv"
        )
        if missing := TIMING_PATH_COLUMNS - set(path_header):
            raise ValueError(f"timing_paths.csv缺少字段: {sorted(missing)}")
        if missing := TIMING_EDGE_PATH_COLUMNS - set(edge_header):
            raise ValueError(
                f"edges_timing_path.csv缺少字段: {sorted(missing)}"
            )
        for row in timing_path_rows:
            path_id = int(row["path_id"])
            if path_id in timing_paths_by_id:
                raise ValueError(f"timing_paths.csv重复path_id={path_id}")
            if row["path_type"] not in {"max", "min"}:
                raise ValueError(f"path_id={path_id}的path_type非法")
            expected_type_id = 0 if row["path_type"] == "max" else 1
            if int(row["path_type_id"]) != expected_type_id:
                raise ValueError(f"path_id={path_id}的path_type_id错误")
            timing_paths_by_id[path_id] = row
        if sorted(timing_paths_by_id) != list(range(len(timing_paths_by_id))):
            raise ValueError("timing_paths.csv的path_id必须从0连续编号")
        seen_edge_occurrences: set[tuple[int, int]] = set()
        for row in timing_edge_rows:
            path_id = int(row["path_id"])
            edge_index = int(row["path_edge_index"])
            identity = (path_id, edge_index)
            if identity in seen_edge_occurrences:
                raise ValueError(
                    "edges_timing_path.csv重复路径边实例: "
                    f"path_id={path_id}, path_edge_index={edge_index}"
                )
            seen_edge_occurrences.add(identity)
            path = timing_paths_by_id.get(path_id)
            if path is None:
                raise ValueError(f"Timing边引用不存在的path_id={path_id}")
            if (
                row["path_type"] != path["path_type"]
                or int(row["path_type_id"]) != int(path["path_type_id"])
            ):
                raise ValueError(f"path_id={path_id}的路径类型在边表中不一致")
            setup_valid = int(row["setup_valid"])
            hold_valid = int(row["hold_valid"])
            if (setup_valid, hold_valid) != (
                (1, 0) if row["path_type"] == "max" else (0, 1)
            ):
                raise ValueError(f"path_id={path_id}的delay mask与路径类型不一致")
            timing_edge_indices_by_path.setdefault(path_id, []).append(edge_index)
        for path_id, path in timing_paths_by_id.items():
            expected_count = int(path["aligned_edge_count"])
            observed = sorted(timing_edge_indices_by_path.get(path_id, []))
            if observed != list(range(expected_count)):
                raise ValueError(
                    f"path_id={path_id}路径边顺序不完整: "
                    f"expected={expected_count}, observed={len(observed)}"
                )
    timing_summary_path = output / 'labels/timing.summary.json'
    timing_summary = json.loads(timing_summary_path.read_text()) if timing_summary_path.is_file() else {}
    verified_empty_timing = bool(cfg.get('timing_allow_verified_empty_paths', False)
        and cfg.get('source_timing_path_constrained') is False
        and timing_summary.get('parse', {}).get('verified_no_constrained_paths') is True)
    for stage, graph in graphs.items():
        if not bool(
            graph.shared_label_contract[
                "same_values_and_masks_across_all_prediction_stages"
            ]
        ):
            raise ValueError(f"{stage}共享Route标签契约缺失")
        if expect_irdrop:
            ir_index = list(graph["gate"].y_schema).index("ir_drop_mV")
            if int(graph["gate"].y_valid_mask[:, ir_index].sum()) == 0:
                raise ValueError(f"{stage}已配置IR-drop源但没有有效Gate标签")
        if expect_timing:
            for node_type in ("pin", "io_pin"):
                if list(graph[node_type].y_schema) != TIMING_NODE_Y_SCHEMA:
                    raise ValueError(
                        f"{stage}/{node_type}.y缺少v4 point-arrival标签"
                    )
                valid_count = int(graph[node_type].y_valid_mask.sum())
                if verified_empty_timing and valid_count != 0:
                    raise ValueError(f'{stage}: explicitly unconstrained legacy timing labels must all be masked')
                if node_type == "pin" and valid_count == 0 and not verified_empty_timing:
                    raise ValueError(f"{stage}已配置Timing源但没有有效Pin标签")
                for arrival_name, path_id_name, expected_type in (
                    ("setup_point_arrival_ns", "setup_path_id", "max"),
                    ("hold_point_arrival_ns", "hold_path_id", "min"),
                ):
                    arrival_index = TIMING_NODE_Y_SCHEMA.index(arrival_name)
                    path_id_index = TIMING_NODE_Y_SCHEMA.index(path_id_name)
                    arrival_mask = graph[node_type].y_valid_mask[
                        :, arrival_index
                    ]
                    path_id_mask = graph[node_type].y_valid_mask[
                        :, path_id_index
                    ]
                    if not torch.equal(arrival_mask, path_id_mask):
                        raise ValueError(
                            f"{stage}/{node_type}的{path_id_name}与"
                            f"{arrival_name}有效性不一致"
                        )
                    path_ids = graph[node_type].y[:, path_id_index][
                        path_id_mask
                    ]
                    if not torch.equal(path_ids, path_ids.round()):
                        raise ValueError(
                            f"{stage}/{node_type}.{path_id_name}不是整数ID"
                        )
                    if expect_timing_edges:
                        for path_id in path_ids.to(torch.long).tolist():
                            path = timing_paths_by_id.get(path_id)
                            if path is None or path["path_type"] != expected_type:
                                raise ValueError(
                                    f"{stage}/{node_type}.{path_id_name}="
                                    f"{path_id}没有引用{expected_type}路径"
                                )
        if expect_timing_edges and not any(
            relation == "timing_path" for _, relation, _ in graph.edge_types
        ):
            raise ValueError(f"{stage}已启用Timing边任务但图中没有相应标签边")
        if expect_timing_edges:
            if int(graph.timing_path_count) != len(timing_paths_by_id):
                raise ValueError(f"{stage}图中的Timing Path数量与CSV不一致")
            graph_edge_indices_by_path: dict[int, list[int]] = {}
            for edge_type in graph.edge_types:
                if edge_type[1] != "timing_path":
                    continue
                store = graph[edge_type]
                count = int(store.num_edges)
                for attribute in ("path_id", "path_type_id", "path_edge_index"):
                    if attribute not in store or store[attribute].numel() != count:
                        raise ValueError(
                            f"{stage}/{edge_type}缺少完整路径元数据{attribute}"
                        )
                for path_id, type_id, edge_index in zip(
                    store.path_id.tolist(),
                    store.path_type_id.tolist(),
                    store.path_edge_index.tolist(),
                ):
                    path = timing_paths_by_id.get(int(path_id))
                    if path is None or int(type_id) != int(path["path_type_id"]):
                        raise ValueError(
                            f"{stage}/{edge_type}的path_id或path_type_id错误"
                        )
                    graph_edge_indices_by_path.setdefault(
                        int(path_id), []
                    ).append(int(edge_index))
            if {
                path_id: sorted(indices)
                for path_id, indices in graph_edge_indices_by_path.items()
            } != {
                path_id: sorted(indices)
                for path_id, indices in timing_edge_indices_by_path.items()
            }:
                raise ValueError(f"{stage}图中的路径边序列与CSV不一致")
        auxiliary_edge_types = {
            edge_type
            for edge_type in graph.edge_types
            if edge_type[1] in AUXILIARY_RELATIONS
        }
        declared_auxiliary = {
            tuple(value.split("|")) for value in graph.auxiliary_edge_types
        }
        if declared_auxiliary != auxiliary_edge_types:
            raise ValueError(f"{stage}辅助边类型契约与实际edge store不一致")
        expected_supervision = {
            edge_type
            for edge_type in auxiliary_edge_types
            if edge_type[1] in SUPERVISION_RELATIONS
        }
        declared_supervision = {
            tuple(value.split("|")) for value in graph.supervision_edge_types
        }
        if declared_supervision != expected_supervision:
            raise ValueError(f"{stage}监督边类型契约错误")
        default_message_edges = {
            tuple(value.split("|"))
            for value in graph.default_message_passing_edge_types
        }
        if default_message_edges != set(LOGICAL_EDGE_TYPES):
            raise ValueError(f"{stage}默认消息边混入了辅助关系")
        for edge_type in graph.edge_types:
            schema = set(getattr(graph[edge_type], "edge_schema", []))
            if edge_type not in auxiliary_edge_types and schema & AUXILIARY_LABEL_COLUMNS:
                raise ValueError(
                    f"{stage}/{edge_type}核心edge_attr混入辅助标签列"
                )
        gate_schema = list(graph["gate"].x_schema)
        x_column = gate_schema.index("x_um")
        y_column = gate_schema.index("y_um")
        valid_column = gate_schema.index("placement_valid")
        invalid = graph["gate"].x[:, valid_column] == 0
        if not torch.all(torch.isnan(graph["gate"].x[invalid, x_column])):
            raise ValueError(f"{stage} graph.gate.x无效x坐标没有保留NaN")
        if not torch.all(torch.isnan(graph["gate"].x[invalid, y_column])):
            raise ValueError(f"{stage} graph.gate.x无效y坐标没有保留NaN")
        sidecar = json.loads(
            (
                output / "stages" / stage / "heterograph.metadata.json"
            ).read_text(encoding="utf-8")
        )
        geom_stats = sidecar["congestion_geom_stats"]
        if (
            geom_stats["construction"]
            != "four_shifted_2p1um_same_grid_undirected_degree_capped_nearest"
            or not math.isclose(
                float(geom_stats["window_width_um"]), 2.1, abs_tol=1e-12
            )
            or not math.isclose(
                float(geom_stats["window_height_um"]), 2.1, abs_tol=1e-12
            )
            or int(geom_stats["window_passes"]) != 4
        ):
            raise ValueError(
                f"{stage} Gate-Gate边不是四个平移2.1um同网格规则"
            )
        geom_edge_type = ("gate", "congestion_geom", "gate")
        expected_enabled = stage in {"cts", "route"}
        if bool(geom_stats["enabled"]) != expected_enabled:
            raise ValueError(f"{stage} Gate-Gate边启用状态错误")
        if expected_enabled and geom_edge_type not in graph.edge_types:
            raise ValueError(f"{stage}具备可信坐标但缺少Gate-Gate边类型")
        if not expected_enabled and geom_edge_type in graph.edge_types:
            raise ValueError(f"{stage}没有可信坐标但仍建立Gate-Gate边类型")
        if int(geom_stats["max_undirected_degree_per_window"]) != 5:
            raise ValueError(f"{stage} Gate-Gate单窗口最大无向度数配置不是5")
        if int(geom_stats["max_undirected_degree"]) != 20:
            raise ValueError(f"{stage} Gate-Gate四窗口合并最大无向度数配置不是20")
        if expected_enabled:
            edge_index = graph[geom_edge_type].edge_index
            pairs = {
                (int(source), int(target))
                for source, target in edge_index.t().tolist()
            }
            if any(source == target for source, target in pairs):
                raise ValueError(f"{stage} Gate-Gate边包含自环")
            if any((target, source) not in pairs for source, target in pairs):
                raise ValueError(f"{stage} Gate-Gate无向边没有双向存储")
            degree = torch.bincount(
                edge_index[0], minlength=int(graph["gate"].num_nodes)
            )
            observed_degree = int(degree.max())
            if observed_degree > 20:
                raise ValueError(f"{stage} Gate-Gate节点四窗口合并度数超过20")
            if observed_degree != int(
                geom_stats["max_undirected_degree_observed"]
            ):
                raise ValueError(f"{stage} Gate-Gate节点度数与元数据不一致")
        label_only_edge_types = set(graph.edge_types) - set(LOGICAL_EDGE_TYPES) - {
            geom_edge_type
        }
        for edge_type in label_only_edge_types:
            store = graph[edge_type]
            if "edge_y" not in store or "edge_y_mask" not in store:
                raise ValueError(f"{stage}/{edge_type}标签边缺少edge_y或mask")
            if stage == "route" and edge_type[1] in EDGE_SCHEMAS:
                schema = EDGE_SCHEMAS[edge_type[1]]
                if list(store.edge_schema) != schema or store.edge_attr.shape != (store.num_edges, len(schema)):
                    raise ValueError(f"{stage}/{edge_type}CTS时序弧输入schema错误")
                if store.edge_feature_source_stage != "cts" or not torch.isfinite(store.edge_attr).all():
                    raise ValueError(f"{stage}/{edge_type}时序弧特征来源或有限性错误")
                if store.edge_attr_valid_mask.shape != store.edge_attr.shape:
                    raise ValueError(f"{stage}/{edge_type}时序弧特征mask错误")
            elif "edge_attr" in store and store.edge_attr.shape[1] != 0:
                raise ValueError(f"{stage}/{edge_type}标签值混入模型输入edge_attr")

    reference = graphs[STAGES[0]]
    for stage in STAGES[1:]:
        graph = graphs[stage]
        for edge_type in LOGICAL_EDGE_TYPES:
            if not same_tensor(
                reference[edge_type].edge_index, graph[edge_type].edge_index
            ):
                raise ValueError(f"{stage}逻辑边{edge_type}与floorplan不一致")
        for node_type in LABEL_NODE_TYPES:
            if not same_float_tensor(
                reference[node_type].y, graph[node_type].y
            ):
                raise ValueError(f"{stage}/{node_type}标签与floorplan不一致")
            if not same_tensor(
                reference[node_type].y_valid_mask,
                graph[node_type].y_valid_mask,
            ):
                raise ValueError(f"{stage}/{node_type}标签mask与floorplan不一致")
        shared_edge_types = (
            set(reference.edge_types)
            - set(STAGE_SPECIFIC_EDGE_TYPES)
        )
        if shared_edge_types != (
            set(graph.edge_types) - set(STAGE_SPECIFIC_EDGE_TYPES)
        ):
            raise ValueError(f"{stage}共享边类型集合与floorplan不一致")
        for edge_type in shared_edge_types:
            if not same_tensor(
                reference[edge_type].edge_index,
                graph[edge_type].edge_index,
            ):
                raise ValueError(f"{stage}/{edge_type}共享边索引不一致")
            for attribute in (
                "edge_y",
                "edge_y_mask",
                "path_id",
                "path_type_id",
                "path_edge_index",
            ):
                comparison = (
                    same_tensor
                    if attribute.startswith("path_")
                    else same_float_tensor
                )
                if attribute in reference[edge_type] and not comparison(
                    reference[edge_type][attribute], graph[edge_type][attribute]
                ):
                    raise ValueError(
                        f"{stage}/{edge_type}/{attribute}共享边标签不一致"
                    )

    report = {
        "schema": "r2g2_four_stage_validation_v4",
        "status": "PASS",
        "base_graph": {
            "path": str(output / "base_graph/base_graph.pt"),
            "sha256": sha256(output / "base_graph/base_graph.pt"),
        },
        "shared_labels": {
            path.name: sha256(path)
            for path in sorted((output / "labels").glob("*.csv"))
        },
        "stages": stage_stats,
        "direct_base_stage_snapshots": direct_snapshot_stats,
        "checks": {
            "same_eight_csv_headers": True,
            "same_entity_keys_and_order": True,
            "missing_physical_values_are_nan": True,
            "graph_x_preserves_nan": True,
            "route_def_not_used_by_features": True,
            "same_logical_edge_index": True,
            "same_node_labels_and_masks": True,
            "same_shared_edge_labels_and_masks": True,
            "configured_irdrop_labels_are_nonempty": expect_irdrop,
            "configured_timing_labels_are_nonempty": expect_timing and not verified_empty_timing,
            "verified_no_constrained_paths": verified_empty_timing,
            "configured_timing_edge_labels_are_nonempty": expect_timing_edges,
            "timing_paths_preserved_by_path_id": expect_timing_edges,
            "timing_path_edge_order_is_complete": expect_timing_edges,
            "timing_node_point_arrival_labels_present": expect_timing,
            "route_derived_edge_labels_are_label_only": True,
            "auxiliary_relations_are_independent_edge_types": True,
            "auxiliary_payload_not_merged_into_core_edge_attr": True,
            "target_stage_snapshots_present": True,
            "target_stage_snapshots_not_model_input": True,
            "direct_base_to_placement_and_route_snapshots_present": True,
            "fixed_2p1um_4200dbu_congestion_grid": True,
            "stage_aware_trusted_coordinate_policy": True,
            "stage_aware_hpwl_and_congestion_feature_policy": True,
            "four_shifted_same_grid_undirected_degree5_per_window_gate_gate_edges": True,
        },
    }
    report_path = output / "four_stage.validation.json"
    report_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"[check] PASS: {report_path}")


if __name__ == "__main__":
    main()
