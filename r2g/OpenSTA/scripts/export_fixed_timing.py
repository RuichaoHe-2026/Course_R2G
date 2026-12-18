#!/usr/bin/env python3
"""Re-export all timing supervision with an isolated, regression-tested engine.

Original reports, input configs and PTs are never overwritten. Outputs default
to OpenSTA/output_fixed/<family>_<version>, automatically preferred by step 06.
"""
import argparse
import json
import os
import re
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import cts_sta_feature_helpers as H
from sta_slew_quality import SCHEMA, file_sha256
from validate_slew_engine import validate_engine


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--report-dir", type=Path)
    parser.add_argument("--sta-bin", type=Path, default=ROOT / "OpenSTA/tools/OpenSTA-73a798ece0e97f6336008c6a49f7296615219214/app/sta")
    parser.add_argument("--probe-only", action="store_true", help="Only selected Slew pins, no full reports; requires --pin")
    parser.add_argument("--pin", action="append", default=[])
    args = parser.parse_args()
    cfg_path = args.config.resolve()
    cfg = json.loads(cfg_path.read_text())
    out = args.report_dir or (ROOT / "OpenSTA/output_fixed" / f"{cfg['design_family']}_{cfg['version']}")
    out = out.resolve()
    if out == H.resolve(cfg_path, cfg["timing_v6_report_dir"], False):
        raise ValueError("Refusing to overwrite original reports")
    out.mkdir(parents=True, exist_ok=True)
    regression = validate_engine(args.sta_bin, H.resolve(cfg_path, cfg["technology_root"], False), out)
    route_def = H.resolve(cfg_path, cfg["route_def"])
    snapshot = H.F.parse_def(route_def)
    libs, lefs = H.extend_cts_static_paths(snapshot, H.resolve_many(cfg_path, cfg['lib']),
                                          H.resolve_many(cfg_path, cfg['lef']), cfg_path, cfg)
    del snapshot
    env = os.environ.copy()
    env.update(R2G_TECH_LEF=str(lefs[0]), R2G_CELL_LEF=str(lefs[1]),
               R2G_ALL_LEFS="|".join(map(str, lefs)), R2G_EXTRA_LEFS="|".join(map(str, lefs[2:])),
               R2G_LIBERTY=str(libs[0]), R2G_EXTRA_LIBERTIES="|".join(map(str, libs[1:])),
               R2G_ROUTE_DEF=str(route_def), R2G_SDC=str(H.resolve(cfg_path, cfg['sdc'])),
               R2G_SPEF=str(H.resolve(cfg_path, cfg['spef'])), R2G_TOP_MODULE=cfg['top_module'],
               R2G_ROUTE_VERILOG=str(out / "route_netlist.v"), R2G_REPORT_DIR=str(out))
    manifest = dict(schema=SCHEMA, complete=False, engine_regression=regression,
                    config=str(cfg_path), started_unix=time.time(), original_reports_modified=False)
    manifest_path = out / "timing_source_manifest.json"
    if not args.probe_only:
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")
    scripts = Path(__file__).parent
    # All logs/output are local to this isolated export directory.
    if cfg.get('timing_v6_route_netlist_export') == 'python_def':
        from route_def_verilog import export_route_verilog
        manifest['netlist_export_preprocessing'] = export_route_verilog(
            route_def, out / 'route_netlist.v', libs, cfg['top_module'])
        (out / 'netlist_export.log').write_text(json.dumps(manifest['netlist_export_preprocessing'], indent=2)
                                                + '\n@@R2G_ROUTE_NETLIST_COMPLETE\n')
    else:
        with (out / "netlist_export.log").open("w") as stream:
            subprocess.run(["/usr/bin/openroad", "-no_init", "-no_splash", "-exit", str(scripts / "export_route_netlist.tcl")],
                           env=env, stdout=stream, stderr=subprocess.STDOUT, check=True, timeout=1200)
    if "@@R2G_ROUTE_NETLIST_COMPLETE" not in (out / "netlist_export.log").read_text():
        raise RuntimeError("Route netlist export incomplete")
    env["R2G_PROBE_PINS"] = "|".join(args.pin)
    script = "probe_fixed_design.tcl" if args.probe_only else "export_v01_from_env.tcl"
    stdout = out / ("fixed_probe.rpt" if args.probe_only else "pin_timing.rpt")
    print(f"[fixed-timing] engine regression PASS; exporting to {out}", flush=True)
    with stdout.open("w") as stream, (out / "fixed_sta.stderr.log").open("w") as err:
        subprocess.run([str(args.sta_bin.resolve()), "-no_init", "-no_splash", "-exit", str(scripts / script)],
                       env=env, stdout=stream, stderr=err, check=True, timeout=3600)
    if args.probe_only:
        if not args.pin or "@@FIXED_PROBE_COMPLETE" not in stdout.read_text():
            raise RuntimeError("Probe incomplete or --pin not supplied")
        print(f"[fixed-timing] probe completed: {stdout}")
        return
    with stdout.open("rb") as stream:
        stream.seek(max(0, stdout.stat().st_size - 4096))
        if b"@@R2G_PIN_EXPORT_COMPLETE" not in stream.read():
            raise RuntimeError("Pin timing export incomplete")
    if cfg.get('timing_v6_route_netlist_export') == 'python_def':
        mismatches = [line for line in stdout.read_text(errors='replace').splitlines()
                      if re.search(r'^Warning: .*\.spef(?:\.gz)? line .*\b(?:net|pin) .*not found\.', line)]
        manifest['netlist_export_preprocessing']['spef_annotation_mismatch_count'] = len(mismatches)
        if mismatches:
            (out / 'spef_annotation_mismatches.log').write_text('\n'.join(mismatches) + '\n')
            raise RuntimeError(f'SPEF annotation has {len(mismatches)} unmatched nets/pins; refusing partial RC timing labels')
    required = ["pin_timing.rpt", "timing.sdf", "paths_max.rpt", "paths_min.rpt",
                "paths_early_rise.rpt", "paths_early_fall.rpt", "paths_late_rise.rpt", "paths_late_fall.rpt"]
    manifest.update(complete=True, completed_unix=time.time(),
                    input_sha256={str(p): file_sha256(p) for p in [route_def, H.resolve(cfg_path, cfg['sdc']), H.resolve(cfg_path, cfg['spef']), *libs, *lefs]},
                    output_sha256={name: file_sha256(out / name) for name in required},
                    route_verilog_sha256=file_sha256(out / "route_netlist.v"))
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"[fixed-timing] COMPLETE: {manifest_path}")


if __name__ == "__main__":
    main()
