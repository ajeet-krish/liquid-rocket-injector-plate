#!/usr/bin/env python3
import json, math
from pathlib import Path
ROOT = Path("/Users/ajeet/Projects/aerodynamics/AK-Vortex")
GEOMS = {
 "ld5p0": {"name":"single_orifice_ld5p0","D_mm":2.8,"ld":5.0,"W_mm":7.0,"total_mm":42.0,"nx":300},
 "ld5p625": {"name":"single_orifice_ld5p625","D_mm":3.2,"ld":5.625,"W_mm":8.0,"total_mm":50.0,"nx":312},
}
for tag,g in GEOMS.items():
    D=g["D_mm"]; W=g["W_mm"]
    for u_orif in [0.06,0.07,0.08]:
        u_in = u_orif * (math.pi*D*D/4.0) / (W*W)
        cid=f"single_orifice_{tag}_u{int(round(u_orif*1000)):03d}"
        case={
          "id": cid,
          "name": f"Single sharp-edged orifice L/D={g['ld']} D={D} mm, u_orif={u_orif}",
          "dimension":"D3","backend":"GpuLbm",
          "grid":{"nx":g["nx"],"ny":50,"nz":50,
                  "lx":g["total_mm"]*0.001,"ly":W*0.001,"lz":W*0.001},
          "fluid":{"reynolds":60000.0,"mach":0.03,"gamma":1.4,"t_ref":293.15,
                   "u_inflow":round(u_in,8)},
          "geometry":[{"id":f"geo-{cid}","name":"Single Orifice Fluid Domain","visible":True,
            "kind":{"MeshFile":{"path":f"cad/{g['name']}.stl","format":"Stl","invert_mask":True,
                     "scale":0.001,"rotate_z_to_x":False,
                     "offset":[0.0,0.5*W*0.001,0.5*W*0.001]}}}],
          "boundaries":[
            {"id":"bc-inlet","name":"Inlet","target_patch":"west","kind":{"VelocityInlet":{"velocity":[round(u_in,8),0.0,0.0]}}},
            {"id":"bc-outlet","name":"Outlet","target_patch":"east","kind":{"PressureOutlet":{"p_gauge":0.0}}}
          ],
          "wall_treatment":"NoSlip","inlet_profile":"Uniform",
          "ref_length":D*0.001,
          "internal_flow":True,"initial_rest":True,
          "min_tau":0.503,"omega_max":1.995,"trt":True,"disable_les":True
        }
        p=ROOT/"cases"/f"{cid}.json"; p.write_text(json.dumps(case,indent=2)+"\n")
        print(p)
