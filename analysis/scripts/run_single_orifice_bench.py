import json, subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT=Path('/Users/ajeet/Projects/CAD/liquid-rocket-injector-plate')
AK=Path('/Users/ajeet/Projects/aerodynamics/AK-Vortex')
V=AK/'target/release/vortex'
OUT=ROOT/'analysis/cfd/single_orifice'; OUT.mkdir(parents=True,exist_ok=True)
cases=[]
for tag,D,ld in [('ld5p0',2.8,5.0),('ld5p625',3.2,5.625)]:
    for u in [60,70,80]:
        cid=f'single_orifice_short_{tag}_u{u:03d}'
        cases.append((cid,AK/'cases'/f'{cid}.json'))
def run(item):
    cid,case=item; rd=OUT/f'bench_{cid}'
    if (rd/'meta.json').exists():
        md=json.loads((rd/'meta.json').read_text())
        if not md.get('diverged',False): return cid+' skip'
    rd.mkdir(parents=True,exist_ok=True)
    with open(rd/'run.log','w') as lf:
        subprocess.run([str(V),'run',str(case),'--steps','15000','--avg-from','10000','--gpu','--out',str(rd)],cwd=str(AK),stdout=lf,stderr=subprocess.STDOUT,check=True)
    return cid+' done'
with ThreadPoolExecutor(max_workers=6) as ex:
    for r in ex.map(run,cases): print(r,flush=True)
print('SINGLE_ORIFICE_DONE',flush=True)
