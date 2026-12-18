#!/usr/bin/env python3
import json, subprocess, sys
from pathlib import Path
ROOT=Path('/Users/ajeet/Projects/CAD/liquid-rocket-injector-plate')
sys.path.insert(0,str(ROOT/'analysis/fea'))
sys.path.insert(0,'/opt/homebrew/lib')
import build_groove_submodel as bg
CASES={
 'coarse': dict(max_size=5.0, groove_size=1.5, fillet_size=0.30, fillet_dist=0.40),
 'medium': dict(max_size=4.0, groove_size=1.2, fillet_size=0.20, fillet_dist=0.30),
 'fine':   dict(max_size=3.0, groove_size=0.6, fillet_size=0.12, fillet_dist=0.22),
}
OUT=ROOT/'analysis/fea/convergence'; OUT.mkdir(parents=True,exist_ok=True)
results={}
for v in ['baseline','thick_plate']:
    results[v]={}
    for lvl,params in CASES.items():
        mdir=OUT/v/lvl/'mesh'; rdir=OUT/v/lvl/'run'
        mdir.mkdir(parents=True,exist_ok=True); rdir.mkdir(parents=True,exist_ok=True)
        bg.build(v,mdir,theta0_deg=7.5,theta1_deg=22.5,**params)
        with open(rdir/'run.log','w') as lf:
            subprocess.run([str(ROOT/'analysis/fea/local_fea'),str(mdir),str(ROOT/'analysis/fea/meshes'/v),str(ROOT/'analysis/fea/runs'/f'{v}_proof'),'proof',str(rdir)],check=True,stdout=lf,stderr=subprocess.STDOUT)
        meta=json.loads((mdir/'meta.json').read_text())
        results[v][lvl]={'tets':meta['tets'],'nodes':meta['nodes']}
        import numpy as np, math
        nodes=np.loadtxt(mdir/'nodes.txt')*1000; tets=np.loadtxt(mdir/'tets.txt',dtype=int)
        vm=np.fromfile(rdir/'stress.bin',dtype='<f8').reshape(-1,7)[:,0]
        cent=nodes[tets[:,:4]].mean(1); rr=np.hypot(cent[:,0],cent[:,1]); z=cent[:,2]; T=14.0 if v=='baseline' else 18.0
        ang=np.degrees(np.arctan2(cent[:,1],cent[:,0])); margin=(ang>9)&(ang<21)
        fr=((abs(rr-64.65)<0.55)|(abs(rr-67.35)<0.55))
        ua=fr&(abs(z-(T-1.8))<0.55)&margin; la=fr&(abs(z-1.8)<0.55)&margin
        results[v][lvl].update({'upper_fillet_mpa':float(vm[ua].max()/1e6),'lower_fillet_mpa':float(vm[la].max()/1e6),
                                'upper_sf':float(205.0/(vm[ua].max()/1e6))})
        print(v,lvl,results[v][lvl],flush=True)
(ROOT/'analysis/results/local_mesh_convergence.json').write_text(json.dumps(results,indent=2)+'\n')
print('CONVERGENCE_DONE')
