#!/usr/bin/env python3
import sys, json
from pathlib import Path
sys.path.insert(0, "/opt/homebrew/lib")
import gmsh
ROOT = Path("/Users/ajeet/Projects/CAD/liquid-rocket-injector-plate")
OUT = ROOT / "analysis/cfd/quarter_stl"
OUT.mkdir(parents=True, exist_ok=True)
VARIANTS = {
 "unbaffled_baseline": "exports/injector_unbaffled_fluid.step",
 "baffled_baseline": "exports/injector_baffled_baseline_fluid.step",
 "unbaffled_thick_plate": "exports/injector_unbaffled_thick_plate_fluid.step",
 "baffled_thick_plate": "exports/injector_baffled_thick_plate_fluid.step",
}
for name, rel in VARIANTS.items():
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0); gmsh.model.add(name)
    gmsh.model.occ.importShapes(str(ROOT / rel)); gmsh.model.occ.synchronize()
    vols = [t for d, t in gmsh.model.getEntities(3)]
    # cut with box x>=0, y>=0 over full z range
    box = gmsh.model.occ.addBox(0.0, 0.0, -30.0, 80.0, 80.0, 145.0)
    res, _ = gmsh.model.occ.intersect([(3, vols[0])], [(3, box)], removeObject=True, removeTool=True)
    gmsh.model.occ.synchronize()
    rv = [t for d, t in res if d == 3]
    assert len(rv) == 1, res
    vol = rv[0]
    mass = gmsh.model.occ.getMass(3, vol)
    bb = gmsh.model.occ.getBoundingBox(3, vol)
    gmsh.option.setNumber("Mesh.CharacteristicLengthMin", 0.12)
    gmsh.option.setNumber("Mesh.CharacteristicLengthMax", 1.0)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 16)
    gmsh.option.setNumber("Mesh.ElementOrder", 1)
    gmsh.option.setNumber("Mesh.Binary", 1)
    gmsh.model.mesh.generate(2)
    out = OUT / f"quarter_{name}_fluid.stl"
    gmsh.write(str(out))
    gmsh.finalize()
    print(name, "volume_mm3", round(mass,1), "bbox", [round(x,2) for x in bb], "stl", str(out), "bytes", out.stat().st_size)
