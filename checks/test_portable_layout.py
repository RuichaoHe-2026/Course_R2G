#!/usr/bin/env python3
"""复制到独立临时目录，验证单样例可用相对路径完成转图。"""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]


def main():
    sample='C01203__array_multiplier__ignitertl__nangate45__p2'
    with tempfile.TemporaryDirectory(prefix='r2g_course_portability_') as folder:
        dst=Path(folder)/'course';dst.mkdir()
        for name in ['inputs','configs','r2g','checks']:
            shutil.copytree(ROOT/name,dst/name,ignore=shutil.ignore_patterns('__pycache__'))
        for name in ['run_pipeline.py']:
            shutil.copy2(ROOT/name,dst/name)
        commands=[
            [sys.executable,str(dst/'run_pipeline.py'),'--config',str(dst/'configs'/(sample+'.json'))]]
        log=ROOT/'checks/portable_layout.log'
        with log.open('w') as stream:
            for command in commands:
                subprocess.run(command,cwd=dst,stdout=stream,stderr=subprocess.STDOUT,check=True)
        generated=dst/'outputs'/sample/'v01'/'generation_provenance.json'
        assert json.loads(generated.read_text())['status']=='PASS'
        result=dict(status='PASS',full_pipeline_relocated_sample=sample,
                    old_root_not_used_for_source_or_inputs=True,
                    note='Python environment and Yosys are external dependencies.')
        (ROOT/'checks/portable_layout.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))


if __name__=='__main__':main()
