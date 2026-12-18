import json, math, subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
VORTEX = Path("/Users/ajeet/Projects/aerodynamics/AK-Vortex/target/release/vortex")
CASES = ROOT / "analysis/cfd/cases"; RUNS = ROOT / "analysis/cfd/runs"
POST = ROOT / "analysis/scripts/postprocess_cfd.py"; GEN = ROOT / "analysis/scripts/gen_cfd_cases.py"
U={'baffled_baseline':0.01707,'unbaffled_baseline':0.01637,'baffled_thick_plate':0.01985,'unbaffled_thick_plate':0.01904}
def run_one(v,t,u):
    cid=f"prod_{v}_128_dp{t}"; rd=RUNS/cid
    if (rd/'meta.json').exists():
        md=json.loads((rd/'meta.json').read_text())
        if not md.get('diverged',False):
            if not (rd/'summary.json').exists():
                subprocess.run(['python3',str(POST),'--run-dir',str(rd),'--variant',v,'--out',str(rd/'summary.json')],check=True)
            return
    subprocess.run(['python3',str(GEN),'--variant',v,'--level','128','--u-lat',f'{u:.6f}','--case-id',cid,'--out-dir',str(CASES)],check=True,stdout=subprocess.DEVNULL)
    cp=CASES/f"{cid}.json"; case=json.loads(cp.read_text()); case['omega_max']=1.90; cp.write_text(json.dumps(case,indent=2)+'\n')
    rd.mkdir(parents=True,exist_ok=True)
    print('[run ]',cid,u,flush=True)
    with open(rd/'run.log','w') as lf:
        subprocess.run([str(VORTEX),'run',str(cp),'--steps','10000','--gpu','--out',str(rd)],cwd=str(ROOT),stdout=lf,stderr=subprocess.STDOUT,check=True)
    subprocess.run(['python3',str(POST),'--run-dir',str(rd),'--variant',v,'--out',str(rd/'summary.json')],check=True)
    print('[done]',cid,flush=True)
def main():
    jobs=[]
    for v,u in U.items():
        dp=json.loads((RUNS/f"prod_{v}_128_dp1000"/'summary.json').read_text())['dp_total_mpa']
        corr=math.sqrt(1/dp)
        for t in [500,1500]:
            jobs.append((v,t,u*corr*math.sqrt(t/1000)))
    with ThreadPoolExecutor(max_workers=8) as ex:
        list(ex.map(lambda a: run_one(*a), jobs))
    print('REST_DONE',flush=True)
if __name__=='__main__': main()
