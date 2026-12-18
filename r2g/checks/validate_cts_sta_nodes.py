#!/usr/bin/env python3
"""验证正式Route图已原位加入CTS STA特征且保留Route监督标签。"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path
from typing import Any

import torch
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sta_arc_features import EDGE_SCHEMAS


def resolve(config_path: Path, value: str) -> Path:
    path = Path(value)
    return path.resolve() if path.is_absolute() else (config_path.parent / path).resolve()


def csv_count(path: Path) -> int:
    with path.open("r", encoding="utf-8", newline="") as stream:
        return sum(1 for _ in csv.DictReader(stream))


def validate_node_store(graph: Any, node_type: str) -> dict[str, Any]:
    store = graph[node_type]
    count = int(store.num_nodes)
    if store.x.ndim != 2 or store.x.shape[0] != count:
        raise ValueError(f"{node_type}: x形状错误 {tuple(store.x.shape)}")
    if store.x_valid_mask.shape != store.x.shape:
        raise ValueError(f"{node_type}: x_valid_mask形状错误")
    if store.x.shape[1] != len(store.x_schema):
        raise ValueError(f"{node_type}: x_schema与列数不一致")
    if len(store.x_unit) != len(store.x_schema):
        raise ValueError(f"{node_type}: x_unit与列数不一致")
    if not bool(torch.isfinite(store.x).all()):
        raise ValueError(f"{node_type}: x仍含NaN或Inf")
    if len(store.name) != count or len(set(store.name)) != count:
        raise ValueError(f"{node_type}: 节点名缺失或不唯一")
    if len(store.net_name) != count:
        raise ValueError(f"{node_type}: net_name长度错误")
    if store.r2g_node_index.numel() != count:
        raise ValueError(f"{node_type}: R2G映射长度错误")
    if store.r2g_mapping_valid.numel() != count:
        raise ValueError(f"{node_type}: R2G映射mask长度错误")
    if str(store.feature_source_stage) != "cts":
        raise ValueError(f"{node_type}: 特征来源不是CTS")
    if not bool(store.supervision_attached):
        raise ValueError(f"{node_type}: Route监督标签未保留")
    if "y" not in store or "y_valid_mask" not in store:
        raise ValueError(f"{node_type}: 缺少Route节点监督标签")
    if store.y.shape != store.y_valid_mask.shape or store.y.shape[1] != 16:
        raise ValueError(f"{node_type}: Route节点监督标签形状错误")
    if store.cts_feature_available.numel() != count:
        raise ValueError(f"{node_type}: cts_feature_available长度错误")
    return {
        "node_count": count,
        "feature_count": int(store.x.shape[1]),
        "finite_value_count": int(store.x.numel()),
        "source_value_valid_rate": (
            float(store.x_valid_mask.float().mean()) if store.x_valid_mask.numel() else 0.0
        ),
        "r2g_mapping_count": int(store.r2g_mapping_valid.sum()),
        "cts_feature_available_count": int(store.cts_feature_available.sum()),
        "route_only_masked_count": int((~store.cts_feature_available).sum()),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True)
    args = parser.parse_args()
    config_path = Path(args.config).resolve()
    cfg = json.loads(config_path.read_text(encoding="utf-8"))
    output = resolve(config_path, str(cfg["output_dir"]))
    report = output / "cts_sta_nodes.validation.json"
    if not bool(cfg.get("cts_sta_nodes_enabled", True)):
        payload = {"status": "SKIPPED", "reason": "cts_sta_nodes_enabled=false"}
        report.parent.mkdir(parents=True, exist_ok=True)
        report.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        print("[validate-cts-sta-nodes] skipped")
        return

    graph_path = output / "stages" / "route" / "heterograph.pt"
    if not graph_path.is_file():
        raise FileNotFoundError(graph_path)
    graph = torch.load(graph_path, map_location="cpu", weights_only=False)
    if graph.cts_sta_schema != "r2g2_route_graph_with_cts_sta_features_v1":
        raise ValueError("cts_sta_schema错误")
    if graph.cts_sta_input_stage != "cts" or graph.cts_sta_target_stage != "route":
        raise ValueError("输入/目标阶段语义错误")
    if not bool(graph.cts_sta_route_labels_attached) or not bool(graph.cts_sta_timing_arcs_attached):
        raise ValueError("正式Route图没有保留Route标签或时序弧")
    timing_relations = [
        edge_type
        for edge_type in graph.edge_types
        if edge_type[1] in {"cell_arc", "net_arc"}
    ]
    if not timing_relations:
        raise ValueError("正式Route图缺少cell_arc/net_arc")
    arc_count = 0
    for edge_type in timing_relations:
        store = graph[edge_type]
        arc_count += int(store.num_edges)
        if "edge_y" not in store or store.edge_y.shape[1] != 4:
            raise ValueError(f"{edge_type}: Route四通道延时标签缺失")
        schema = EDGE_SCHEMAS[edge_type[1]]
        if list(store.edge_schema) != schema or store.edge_attr.shape != (store.num_edges, len(schema)):
            raise ValueError(f"{edge_type}: 缺少正式PT中的CTS Arc输入特征")
        if store.edge_attr_valid_mask.shape != store.edge_attr.shape or not torch.isfinite(store.edge_attr).all():
            raise ValueError(f"{edge_type}: Arc特征mask或有限性错误")

    node_stats = {
        node_type: validate_node_store(graph, node_type)
        for node_type in ("sta_pin", "sta_port")
    }
    pin_schema = set(graph["sta_pin"].x_schema)
    required_pin_features = {
        "exists_at_cts", "cell_type_id", "pin_cap_fF", "is_cts_inserted_cell",
        "is_clock_buffer_cell", "pin_x_um", "pin_y_um", "net_fanout",
        "net_total_sink_cap_fF", "net_hpwl_estimate_um",
    }
    missing = required_pin_features - pin_schema
    if missing:
        raise ValueError(f"sta_pin缺少关键CTS特征: {sorted(missing)}")

    feature_dir = output / "stages" / "route" / "cts_features"
    pin_csv = feature_dir / "nodes_sta_pin.csv"
    port_csv = feature_dir / "nodes_sta_port.csv"
    if csv_count(pin_csv) != node_stats["sta_pin"]["node_count"]:
        raise ValueError("nodes_sta_pin.csv行数与图不一致")
    if csv_count(port_csv) != node_stats["sta_port"]["node_count"]:
        raise ValueError("nodes_sta_port.csv行数与图不一致")

    summary_path = output / "stages" / "route" / "cts_sta_features.summary.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    if bool(summary.get("route_values_used_in_x", True)):
        raise ValueError("摘要显示Route数值进入了x")
    if bool(summary.get("duplicate_cts_to_route_pt_created", True)):
        raise ValueError("仍生成了重复cts_to_route PT")
    if int(summary["sta_pin_route_count"]) != node_stats["sta_pin"]["node_count"]:
        raise ValueError("摘要sta_pin_route_count与图不一致")
    if int(summary["sta_port_route_count"]) != node_stats["sta_port"]["node_count"]:
        raise ValueError("摘要sta_port_route_count与图不一致")

    payload = {
        "status": "PASS",
        "schema": "r2g2_route_graph_cts_sta_features_validation_v1",
        "graph": str(graph_path),
        "causal_cutoff": "CTS",
        "arc_feature_schema": str(graph.sta_arc_feature_schema),
        "slew_quality_schema": str(getattr(graph, 'timing_slew_quality_schema', '')),
        "route_labels_present": True,
        "timing_arcs_present": True,
        "timing_arc_count": arc_count,
        "duplicate_cts_to_route_pt_created": False,
        "nodes": node_stats,
        "cts_inserted_pin_count": int(summary["cts_inserted_pin_count"]),
        "inserted_buffer_pin_count": int(summary["inserted_buffer_pin_count"]),
        "summary": str(summary_path),
    }
    report.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"[validate-cts-sta-nodes] PASS: {report}")


if __name__ == "__main__":
    main()
