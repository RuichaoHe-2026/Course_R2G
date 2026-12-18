#!/usr/bin/env python3
"""验证v6 STA节点、唯一物理弧、四通道标签和path_id→arc_id引用。"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import torch
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sta_arc_features import EDGE_SCHEMAS, VERSION


STAGES = ("floorplan", "placement", "cts", "route")
ARC_SCHEMA = [
    "early_rise_delay_ns",
    "early_fall_delay_ns",
    "late_rise_delay_ns",
    "late_fall_delay_ns",
]
NODE_SCHEMA = [
    f"{channel}_{quantity}_ns"
    for quantity in ("arrival", "required", "slack", "slew")
    for channel in ("early_rise", "early_fall", "late_rise", "late_fall")
]


def resolve(config_path: Path, value: str) -> Path:
    path = Path(value)
    return path.resolve() if path.is_absolute() else (config_path.parent / path).resolve()


def same(left: torch.Tensor, right: torch.Tensor) -> bool:
    if left.dtype.is_floating_point:
        return torch.allclose(left, right, equal_nan=True)
    return torch.equal(left, right)


def validate_graph(graph: Any, stage: str) -> dict[str, Any]:
    if graph.timing_v6_schema != "r2g2_sta_timing_graph_v1":
        raise ValueError(f"{stage}: timing_v6_schema错误")
    legacy = [edge_type for edge_type in graph.edge_types if edge_type[1] == "timing_path"]
    if legacy:
        raise ValueError(f"{stage}: v6仍包含旧timing_path关系: {legacy}")
    for node_type in ("sta_pin", "sta_port"):
        store = graph[node_type]
        if list(store.y_schema) != NODE_SCHEMA:
            raise ValueError(f"{stage}/{node_type}: y_schema错误")
        if store.y.shape != store.y_valid_mask.shape or store.y.shape[1] != 16:
            raise ValueError(f"{stage}/{node_type}: y或mask维度错误")
        if not torch.equal(torch.isfinite(store.y), store.y_valid_mask):
            raise ValueError(f"{stage}/{node_type}: NaN与mask不一致")
        if store.r2g_node_index.numel() != store.num_nodes:
            raise ValueError(f"{stage}/{node_type}: R2G映射长度错误")

    arc_ids: list[int] = []
    relation_counts: dict[str, int] = {}
    for edge_type in graph.edge_types:
        if edge_type[1] not in {"cell_arc", "net_arc"}:
            continue
        store = graph[edge_type]
        count = int(store.num_edges)
        relation_counts["|".join(edge_type)] = count
        if list(store.edge_y_schema) != ARC_SCHEMA:
            raise ValueError(f"{stage}/{edge_type}: edge_y_schema错误")
        if store.edge_y.shape != (count, 4) or store.edge_y_mask.shape != (count, 4):
            raise ValueError(f"{stage}/{edge_type}: 四通道延时维度错误")
        if not torch.equal(torch.isfinite(store.edge_y), store.edge_y_mask):
            raise ValueError(f"{stage}/{edge_type}: 延时NaN与mask不一致")
        if stage == "route":
            schema = EDGE_SCHEMAS[edge_type[1]]
            if getattr(graph, 'sta_arc_feature_schema', '') != VERSION:
                raise ValueError(f"{stage}: 缺少新版CTS Arc特征")
            if list(store.edge_schema) != schema or store.edge_attr.shape != (count, len(schema)):
                raise ValueError(f"{stage}/{edge_type}: Arc输入特征维度/schema错误")
            if store.edge_attr_valid_mask.shape != store.edge_attr.shape or not torch.isfinite(store.edge_attr).all():
                raise ValueError(f"{stage}/{edge_type}: Arc输入特征mask或有限性错误")
            if store.edge_feature_source_stage != 'cts':
                raise ValueError(f"{stage}/{edge_type}: Arc输入特征不是CTS来源")
        elif store.edge_attr.shape != (count, 0):
            raise ValueError(f"{stage}/{edge_type}: 非Route监督快照尚不提供CTS Arc输入")
        arc_ids.extend(int(value) for value in store.arc_id.tolist())
    expected = list(range(int(graph.timing_v6_arc_count)))
    if sorted(arc_ids) != expected:
        raise ValueError(f"{stage}: arc_id不唯一、不连续或关系中有遗漏")

    occurrence_fields = (
        graph.timing_v6_path_id,
        graph.timing_v6_path_edge_index,
        graph.timing_v6_path_arc_id,
        graph.timing_v6_path_channel_id,
        graph.timing_v6_path_source_arrival_ns,
        graph.timing_v6_path_target_arrival_ns,
        graph.timing_v6_path_incremental_delay_ns,
    )
    lengths = {int(value.numel()) for value in occurrence_fields}
    if lengths != {int(graph.timing_v6_path_occurrence_count)}:
        raise ValueError(f"{stage}: path occurrence数组长度不一致")
    if graph.timing_v6_path_arc_id.numel():
        if int(graph.timing_v6_path_arc_id.min()) < 0 or int(graph.timing_v6_path_arc_id.max()) >= len(expected):
            raise ValueError(f"{stage}: path引用不存在的arc_id")
        if int(graph.timing_v6_path_id.min()) < 0 or int(graph.timing_v6_path_id.max()) >= int(graph.timing_v6_path_count):
            raise ValueError(f"{stage}: path_id越界")
        if int(graph.timing_v6_path_channel_id.min()) < 0 or int(graph.timing_v6_path_channel_id.max()) > 3:
            raise ValueError(f"{stage}: channel_id越界")
    return {
        "sta_pin_count": int(graph["sta_pin"].num_nodes),
        "sta_port_count": int(graph["sta_port"].num_nodes),
        "arc_count": len(arc_ids),
        "path_count": int(graph.timing_v6_path_count),
        "path_occurrence_count": int(graph.timing_v6_path_occurrence_count),
        "relation_counts": relation_counts,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True)
    args = parser.parse_args()
    config_path = Path(args.config).resolve()
    cfg = json.loads(config_path.read_text(encoding="utf-8"))
    output = resolve(config_path, str(cfg["output_dir"]))
    report_path = output / "timing_v6.validation.json"
    if not bool(cfg.get("timing_v6_enabled", False)):
        payload = {"status": "SKIPPED", "reason": "timing_v6_enabled=false"}
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        print("[validate-timing-v6] skipped")
        return

    graphs = {
        stage: torch.load(
            output / "stages" / stage / "heterograph.pt",
            map_location="cpu",
            weights_only=False,
        )
        for stage in STAGES
    }
    stats = {stage: validate_graph(graph, stage) for stage, graph in graphs.items()}
    reference = graphs[STAGES[0]]
    shared_tensors = (
        "timing_v6_path_id",
        "timing_v6_path_edge_index",
        "timing_v6_path_arc_id",
        "timing_v6_path_channel_id",
        "timing_v6_path_source_arrival_ns",
        "timing_v6_path_target_arrival_ns",
        "timing_v6_path_incremental_delay_ns",
    )
    timing_relations = [
        edge_type
        for edge_type in reference.edge_types
        if edge_type[1] in {"cell_arc", "net_arc"}
    ]
    for stage in STAGES[1:]:
        graph = graphs[stage]
        for attribute in shared_tensors:
            if not same(getattr(reference, attribute), getattr(graph, attribute)):
                raise ValueError(f"{stage}: {attribute}与floorplan不一致")
        for node_type in ("sta_pin", "sta_port"):
            if reference[node_type].name != graph[node_type].name:
                raise ValueError(f"{stage}/{node_type}: 节点顺序不一致")
            if not same(reference[node_type].y, graph[node_type].y):
                raise ValueError(f"{stage}/{node_type}: 标签不一致")
        for edge_type in timing_relations:
            for attribute in ("edge_index", "arc_id", "edge_y", "edge_y_mask"):
                if not same(reference[edge_type][attribute], graph[edge_type][attribute]):
                    raise ValueError(f"{stage}/{edge_type}: {attribute}不一致")

    summary_path = output / "labels" / "timing_v6" / "timing_v6.summary.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    if int(summary["paths"]["missing_arc_occurrences"]) != 0:
        raise ValueError("仍有代表路径相邻Point无法映射到唯一物理弧")
    if int(summary["paths"]["fully_mapped_path_count"]) != int(summary["paths"]["path_count"]):
        raise ValueError("不是所有代表路径都完整映射到arc_id")

    payload = {
        "status": "PASS",
        "schema": "r2g2_sta_timing_graph_validation_v1",
        "stages": stats,
        "summary_file": str(summary_path),
    }
    report_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[validate-timing-v6] PASS: {report_path}")


if __name__ == "__main__":
    main()
