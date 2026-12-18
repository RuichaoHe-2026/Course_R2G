#!/usr/bin/env python3
"""供步骤06复用的CTS STA节点特征实现，也可单独用于修复旧Route图。

这个辅助模块不生成重复的``cts_to_route/heterograph.pt``。第06步先在正式Route图
中建立STA节点、时序弧和Route监督标签；本模块随后按稳定节点名把CTS DEF、
Liberty、LEF、SDC产生的特征写入同一张图的``x``。Route阶段才出现的节点保留
监督拓扑，但其CTS特征置零且mask为false，避免把Route数值真值混进输入特征。
"""

from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import math
import tempfile
from collections import defaultdict
from pathlib import Path
from typing import Any

import torch


ROOT = Path(__file__).resolve().parent


def load_feature_helpers() -> Any:
    path = ROOT / "02_extract_features.py"
    spec = importlib.util.spec_from_file_location("r2g_v6_feature_helpers", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"无法加载特征解析函数: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


F = load_feature_helpers()


def load_arc_feature_helpers() -> Any:
    spec = importlib.util.spec_from_file_location("r2g_cts_arc_features", ROOT / "sta_arc_features.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


A = load_arc_feature_helpers()
_sq_spec = importlib.util.spec_from_file_location("r2g_cts_slew_quality", ROOT / "sta_slew_quality.py")
SQ = importlib.util.module_from_spec(_sq_spec)
_sq_spec.loader.exec_module(SQ)


def extend_cts_static_paths(snapshot, lib_paths, lef_paths, config_path, cfg):
    """Discover macro libraries from CTS masters, never from a Route report."""
    technology = cfg.get("technology_root")
    if not technology:
        return lib_paths, lef_paths
    tech = Path(technology)
    if not tech.is_absolute():
        tech = (config_path.parent / tech).resolve()
    libs, lefs = list(lib_paths), list(lef_paths)
    for master in sorted({str(c["master"]) for c in snapshot["components"].values()}):
        for directory, suffix, paths in (("lib", ".lib", libs), ("lef", ".lef", lefs)):
            candidate = tech / directory / (master + suffix)
            if candidate.is_file() and candidate not in paths:
                paths.append(candidate)
    return libs, lefs


PIN_FEATURES = [
    "exists_at_cts",
    # Liberty / Pin语义
    "pin_type_id",
    "pin_role_id",
    "pin_direction_id",
    "pin_cap_fF",
    "pin_max_transition_ns",
    "pin_max_capacitance_fF",
    "lib_pin_valid",
    "is_clock_pin",
    "is_data_pin",
    "is_reset_pin",
    "is_set_pin",
    "is_enable_pin",
    "is_sequential_pin",
    "is_combinational_pin",
    "is_driver_pin",
    "is_sink_pin",
    "is_timing_startpoint",
    "is_timing_endpoint",
    # Owner Cell语义和CTS插入来源
    "cell_type_id",
    "cell_function_id",
    "owner_drive_strength",
    "cell_area_um2",
    "cell_leakage_power",
    "owner_width_um",
    "owner_height_um",
    "lib_cell_valid",
    "lef_cell_valid",
    "is_sequential_cell",
    "is_buffer_cell",
    "is_inverter_cell",
    "is_clock_buffer_cell",
    "is_clock_gate_cell",
    "is_physical_only_cell",
    "is_post_synthesis_cell",
    "is_pre_cts_inserted_cell",
    "is_cts_inserted_cell",
    "placement_status_id",
    "orientation_id",
    "placement_valid",
    # CTS几何
    "owner_x_um",
    "owner_y_um",
    "owner_center_x_um",
    "owner_center_y_um",
    "pin_x_um",
    "pin_y_um",
    "pin_x_normalized",
    "pin_y_normalized",
    "distance_to_die_left_um",
    "distance_to_die_right_um",
    "distance_to_die_bottom_um",
    "distance_to_die_top_um",
    "pin_position_valid",
    # CTS物理网络上下文；后续也会作为net_arc特征的来源
    "net_type_id",
    "is_clock_net",
    "clock_domain_id",
    "clock_period_ns",
    "clock_uncertainty_ns",
    "clock_constraint_valid",
    "net_pin_count",
    "net_fanout",
    "net_num_drivers",
    "net_num_sinks",
    "net_total_sink_cap_fF",
    "net_bbox_width_um",
    "net_bbox_height_um",
    "net_hpwl_estimate_um",
    "net_position_coverage",
    "net_geometry_valid",
    "distance_to_net_driver_um",
    "driver_distance_valid",
]


PORT_FEATURES = [
    "exists_at_cts",
    "pin_direction_id",
    "pin_role_id",
    "pin_layer_id",
    "is_clock_port",
    "is_driver_pin",
    "is_sink_pin",
    "is_timing_startpoint",
    "is_timing_endpoint",
    "clock_domain_id",
    "clock_period_ns",
    "clock_uncertainty_ns",
    "clock_constraint_valid",
    "input_delay_ns",
    "output_delay_ns",
    "io_constraint_valid",
    "pin_x_um",
    "pin_y_um",
    "pin_x_normalized",
    "pin_y_normalized",
    "distance_to_die_left_um",
    "distance_to_die_right_um",
    "distance_to_die_bottom_um",
    "distance_to_die_top_um",
    "pin_position_valid",
    "net_type_id",
    "is_clock_net",
    "net_pin_count",
    "net_fanout",
    "net_num_drivers",
    "net_num_sinks",
    "net_total_sink_cap_fF",
    "net_bbox_width_um",
    "net_bbox_height_um",
    "net_hpwl_estimate_um",
    "net_position_coverage",
    "net_geometry_valid",
    "distance_to_net_driver_um",
    "driver_distance_valid",
]


def resolve(config_path: Path, value: str, required: bool = True) -> Path | None:
    if not value:
        if required:
            raise ValueError("配置缺少必要路径")
        return None
    path = Path(value)
    path = path.resolve() if path.is_absolute() else (config_path.parent / path).resolve()
    if required and not path.is_file():
        raise FileNotFoundError(path)
    return path


def resolve_many(config_path: Path, value: str | list[str]) -> list[Path]:
    values = value if isinstance(value, list) else [value]
    paths: list[Path] = []
    for item in values:
        path = resolve(config_path, str(item), True)
        assert path is not None
        paths.append(path)
    return paths


def output_root(config_path: Path, cfg: dict[str, Any]) -> Path:
    path = Path(str(cfg["output_dir"]))
    return path.resolve() if path.is_absolute() else (config_path.parent / path).resolve()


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


def write_csv(path: Path, rows: list[dict[str, Any]], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    temporary.replace(path)


def finite(value: Any) -> bool:
    try:
        return math.isfinite(float(value))
    except (TypeError, ValueError):
        return False


def rows_to_tensors(
    rows: list[dict[str, Any]], columns: list[str]
) -> tuple[torch.Tensor, torch.Tensor]:
    values: list[list[float]] = []
    masks: list[list[bool]] = []
    for row in rows:
        row_values: list[float] = []
        row_masks: list[bool] = []
        for column in columns:
            value = row.get(column, float("nan"))
            valid = finite(value)
            row_values.append(float(value) if valid else 0.0)
            row_masks.append(valid)
        values.append(row_values)
        masks.append(row_masks)
    return (
        torch.tensor(values, dtype=torch.float32)
        if values
        else torch.empty((0, len(columns)), dtype=torch.float32),
        torch.tensor(masks, dtype=torch.bool)
        if masks
        else torch.empty((0, len(columns)), dtype=torch.bool),
    )


def die_um(snapshot: dict[str, Any]) -> tuple[float, float, float, float]:
    scale = float(snapshot["dbu"])
    return tuple(float(value) / scale for value in snapshot["die"])


def owner_geometry(
    component: dict[str, Any], lef: dict[str, dict[str, Any]], dbu: float
) -> dict[str, float | int]:
    macro = lef.get(str(component.get("master", "")).upper(), {})
    width, height = F.oriented_size(
        float(macro.get("width", 0.0)),
        float(macro.get("height", 0.0)),
        str(component.get("orient", "N")),
    )
    valid = component.get("x") is not None and component.get("y") is not None
    x = float(component.get("x") or 0.0) / dbu if valid else float("nan")
    y = float(component.get("y") or 0.0) / dbu if valid else float("nan")
    return {
        "owner_x_um": x,
        "owner_y_um": y,
        "owner_center_x_um": x + width / 2.0 if valid else float("nan"),
        "owner_center_y_um": y + height / 2.0 if valid else float("nan"),
        "owner_width_um": width,
        "owner_height_um": height,
        "placement_valid": int(valid),
        "lef_cell_valid": int(bool(macro)),
    }


def base_entity_maps(graph: Any) -> tuple[set[str], dict[tuple[str, str], int], dict[str, int]]:
    gates = set(str(value) for value in getattr(graph["gate"], "inst_name", []))
    pin_map = {
        (str(instance), str(pin)): index
        for index, (instance, pin) in enumerate(
            zip(graph["pin"].inst_name, graph["pin"].pin_name)
        )
    }
    port_map = {
        str(name): index
        for index, name in enumerate(graph["io_pin"].iopin_name)
    }
    return gates, pin_map, port_map


def connected_entities(snapshot: dict[str, Any]) -> tuple[
    dict[tuple[str, str], str], dict[str, str], dict[str, list[tuple[str, ...]]]
]:
    pin_to_net: dict[tuple[str, str], str] = {}
    port_to_net: dict[str, str] = {}
    endpoints: dict[str, list[tuple[str, ...]]] = defaultdict(list)
    for net_name, info in snapshot["nets"].items():
        if str(info.get("use", "")).upper() in {"POWER", "GROUND"}:
            continue
        for instance, pin_name in info.get("connections", []):
            if instance == "PIN":
                previous = port_to_net.get(pin_name)
                if previous is not None and previous != net_name:
                    raise ValueError(f"CTS端口{pin_name}同时连接{previous}和{net_name}")
                port_to_net[pin_name] = net_name
                endpoints[net_name].append(("sta_port", pin_name))
            else:
                key = (instance, pin_name)
                previous = pin_to_net.get(key)
                if previous is not None and previous != net_name:
                    raise ValueError(f"CTS Pin{key}同时连接{previous}和{net_name}")
                pin_to_net[key] = net_name
                endpoints[net_name].append(("sta_pin", instance, pin_name))
    for name, info in snapshot["iopins"].items():
        net_name = str(info.get("net", ""))
        if not net_name:
            continue
        if name not in port_to_net:
            port_to_net[name] = net_name
            endpoints[net_name].append(("sta_port", name))
    for net_name in endpoints:
        endpoints[net_name] = list(dict.fromkeys(endpoints[net_name]))
    return pin_to_net, port_to_net, dict(endpoints)


def clock_domains(
    snapshot: dict[str, Any],
    sdc: dict[str, Any],
    pin_to_net: dict[tuple[str, str], str],
    lib: dict[str, Any],
) -> dict[str, dict[str, Any]]:
    """从SDC根端口沿CTS buffer/inverter/clock-gate传播时钟域。"""

    domains: dict[str, dict[str, Any]] = {}
    clocks_by_root = {
        root: clock
        for clock in sdc["clocks"]
        for root in clock.get("root_ports", [])
    }
    for root, clock in clocks_by_root.items():
        net_name = str(snapshot["iopins"].get(root, {}).get("net", ""))
        if net_name:
            domains[net_name] = clock

    instance_nets: dict[str, list[tuple[str, str]]] = defaultdict(list)
    for (instance, pin_name), net_name in pin_to_net.items():
        instance_nets[instance].append((pin_name, net_name))
    propagating_functions = {"BUFFER", "INVERTER", "CLOCK_BUFFER", "CLOCK_GATE"}
    changed = True
    while changed:
        changed = False
        for instance, pins in instance_nets.items():
            component = snapshot["components"].get(instance, {})
            master = str(component.get("master", ""))
            lib_cell = lib["cells"].get(master.upper(), {})
            if F.cell_function_name(master, lib_cell) not in propagating_functions:
                continue
            incoming = {
                domains[net_name]["name"]: domains[net_name]
                for pin_name, net_name in pins
                if str(lib_cell.get("pins", {}).get(pin_name, {}).get("direction", "")).upper()
                in {"INPUT", "INOUT", "FEEDTHRU"}
                and net_name in domains
            }
            if len(incoming) != 1:
                continue
            clock = next(iter(incoming.values()))
            for pin_name, net_name in pins:
                direction = str(
                    lib_cell.get("pins", {}).get(pin_name, {}).get("direction", "")
                ).upper()
                if direction not in {"OUTPUT", "INOUT", "FEEDTHRU"}:
                    continue
                if net_name not in domains:
                    domains[net_name] = clock
                    changed = True
    return domains


def build_rows(
    graph: Any,
    snapshot: dict[str, Any],
    pre_cts: dict[str, Any],
    lib: dict[str, Any],
    lef: dict[str, dict[str, Any]],
    sdc: dict[str, Any],
    maps: dict[str, dict[str, int]],
    design: str,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    base_gates, base_pin_map, base_port_map = base_entity_maps(graph)
    pin_to_net, port_to_net, endpoints = connected_entities(snapshot)
    domain_by_net = clock_domains(snapshot, sdc, pin_to_net, lib)
    unknown_domain_id = F.encode_id(maps, "clock_domain_id", "UNKNOWN")
    bounds = die_um(snapshot)
    dbu = float(snapshot["dbu"])
    pre_cts_instances = set(pre_cts["components"])

    pin_rows: list[dict[str, Any]] = []
    endpoint_rows: dict[tuple[str, ...], dict[str, Any]] = {}
    for instance, pin_name in sorted(pin_to_net):
        component = snapshot["components"].get(instance)
        if component is None:
            raise ValueError(f"CTS NETS引用不存在的COMPONENT: {instance}/{pin_name}")
        master = str(component.get("master", ""))
        lib_cell = lib["cells"].get(master.upper(), {})
        lib_pin = lib_cell.get("pins", {}).get(pin_name, {})
        direction = str(lib_pin.get("direction", "")).upper() or "UNKNOWN"
        function = F.cell_function_name(master, lib_cell)
        pin_type = F.pin_type_name(master, pin_name, lib)
        role = F.pin_role_name(pin_type, direction, function)
        net_name = pin_to_net[(instance, pin_name)]
        clock = domain_by_net.get(net_name)
        row: dict[str, Any] = {
            "graph_id": design,
            "name": f"{instance}/{pin_name}",
            "instance_name": instance,
            "pin_name": pin_name,
            "master": master,
            "net_name": net_name,
            "source_stage": "cts",
            "r2g_node_index": base_pin_map.get((instance, pin_name), -1),
            "r2g_mapping_valid": int((instance, pin_name) in base_pin_map),
            "pin_type_id": F.encode_id(maps, "pin_type_id", pin_type),
            "pin_role_id": F.encode_id(maps, "pin_role_id", role),
            "pin_direction_id": F.encode_id(maps, "pin_direction_id", direction),
            "pin_cap_fF": float(lib_pin.get("cap_fF", 0.0)),
            "pin_max_transition_ns": float(lib_pin.get("max_transition_ns", 0.0)),
            "pin_max_capacitance_fF": float(lib_pin.get("max_capacitance_fF", 0.0)),
            "lib_pin_valid": int(bool(lib_pin)),
            "is_clock_pin": int(role == "CLOCK"),
            "is_data_pin": int(role == "DATA"),
            "is_reset_pin": int(role == "RESET"),
            "is_set_pin": int(role == "SET"),
            "is_enable_pin": int(role == "ENABLE"),
            "is_sequential_pin": int(function in {"SEQUENTIAL_FF", "SEQUENTIAL_LATCH"}),
            "is_combinational_pin": int(
                function
                not in {"SEQUENTIAL_FF", "SEQUENTIAL_LATCH", "PHYSICAL_ONLY", "UNKNOWN"}
            ),
            "is_driver_pin": int(direction in {"OUTPUT", "INOUT", "FEEDTHRU"}),
            "is_sink_pin": int(direction in {"INPUT", "INOUT", "FEEDTHRU"}),
            "is_timing_startpoint": int(role == "Q"),
            "is_timing_endpoint": int(role == "DATA"),
            "cell_type_id": F.encode_id(maps, "cell_type_id", master),
            "cell_function_id": F.encode_id(maps, "cell_function_id", function),
            "owner_drive_strength": F.drive_strength(master),
            "cell_area_um2": float(lib_cell.get("area", 0.0)),
            "cell_leakage_power": float(lib_cell.get("power", 0.0)),
            "lib_cell_valid": int(bool(lib_cell)),
            "is_sequential_cell": int(function in {"SEQUENTIAL_FF", "SEQUENTIAL_LATCH"}),
            "is_buffer_cell": int(function == "BUFFER"),
            "is_inverter_cell": int(function == "INVERTER"),
            "is_clock_buffer_cell": int(function == "CLOCK_BUFFER"),
            "is_clock_gate_cell": int(function == "CLOCK_GATE"),
            "is_physical_only_cell": int(function == "PHYSICAL_ONLY"),
            "is_post_synthesis_cell": int(instance in base_gates),
            "is_pre_cts_inserted_cell": int(instance in pre_cts_instances and instance not in base_gates),
            "is_cts_inserted_cell": int(instance not in pre_cts_instances),
            "placement_status_id": F.encode_id(
                maps, "placement_status_id", str(component.get("status", ""))
            ),
            "orientation_id": F.encode_id(
                maps, "orientation_id", str(component.get("orient", ""))
            ),
            "clock_domain_id": (
                F.encode_id(maps, "clock_domain_id", str(clock["domain_raw"]))
                if clock
                else unknown_domain_id
            ),
            "clock_period_ns": float(clock.get("period_ns", 0.0)) if clock else 0.0,
            "clock_uncertainty_ns": float(clock.get("uncertainty_ns", 0.0)) if clock else 0.0,
            "clock_constraint_valid": int(clock is not None),
        }
        row.update(owner_geometry(component, lef, dbu))
        row.update(F.pin_position_features(component, pin_name, dbu, lef, bounds))
        pin_rows.append(row)
        endpoint_rows[("sta_pin", instance, pin_name)] = row

    port_rows: list[dict[str, Any]] = []
    for port_name in sorted(set(snapshot["iopins"]) | set(port_to_net)):
        physical = snapshot["iopins"].get(port_name, {})
        net_name = port_to_net.get(port_name, str(physical.get("net", "")))
        direction = str(physical.get("direction", "")).upper() or "UNKNOWN"
        is_clock = port_name in sdc["clock_ports"]
        role = F.io_pin_role_name(direction, is_clock)
        clock = domain_by_net.get(net_name)
        input_constraint = sdc["input_delays"].get(port_name, {})
        output_constraint = sdc["output_delays"].get(port_name, {})
        positioned = physical.get("x") is not None and physical.get("y") is not None
        x = float(physical.get("x") or 0.0) / dbu if positioned else float("nan")
        y = float(physical.get("y") or 0.0) / dbu if positioned else float("nan")
        layer = F.normalized_layer_name(str(physical.get("layer", "")))
        row = {
            "graph_id": design,
            "name": port_name,
            "port_name": port_name,
            "net_name": net_name,
            "direction": direction,
            "layer": str(physical.get("layer", "")),
            "source_stage": "cts",
            "r2g_node_index": base_port_map.get(port_name, -1),
            "r2g_mapping_valid": int(port_name in base_port_map),
            "pin_direction_id": F.encode_id(maps, "pin_direction_id", direction),
            "pin_role_id": F.encode_id(maps, "pin_role_id", role),
            "pin_layer_id": F.encode_id(maps, "pin_layer_id", layer),
            "is_clock_port": int(is_clock),
            # Top-level INPUT驱动芯片内部，OUTPUT接收芯片内部信号。
            "is_driver_pin": int(direction in {"INPUT", "INOUT", "FEEDTHRU"}),
            "is_sink_pin": int(direction in {"OUTPUT", "INOUT", "FEEDTHRU"}),
            "is_timing_startpoint": int(
                direction in {"INPUT", "INOUT", "FEEDTHRU"} and not is_clock
            ),
            "is_timing_endpoint": int(direction in {"OUTPUT", "INOUT", "FEEDTHRU"}),
            "clock_domain_id": (
                F.encode_id(maps, "clock_domain_id", str(clock["domain_raw"]))
                if clock
                else unknown_domain_id
            ),
            "clock_period_ns": float(clock.get("period_ns", 0.0)) if clock else 0.0,
            "clock_uncertainty_ns": float(clock.get("uncertainty_ns", 0.0)) if clock else 0.0,
            "clock_constraint_valid": int(clock is not None),
            "input_delay_ns": float(input_constraint.get("delay_ns", 0.0)),
            "output_delay_ns": float(output_constraint.get("delay_ns", 0.0)),
            "io_constraint_valid": int(bool(input_constraint or output_constraint)),
            "pin_x_um": x,
            "pin_y_um": y,
        }
        row.update(F.point_position_features(x, y, positioned, bounds))
        port_rows.append(row)
        endpoint_rows[("sta_port", port_name)] = row

    # 按CTS网络计算因果可用的扇出、Liberty负载和几何估计，并复制到端点节点。
    for net_name, net_endpoints in endpoints.items():
        rows = [endpoint_rows[key] for key in net_endpoints if key in endpoint_rows]
        if not rows:
            continue
        drivers = [row for row in rows if int(row.get("is_driver_pin", 0))]
        sinks = [row for row in rows if int(row.get("is_sink_pin", 0))]
        positions = [
            (float(row["pin_x_um"]), float(row["pin_y_um"]))
            for row in rows
            if int(row.get("pin_position_valid", 0)) and finite(row.get("pin_x_um")) and finite(row.get("pin_y_um"))
        ]
        driver_positions = [
            (float(row["pin_x_um"]), float(row["pin_y_um"]))
            for row in drivers
            if int(row.get("pin_position_valid", 0)) and finite(row.get("pin_x_um")) and finite(row.get("pin_y_um"))
        ]
        coverage = len(positions) / len(rows)
        if len(positions) >= 2:
            xs, ys = zip(*positions)
            bbox_width = max(xs) - min(xs)
            bbox_height = max(ys) - min(ys)
            hpwl = bbox_width + bbox_height
        else:
            bbox_width = bbox_height = hpwl = float("nan")
        net_info = snapshot["nets"].get(net_name, {})
        is_clock_net = int(net_name in domain_by_net or str(net_info.get("use", "")).upper() == "CLOCK")
        net_type = F.net_type_name(net_name, str(net_info.get("use", "")), sdc["clock_ports"])
        common = {
            "net_type_id": F.encode_id(maps, "net_type_id", net_type),
            "is_clock_net": is_clock_net,
            "net_pin_count": len(rows),
            "net_fanout": len(sinks),
            "net_num_drivers": len(drivers),
            "net_num_sinks": len(sinks),
            "net_total_sink_cap_fF": sum(float(row.get("pin_cap_fF", 0.0)) for row in sinks),
            "net_sink_cap_complete": int(all(bool(row.get("lib_pin_valid")) for row in sinks)),
            "net_bbox_width_um": bbox_width,
            "net_bbox_height_um": bbox_height,
            "net_hpwl_estimate_um": hpwl,
            "net_position_coverage": coverage,
            "net_geometry_valid": int(len(positions) >= 2 and len(positions) == len(rows)),
        }
        for row in rows:
            row.update(common)
            if (
                driver_positions
                and int(row.get("pin_position_valid", 0))
                and finite(row.get("pin_x_um"))
                and finite(row.get("pin_y_um"))
            ):
                x, y = float(row["pin_x_um"]), float(row["pin_y_um"])
                row["distance_to_net_driver_um"] = min(
                    math.hypot(x - dx, y - dy) for dx, dy in driver_positions
                )
                row["driver_distance_valid"] = 1
            else:
                row["distance_to_net_driver_um"] = float("nan")
                row["driver_distance_valid"] = 0

    # DEF PINS中若存在没有NETS端点的端口，也必须得到完整的默认网络字段。
    for row in [*pin_rows, *port_rows]:
        for key, value in {
            "net_type_id": F.encode_id(maps, "net_type_id", "UNKNOWN"),
            "is_clock_net": 0,
            "net_pin_count": 0,
            "net_fanout": 0,
            "net_num_drivers": 0,
            "net_num_sinks": 0,
            "net_total_sink_cap_fF": 0.0,
            "net_sink_cap_complete": 0,
            "net_bbox_width_um": float("nan"),
            "net_bbox_height_um": float("nan"),
            "net_hpwl_estimate_um": float("nan"),
            "net_position_coverage": 0.0,
            "net_geometry_valid": 0,
            "distance_to_net_driver_um": float("nan"),
            "driver_distance_valid": 0,
        }.items():
            row.setdefault(key, value)

    stats = {
        "sta_pin_count": len(pin_rows),
        "sta_port_count": len(port_rows),
        "cts_component_count": len(snapshot["components"]),
        "post_synthesis_pin_count": sum(int(row["is_post_synthesis_cell"]) for row in pin_rows),
        "pre_cts_inserted_pin_count": sum(int(row["is_pre_cts_inserted_cell"]) for row in pin_rows),
        "cts_inserted_pin_count": sum(int(row["is_cts_inserted_cell"]) for row in pin_rows),
        "inserted_buffer_pin_count": sum(
            int(
                (row["is_pre_cts_inserted_cell"] or row["is_cts_inserted_cell"])
                and (row["is_buffer_cell"] or row["is_clock_buffer_cell"] or row["is_inverter_cell"])
            )
            for row in pin_rows
        ),
        "lib_pin_match_count": sum(int(row["lib_pin_valid"]) for row in pin_rows),
        "pin_position_valid_count": sum(int(row["pin_position_valid"]) for row in pin_rows),
        "port_position_valid_count": sum(int(row["pin_position_valid"]) for row in port_rows),
        "r2g_pin_mapping_count": sum(int(row["r2g_mapping_valid"]) for row in pin_rows),
        "r2g_port_mapping_count": sum(int(row["r2g_mapping_valid"]) for row in port_rows),
        "physical_net_count": len(endpoints),
        "clock_domain_net_count": len(domain_by_net),
    }
    return pin_rows, port_rows, stats


def align_rows_to_route_nodes(
    graph: Any,
    node_type: str,
    cts_rows: list[dict[str, Any]],
    columns: list[str],
) -> tuple[list[dict[str, Any]], int]:
    """按Route STA节点顺序对齐CTS特征；Route-only节点只保留存在性标志。"""

    lookup = {str(row["name"]): row for row in cts_rows}
    store = graph[node_type]
    names = [str(name) for name in store.name]
    if len(names) != len(set(names)):
        raise ValueError(f"{node_type}: Route STA节点名不唯一")
    net_names = list(getattr(store, "net_name", [""] * len(names)))
    r2g_indices = store.r2g_node_index.tolist()
    aligned: list[dict[str, Any]] = []
    route_only = 0
    for index, name in enumerate(names):
        source = lookup.get(name)
        if source is not None:
            row = dict(source)
            available = int(bool(source.get("cts_feature_available", 1)))
            row["exists_at_cts"] = int(source.get("exists_at_cts", available))
            row["cts_feature_available"] = available
            route_only += int(not available)
        else:
            route_only += 1
            row = {
                "graph_id": "",
                "name": name,
                "net_name": net_names[index] if index < len(net_names) else "",
                "source_stage": "route_only_not_present_at_cts",
                "r2g_node_index": int(r2g_indices[index]),
                "r2g_mapping_valid": int(r2g_indices[index] >= 0),
                "exists_at_cts": 0,
                "cts_feature_available": 0,
            }
            if node_type == "sta_pin":
                instance, pin = name.rsplit("/", 1)
                row.update(
                    {
                        "instance_name": instance,
                        "pin_name": pin,
                        "master": "",
                    }
                )
            else:
                row.update(
                    {
                        "port_name": name,
                        "direction": "",
                        "layer": "",
                    }
                )
            for column in columns:
                row.setdefault(column, float("nan"))
            row["exists_at_cts"] = 0
        aligned.append(row)
    # CTS DEF可能包含随后被route优化移除的buffer，或未出现在最终SDF/OpenSTA
    # 时序子图中的物理单元。这些CTS-only节点没有Route监督目标，不应导致整图
    # 失败；正式图仍以Route STA节点集合为准，并在摘要中记录省略数量。
    return aligned, route_only


def attach_features(
    graph: Any,
    pin_rows: list[dict[str, Any]],
    port_rows: list[dict[str, Any]],
    cts_def: Path,
    feature_dir: Path,
) -> tuple[Any, dict[str, int]]:
    if getattr(graph, "timing_v6_schema", "") != "r2g2_sta_timing_graph_v1":
        raise ValueError("Route图尚未经过06_add_sta_timing_graph.py")
    alignment: dict[str, int] = {}
    for node_type, rows, columns in (
        ("sta_pin", pin_rows, PIN_FEATURES),
        ("sta_port", port_rows, PORT_FEATURES),
    ):
        aligned_rows, route_only = align_rows_to_route_nodes(
            graph, node_type, rows, columns
        )
        alignment[f"{node_type}_route_count"] = len(aligned_rows)
        alignment[f"{node_type}_cts_matched_count"] = len(aligned_rows) - route_only
        alignment[f"{node_type}_route_only_count"] = route_only
        x, valid = rows_to_tensors(aligned_rows, columns)
        store = graph[node_type]
        store.x = x
        store.x_valid_mask = valid
        store.x_schema = list(columns)
        store.x_unit = [
            "fF" if column.endswith("_fF") else
            "ns" if column.endswith("_ns") else
            "um" if column.endswith("_um") else
            "unitless"
            for column in columns
        ]
        store.x_missing_value_policy = "non_finite CSV values imputed to 0 in x; inspect x_valid_mask"
        store.cts_feature_available = torch.tensor(
            [bool(row["cts_feature_available"]) for row in aligned_rows],
            dtype=torch.bool,
        )
        # 把用于对齐和审计的非数值字段也写回正式节点。06最初建立STA节点时
        # 只有稳定名称及R2G索引，CTS解析后才能可靠补齐所属Net、Master等信息。
        store.net_name = [str(row.get("net_name", "")) for row in aligned_rows]
        store.r2g_node_index = torch.tensor(
            [int(row.get("r2g_node_index", -1)) for row in aligned_rows],
            dtype=torch.long,
        )
        store.r2g_mapping_valid = torch.tensor(
            [bool(row.get("r2g_mapping_valid", 0)) for row in aligned_rows],
            dtype=torch.bool,
        )
        store.source_stage = [
            str(row.get("source_stage", "cts")) for row in aligned_rows
        ]
        if node_type == "sta_pin":
            store.instance_name = [
                str(row.get("instance_name", "")) for row in aligned_rows
            ]
            store.pin_name = [
                str(row.get("pin_name", "")) for row in aligned_rows
            ]
            store.master = [str(row.get("master", "")) for row in aligned_rows]
        else:
            store.port_name = [
                str(row.get("port_name", "")) for row in aligned_rows
            ]
            store.direction = [
                str(row.get("direction", "")) for row in aligned_rows
            ]
            store.layer = [str(row.get("layer", "")) for row in aligned_rows]
        store.feature_source_stage = "cts"
        store.supervision_attached = True

    graph.cts_sta_schema = "r2g2_route_graph_with_cts_sta_features_v1"
    graph.cts_sta_input_stage = "cts"
    graph.cts_sta_target_stage = "route"
    graph.cts_sta_cts_def = str(cts_def)
    graph.cts_sta_feature_dir = str(feature_dir)
    graph.cts_sta_route_labels_attached = True
    graph.cts_sta_timing_arcs_attached = True
    graph.cts_sta_route_only_nodes_masked = True
    graph.cts_sta_contract = (
        "one Route heterograph only: sta x comes from CTS DEF/Liberty/LEF/SDC; "
        "Route SDF/OpenSTA values remain only in y/edge_y; Route-only nodes have "
        "exists_at_cts=0 and all unavailable CTS inputs masked"
    )
    return graph, alignment


def add_cts_features_to_route_graph(
    graph: Any,
    config_path: Path,
    cfg: dict[str, Any],
    destination: Path,
    source_graph: Path | None = None,
) -> tuple[Any, dict[str, Any]]:
    """在内存中的正式Route图上加入CTS特征，供步骤06直接调用。"""

    cts_def = resolve(config_path, str(cfg.get("cts_def", "")), True)
    place_def = resolve(config_path, str(cfg.get("place_def", "")), True)
    sdc_path = resolve(config_path, str(cfg.get("feature_sdc") or cfg.get("sdc", "")), False)
    if cfg.get('feature_sdc') and (sdc_path is None or not sdc_path.is_file()):
        raise FileNotFoundError('Missing source-only resolved SDC')
    assert cts_def is not None and place_def is not None
    lib_paths = resolve_many(config_path, cfg.get("lib", []))
    lef_paths = resolve_many(config_path, cfg.get("lef", []))
    snapshot = F.parse_def(cts_def)
    pre_cts = F.parse_def(place_def)
    lib_paths, lef_paths = extend_cts_static_paths(snapshot, lib_paths, lef_paths, config_path, cfg)
    lib = F.parse_liberty(lib_paths)
    lef = F.parse_lef_geometry(lef_paths)
    sdc = F.parse_sdc(sdc_path)
    _, maps = F.load_encode_maps(config_path, cfg)
    design = str(cfg.get("design_name", config_path.stem))
    pin_rows, port_rows, stats = build_rows(
        graph, snapshot, pre_cts, lib, lef, sdc, maps, design
    )
    pin_cts_source_count = len(pin_rows)
    port_cts_source_count = len(port_rows)
    pin_rows, pin_route_only = align_rows_to_route_nodes(
        graph, "sta_pin", pin_rows, PIN_FEATURES
    )
    port_rows, port_route_only = align_rows_to_route_nodes(
        graph, "sta_port", port_rows, PORT_FEATURES
    )
    feature_dir = destination.parent / "cts_features"
    pin_fields = [
        "graph_id", "name", "instance_name", "pin_name", "master", "net_name",
        "source_stage", "r2g_node_index", "r2g_mapping_valid",
        "cts_feature_available", *PIN_FEATURES,
    ]
    port_fields = [
        "graph_id", "name", "port_name", "net_name", "direction", "layer",
        "source_stage", "r2g_node_index", "r2g_mapping_valid",
        "cts_feature_available", *PORT_FEATURES,
    ]
    write_csv(feature_dir / "nodes_sta_pin.csv", pin_rows, pin_fields)
    write_csv(feature_dir / "nodes_sta_port.csv", port_rows, port_fields)
    graph, alignment = attach_features(
        graph, pin_rows, port_rows, cts_def, feature_dir
    )
    arc_stats = A.attach_arc_features(graph, pin_rows, port_rows, tuple(str(p) for p in lib_paths))
    slew_guard = SQ.enforce_graph_slew(graph)
    if pin_route_only != alignment["sta_pin_route_only_count"]:
        raise ValueError("sta_pin二次对齐统计不一致")
    if port_route_only != alignment["sta_port_route_only_count"]:
        raise ValueError("sta_port二次对齐统计不一致")
    pin_cts_only_omitted = max(
        0,
        pin_cts_source_count
        - int(alignment["sta_pin_cts_matched_count"]),
    )
    port_cts_only_omitted = max(
        0,
        port_cts_source_count
        - int(alignment["sta_port_cts_matched_count"]),
    )
    graph.cts_sta_cts_only_nodes_omitted = {
        "sta_pin": pin_cts_only_omitted,
        "sta_port": port_cts_only_omitted,
    }
    payload = {
        "schema": "r2g2_route_graph_cts_sta_features_summary_v1",
        "graph_id": design,
        "status": "PASS",
        "input_stage": "cts",
        "target_stage": "route",
        "base_graph": str(source_graph or destination),
        "output_graph": str(destination),
        "cts_def": str(cts_def),
        "route_values_used_in_x": False,
        "route_supervision_retained": True,
        "duplicate_cts_to_route_pt_created": False,
        "sta_pin_feature_count": len(PIN_FEATURES),
        "sta_port_feature_count": len(PORT_FEATURES),
        "sta_arc_feature_schema": A.VERSION,
        "arc_features": arc_stats,
        "arc_static_libraries": [str(p) for p in lib_paths],
        "slew_guard": slew_guard,
        "sta_pin_cts_only_not_in_route_count": pin_cts_only_omitted,
        "sta_port_cts_only_not_in_route_count": port_cts_only_omitted,
        "cts_only_node_policy": "omit_without_route_supervision_target",
        **alignment,
        **stats,
    }
    summary_path = destination.parent / "cts_sta_features.summary.json"
    summary_path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        f"[cts-sta-nodes] attached to in-memory Route graph: "
        f"route_sta_pin={alignment['sta_pin_route_count']}, "
        f"cts_matched={alignment['sta_pin_cts_matched_count']}, "
        f"route_only_masked={alignment['sta_pin_route_only_count']}, "
        f"cts_only_omitted={pin_cts_only_omitted}"
    )
    return graph, payload


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True)
    parser.add_argument("--base-graph", default="", help="默认读取stages/route/heterograph.pt")
    parser.add_argument("--out", default="", help="默认原子覆盖正式stages/route/heterograph.pt")
    args = parser.parse_args()

    config_path = Path(args.config).resolve()
    cfg = json.loads(config_path.read_text(encoding="utf-8"))
    if not bool(cfg.get("cts_sta_nodes_enabled", True)):
        print("[cts-sta-nodes] disabled by config; skipped")
        return
    root = output_root(config_path, cfg)
    base_graph = (
        Path(args.base_graph).resolve()
        if args.base_graph
        else root / "stages" / "route" / "heterograph.pt"
    )
    destination = Path(args.out).resolve() if args.out else base_graph
    if not base_graph.is_file():
        raise FileNotFoundError(base_graph)
    graph = torch.load(base_graph, map_location="cpu", weights_only=False)
    graph, _ = add_cts_features_to_route_graph(
        graph, config_path, cfg, destination, base_graph
    )
    atomic_torch_save(graph, destination)


if __name__ == "__main__":
    main()
