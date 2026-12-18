#!/usr/bin/env python3
"""Run the fine quarter-sector matrix and dx=0.45 grid check (resumable)."""
import json, subprocess
from pathlib import Path
ROOT=Path('/Users/ajeet/Projects/CAD/liquid-rocket-injector-plate')
V='/Users/ajeet/Projects/aerodynamics/AK-Vortex/target/release/vortex'
CASES=['analysis/cfd/quarter_cases/'+p.name for p in (ROOT/'analysis/cfd/quarter_cases').glob('quarter_*_fine_dp*.json')]
CASES+=['analysis/cfd/quarter_cases/quarter_baffled_thick_plate_gridcheck_dp1000_u0.021000.json']
for c in CASES:
    rd=ROOT/'analysis/cfd/quarter_runs'/Path(c).stem
    if (rd/'meta.json').exists():
        md=json.loads((rd/'meta.json').read_text())
        if not md.get('diverged',False):
            print('skip',Path(c).stem,flush=True); continue
    rd.mkdir(parents=True,exist_ok=True)
    print('run',Path(c).stem,flush=True)
    with open(rd/'run.log','w') as lf:
        subprocess.run([V,'run',str(ROOT/c),'--steps','10000','--avg-from','7000','--gpu','--out',str(rd)],cwd=str(ROOT),stdout=lf,stderr=subprocess.STDOUT,check=True)
print('QUARTER_FINE_DONE')
