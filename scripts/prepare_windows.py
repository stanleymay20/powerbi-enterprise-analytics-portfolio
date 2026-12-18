"""Create local, machine-configured copies of the editable report projects.
Tracks no machine path and does not modify the source PBIP projects.
"""
from pathlib import Path
import argparse,json,shutil
from build_reports import CONFIG
ROOT=Path(__file__).resolve().parents[1]
ap=argparse.ArgumentParser();ap.add_argument("--project",choices=["all",*CONFIG],default="all");args=ap.parse_args()
for p in CONFIG:
    if args.project not in ("all",p):continue
    src=ROOT/p/'report'; data=ROOT/p/'data'; out=ROOT/'.local-reports'/p
    if not data.exists(): raise SystemExit(f'Missing {data}. Run python scripts/refresh.py first.')
    if out.exists(): raise SystemExit(f'{out} already exists. Move it aside before recreating; preserving your Desktop edits.')
    shutil.copytree(src,out)
    f=out/'Enterprise.SemanticModel'/'model.bim'
    obj=json.loads(f.read_text())
    path=data.resolve().as_posix().replace('"','""')
    next(x for x in obj['model']['expressions'] if x['name']=='DataRoot')['expression']=['"'+path+'" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]']
    f.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')
    print(out/'Enterprise.pbip')
