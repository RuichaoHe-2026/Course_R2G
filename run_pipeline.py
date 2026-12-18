#!/usr/bin/env python3
"""课程入口：原始 OpenROAD/OpenSTA 文件 → R2G 四阶段图和 E 型 STA 子图。"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
from checks.entity_alignment import check_names

ROOT=Path(__file__).resolve().parent
STEPS=['01_build_base_graph.py','02_extract_features.py','03_extract_labels.py',
       '04_assemble_heterograph.py','05_build_stage_snapshots.py','06_add_sta_timing_graph.py']
PATH_KEYS=['yosys_v','floorplan_def','place_def','cts_def','route_def','label_def','spef','sdc',
           'feature_sdc','encode_map','config_mk','raw_sample_root','technology_root',
           'source_result_json','timing_v6_report_dir','timing_v6_fixed_report_dir',
           'timing_max_rpt','timing_min_rpt','output_dir']


def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()


def load_config(path):
    path=Path(path).resolve();cfg=json.loads(path.read_text())
    for key in PATH_KEYS:
        if cfg.get(key):cfg[key]=str((path.parent/cfg[key]).resolve())
    for key in ['lib','lef']:
        cfg[key]=[str((path.parent/p).resolve()) for p in cfg[key]]
    return cfg


def bind_reports(directory):
    """重新绑定副本路径，保留原来源证据；文件内容必须与原始 SHA256 一致。"""
    directory=Path(directory)
    relocation=directory/'relocation.json'
    if not relocation.exists():return
    mapping=json.loads(relocation.read_text())
    original=directory/'timing_source_manifest.original.json'
    if sha(original)!=mapping['original_manifest_sha256']:raise ValueError('Original provenance manifest changed')
    manifest=json.loads(original.read_text())
    new={}
    for old,expected in manifest['input_sha256'].items():
        local=(ROOT/mapping['old_to_local'][old]).resolve()
        if sha(local)!=expected:raise ValueError(f'Input content changed: {local}')
        new[str(local.relative_to(ROOT))]=expected
    for name,expected in manifest['output_sha256'].items():
        if sha(directory/name)!=expected:raise ValueError(f'Report content changed: {name}')
    manifest['input_sha256']=new
    manifest['course_relocation']=dict(original_manifest_sha256=sha(original),
        note='Only source paths rebound after exact content verification; engine regression was not rerun.')
    (directory/'timing_source_manifest.json').write_text(json.dumps(manifest,indent=2))


def execute(config,args):
    cfg=load_config(config)
    if args.output_root:
        cfg['output_dir']=str(Path(args.output_root).resolve()/cfg['design_name']/cfg.get('version','v01'))
    out=Path(cfg['output_dir']);out.mkdir(parents=True,exist_ok=True)
    shutil.copy2(cfg['feature_sdc'],out/'source_constraints.sdc')
    for name in ['source_constraints.manifest.json','source_constraints.export.log']:
        original=Path(cfg['feature_sdc']).parent/name
        if original.exists():shutil.copy2(original,out/name)
    required=['yosys_v','floorplan_def','place_def','cts_def','route_def','spef','sdc','feature_sdc','encode_map']
    for key in required:
        if not Path(cfg[key]).is_file():raise FileNotFoundError(f'{key}: {cfg[key]}')
    for path in cfg['lib']+cfg['lef']:
        if not Path(path).is_file():raise FileNotFoundError(path)
    name_audit={key:check_names(cfg[key]) for key in ['floorplan_def','place_def','cts_def','route_def']}
    (out/'name_normalization.audit.json').write_text(json.dumps(name_audit,indent=2))
    if not shutil.which('yosys'):raise RuntimeError('Yosys is required for mapped-Verilog parsing')
    bind_reports(cfg['timing_v6_report_dir'])
    effective=out/'fixed_timing.effective_config.json'
    if args.export_reports:
        cfg['timing_v6_fixed_report_dir']=str(out/'generated_opensta')
    portable=dict(cfg)
    for key in PATH_KEYS:
        if portable.get(key):portable[key]=os.path.relpath(portable[key],effective.parent)
    for key in ['lib','lef']:
        portable[key]=[os.path.relpath(path,effective.parent) for path in portable[key]]
    effective.write_text(json.dumps(portable,indent=2,ensure_ascii=False))
    env=dict(os.environ,OMP_NUM_THREADS='4',MKL_NUM_THREADS='4',OPENBLAS_NUM_THREADS='4',PYTHONUNBUFFERED='1')
    commands=[]
    if args.export_reports:
        commands.append([sys.executable,str(ROOT/'r2g/OpenSTA/scripts/export_fixed_timing.py'),
                         '--config',str(effective),'--report-dir',cfg['timing_v6_fixed_report_dir']])
    for i in args.steps:
        commands.append([sys.executable,str(ROOT/'r2g'/STEPS[i-1]),'--config',str(effective)])
    if not args.skip_checks and 6 in args.steps:
        for name in ['validate_four_stage.py','validate_timing_v6.py','validate_cts_sta_nodes.py']:
            commands.append([sys.executable,str(ROOT/'r2g/checks'/name),'--config',str(effective)])
        commands.append([sys.executable,str(ROOT/'checks/analyze_graph.py'),'--config',str(effective)])
    t=time.time()
    for command in commands:
        print('[course]',Path(command[1]).name,cfg['design_name'],flush=True)
        with (out/'pipeline.log').open('a') as log:
            log.write('\nCOMMAND '+json.dumps(command)+'\n');log.flush()
            result=subprocess.run(command,cwd=ROOT/'r2g',env=env,stdout=log,stderr=subprocess.STDOUT)
        if result.returncode:
            tail=(out/'pipeline.log').read_text(errors='replace').splitlines()[-18:]
            raise RuntimeError('\n'.join(tail))
    provenance=dict(config_sha256=sha(effective),elapsed_seconds=time.time()-t,
        code_sha256={str(p.relative_to(ROOT)):sha(p) for p in sorted((ROOT/'r2g').glob('*.py'))},
        input_sha256={p:sha(p) for p in [cfg[k] for k in required]+cfg['lib']+cfg['lef']},
        status='PASS',steps=args.steps,complete=(args.steps==list(range(1,7))))
    (out/'generation_provenance.json').write_text(json.dumps(provenance,indent=2))
    print('COMPLETED',out,flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--config',type=Path,default=ROOT/'configs/C01203__array_multiplier__ignitertl__nangate45__p2.json')
    p.add_argument('--all',action='store_true',help='依次生成包内全部课程样例')
    p.add_argument('--output-root',type=Path)
    p.add_argument('--steps',default='1,2,3,4,5,6',help='调试时可选，例如 6；依赖产物需已存在')
    p.add_argument('--skip-checks',action='store_true')
    p.add_argument('--export-reports',action='store_true',help='可选：从物理文件重新运行附带的已修复 OpenSTA')
    a=p.parse_args();a.steps=[int(x) for x in a.steps.split(',')]
    if not a.steps or any(i not in range(1,7) for i in a.steps):p.error('--steps must be 1..6')
    for cfg in sorted((ROOT/'configs').glob('*.json')) if a.all else [a.config]:execute(cfg,a)


if __name__=='__main__':main()
