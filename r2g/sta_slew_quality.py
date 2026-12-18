"""Slew source provenance and fail-closed supervision checks.

Legacy finite values are not evidence of trustworthy Slew. Re-export using the
regression-tested fixed engine; never numerically undo cumulative factors.
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
import torch

SCHEMA = "verified_slew_engine_v1"
PROJECT_ROOT = Path(__file__).resolve().parents[1]


def resolve_manifest_source(name: str) -> Path:
    marker = "${COURSE_ROOT}"
    if name == marker:
        return PROJECT_ROOT
    if name.startswith(marker + "/"):
        return PROJECT_ROOT / name[len(marker) + 1:]
    path = Path(name)
    return path if path.is_absolute() else PROJECT_ROOT / path


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1048576), b""):
            digest.update(block)
    return digest.hexdigest()


def verify_report_source(report_dir: Path, required: list[Path], expected_inputs: list[Path] | None = None) -> dict:
    path = report_dir / "timing_source_manifest.json"
    if not path.is_file():
        return {"verified": False, "reason": "missing_fixed_engine_manifest"}
    payload = json.loads(path.read_text())
    if payload.get("schema") != SCHEMA or payload.get("engine_regression", {}).get("status") != "PASS":
        raise ValueError(f"Unverified Slew engine manifest: {path}")
    if payload.get("complete") is not True:
        raise ValueError(f"Incomplete fixed timing export: {path}")
    for report in required:
        expected = payload.get("output_sha256", {}).get(report.name)
        if expected is None or file_sha256(report) != expected:
            raise ValueError(f"Timing export hash mismatch: {report}")
    source_hashes = payload.get("input_sha256", {})
    for name, expected in source_hashes.items():
        source = resolve_manifest_source(name)
        if not source.is_file() or file_sha256(source) != expected:
            raise ValueError(f"Fixed timing source file has changed: {source}")
    resolved_sources = {resolve_manifest_source(name).resolve() for name in source_hashes}
    for source in expected_inputs or []:
        if source.resolve() not in resolved_sources:
            raise ValueError(f"Fixed timing reports do not match this config/input: {source}")
    return {"verified": True, "manifest": str(path),
            "engine_sha256": payload["engine_regression"]["engine_sha256"],
            "schema": SCHEMA}


def filter_records(timing: dict, verified: bool) -> dict:
    stats = {"verified_source": verified, "raw_finite_channels": 0,
             "masked_unverified_channels": 0, "masked_invalid_channels": 0}
    limit = torch.finfo(torch.float32).max
    for record in timing.values():
        values = record.get("slew", [math.nan] * 4)
        clean = []
        for value in values:
            valid = math.isfinite(value)
            stats["raw_finite_channels"] += int(valid)
            if not verified:
                stats["masked_unverified_channels"] += int(valid)
                clean.append(math.nan)
            elif not valid or value < 0 or value > limit:
                stats["masked_invalid_channels"] += int(valid)
                clean.append(math.nan)
            else:
                clean.append(value)
        record["slew"] = clean
    return stats


def enforce_graph_slew(graph) -> dict:
    """Training guard also protects direct use of old PTs; modifies only a view."""
    verified = getattr(graph, "timing_slew_quality_schema", "") == SCHEMA
    removed = 0
    for typ in ("sta_pin", "sta_port"):
        store = graph[typ]
        values = store.y[:, 12:16]
        old = store.y_valid_mask[:, 12:16]
        valid = old & torch.isfinite(values) & (values >= 0)
        if not verified:
            valid = torch.zeros_like(valid)
        removed += int((old & ~valid).sum())
        store.y_valid_mask[:, 12:16] = valid
        store.y[:, 12:16] = torch.where(valid, values, torch.full_like(values, torch.nan))
    return {"verified_source": verified, "slew_channels_removed": removed}
