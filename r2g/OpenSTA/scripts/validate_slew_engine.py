#!/usr/bin/env python3
"""Require all 64 shared-net loads to apply exactly one threshold conversion."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from sta_slew_quality import file_sha256


def validate_engine(binary: Path, technology: Path, output: Path) -> dict:
    output.mkdir(parents=True, exist_ok=True)
    fixture = ROOT / "OpenSTA/diagnostics/slew_minimal_bp_multi_top_v03/minimal_net.v"
    std = technology / "lib/NangateOpenCellLibrary_typical.lib"
    ram = technology / "lib/fakeram45_512x64.lib"
    env = os.environ.copy()
    env.update(R2G_TEST_STD_LIB=str(std), R2G_TEST_RAM_LIB=str(ram), R2G_TEST_VERILOG=str(fixture))
    command = [str(binary.resolve()), "-no_init", "-no_splash", "-exit", str(Path(__file__).with_name("check_fixed_slew.tcl"))]
    run = subprocess.run(command, env=env, capture_output=True, text=True, timeout=120)
    (output / "engine_regression.stdout.log").write_text(run.stdout)
    (output / "engine_regression.stderr.log").write_text(run.stderr)
    number = r"[-+0-9.eE]+"
    pattern = re.compile(rf"\^\s+({number}):({number})\s+v\s+({number}):({number})")
    driver, sinks = None, []
    for line in run.stdout.splitlines():
        match = pattern.search(line)
        if match:
            values = list(map(float, match.groups()))
            if line.startswith("driver/Z "):
                driver = values
            elif line.startswith("mem/w_mask_in["):
                sinks.append(values)
    ratios = [[v / d if d > 0 else float("inf") for v, d in zip(row, driver)]
              for row in sinks] if driver else []
    passed = (run.returncode == 0 and "@@REGRESSION_COMPLETE" in run.stdout
              and len(sinks) == 64 and all(abs(v - 1.5) < 1e-4 for row in ratios for v in row))
    result = dict(status="PASS" if passed else "FAIL", engine=str(binary.resolve()),
                  engine_sha256=file_sha256(binary), driver_slew=driver,
                  receiver_count=len(sinks), max_ratio_error=max((abs(v - 1.5) for row in ratios for v in row), default=None),
                  std_lib_sha256=file_sha256(std), ram_lib_sha256=file_sha256(ram),
                  fixture_sha256=file_sha256(fixture))
    (output / "engine_regression.json").write_text(json.dumps(result, indent=2) + "\n")
    if not passed:
        raise RuntimeError(f"Slew engine regression FAILED: {output / 'engine_regression.json'}")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sta-bin", required=True, type=Path)
    parser.add_argument("--technology-root", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    print(json.dumps(validate_engine(args.sta_bin, args.technology_root, args.output), indent=2))
