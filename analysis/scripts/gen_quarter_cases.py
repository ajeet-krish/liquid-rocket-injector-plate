#!/usr/bin/env python3
import argparse, json, math
from pathlib import Path
ROOT=Path('/Users/ajeet/Projects/CAD/liquid-rocket-injector-plate')
OUT=ROOT/'analysis/cfd/quarter_cases'; OUT.mkdir(parents=True,exist_ok=True)
VARS=['unbaffled_baseline','baffled_baseline','unbaffled_thick_plate','baffled_thick_plate']
def make(variant,u_in,dx_mm,tag):
    top=0.102 if 'baseline' in variant else 0.106
    lx=top+0.025
    dy=dz=dx_mm*0.001
    ny=round(0.060/dy); nz=ny
    dx=0.060/ny; nx=round(lx/dx)
    cid=f"quarter_{variant}_{tag}_u{u_in:.6f}"
    c={"id":cid,"name":f"Quarter-sector manifold {variant} {tag}","dimension":"D3","backend":"GpuLbm",
       "grid":{"nx":nx,"ny":ny,"nz":nz,"lx":lx,"ly":0.060,"lz":0.060},
       "fluid":{"reynolds":60000.0,"mach":0.03,"gamma":1.4,"t_ref":293.15,"u_inflow":u_in},
       "geometry":[{"id":f"geo-{cid}","name":"Quarter fluid domain","visible":True,
         "kind":{"MeshFile":{"path":f"analysis/cfd/quarter_stl/quarter_{variant}_fluid.stl","format":"Stl","invert_mask":True,
                 "scale":0.001,"rotate_z_to_x":True,"offset":[top,0.0,0.0]}}}],
       "boundaries":[
         {"id":"bc-inlet","name":"Inlet","target_patch":"west","kind":{"VelocityInlet":{"velocity":[u_in,0.0,0.0]}}},
         {"id":"bc-outlet","name":"Outlet","target_patch":"east","kind":{"PressureOutlet":{"p_gauge":0.0}}}],
       "wall_treatment":"NoSlip","inlet_profile":"Uniform","internal_flow":True,"initial_rest":True,
       "quarter_symmetry":True,"min_tau":0.505,"omega_max":1.995,"trt":True,"disable_les":False}
    p=OUT/f"{cid}.json"; p.write_text(json.dumps(c,indent=2)+"\n"); return p,c
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--all-fine',action='store_true'); ap.add_argument('--grid-check',action='store_true'); args=ap.parse_args()
    if args.all_fine:
        u1000={'unbaffled_baseline':0.0175,'baffled_baseline':0.0180,'unbaffled_thick_plate':0.0205,'baffled_thick_plate':0.0210}
        for v,u in u1000.items():
            for dp in [200,500,1000,1500]:
                p,c=make(v,u*math.sqrt(dp/1000.0),0.33,f"fine_dp{dp}")
                print(p,c['grid'])
    elif args.grid_check:
        p,c=make('baffled_thick_plate',0.0210,0.45,'gridcheck_dp1000')
        print(p,c['grid'])
    else:
        for v in VARS:
            p,c=make(v,0.02,0.66,'coarse'); print(p,c['grid'])
