#!/usr/bin/env python3
"""Build fine local 30-degree sector submodel around the upper and lower
O-ring glands with exact R0.4 fillets for local stress recovery."""

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "/opt/homebrew/lib")
import gmsh  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]

VARIANTS = {
    "baseline": {
        "step": ROOT / "exports/rocket_injector_baseline_solids.step",
        "T": 14.0,
    },
    "thick_plate": {
        "step": ROOT / "exports/rocket_injector_thick_plate_solids.step",
        "T": 18.0,
    },
}


def build(
    variant: str,
    out_dir: Path,
    theta0_deg: float = 0.0,
    theta1_deg: float = 30.0,
    max_size: float = 2.0,
    groove_size: float = 0.45,
    fillet_size: float = 0.07,
    fillet_dist: float = 0.45,
):
    spec = VARIANTS[variant]
    T = spec["T"]
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 1)
    gmsh.model.add(f"groove_{variant}")
    gmsh.model.occ.importShapes(str(spec["step"]))
    gmsh.model.occ.synchronize()
    # find faceplate volume and remove others
    fp = None
    for dim, tag in gmsh.model.getEntities(3):
        bb = gmsh.model.occ.getBoundingBox(dim, tag)
        if 13.0 < bb[5] < 19.5 and abs(bb[3] - 93.0) < 1.0:
            fp = tag
    assert fp is not None
    for dim, tag in list(gmsh.model.getEntities(3)):
        if tag != fp:
            gmsh.model.occ.remove([(dim, tag)], recursive=True)
    gmsh.model.occ.synchronize()

    # Wedge prism covering theta0..theta1, large radius > 72 mm, z -1..T+1
    Rbig = 120.0
    p0 = gmsh.model.occ.addPoint(0.0, 0.0, -1.0)
    p1 = gmsh.model.occ.addPoint(Rbig, 0.0, -1.0)
    span_deg = theta1_deg - theta0_deg
    p2 = gmsh.model.occ.addPoint(
        Rbig * math.cos(math.radians(span_deg)),
        Rbig * math.sin(math.radians(span_deg)),
        -1.0,
    )
    l1 = gmsh.model.occ.addLine(p0, p1)
    l2 = gmsh.model.occ.addLine(p1, p2)
    l3 = gmsh.model.occ.addLine(p2, p0)
    cl = gmsh.model.occ.addCurveLoop([l1, l2, l3])
    ps = gmsh.model.occ.addPlaneSurface([cl])
    ext = gmsh.model.occ.extrude([(2, ps)], 0.0, 0.0, T + 2.0)
    prism_tag = [t for d, t in ext if d == 3][0]
    if theta0_deg != 0.0:
        gmsh.model.occ.rotate(
            [(3, prism_tag)], 0, 0, 0, 0, 0, 1, math.radians(theta0_deg)
        )
    gmsh.model.occ.synchronize()

    # Intersect with faceplate, then with outer cylinder r=72, then cut inner r=60
    out, _ = gmsh.model.occ.intersect(
        [(3, fp)], [(3, prism_tag)], removeObject=True, removeTool=True
    )
    gmsh.model.occ.synchronize()
    cyl_out = gmsh.model.occ.addCylinder(0, 0, -2.0, 0, 0, T + 4.0, 72.0)
    out, _ = gmsh.model.occ.intersect(
        out, [(3, cyl_out)], removeObject=True, removeTool=True
    )
    gmsh.model.occ.synchronize()
    cyl_in = gmsh.model.occ.addCylinder(0, 0, -2.0, 0, 0, T + 4.0, 60.0)
    out, _ = gmsh.model.occ.cut(out, [(3, cyl_in)], removeObject=True, removeTool=True)
    gmsh.model.occ.synchronize()
    sector_vols = [t for d, t in out if d == 3]
    if not sector_vols:
        # try querying current volumes
        sector_vols = [t for d, t in gmsh.model.getEntities(3)]
    print("sector volumes", sector_vols)
    assert len(sector_vols) >= 1
    vol = sector_vols[0]
    bb = gmsh.model.occ.getBoundingBox(3, vol)
    print(
        "sector bbox",
        [round(x, 2) for x in bb],
        "volume mm3",
        round(gmsh.model.occ.getMass(3, vol), 1),
    )

    # Classify boundary surfaces
    groove_surfs, torus_surfs = [], []
    for dim, s in gmsh.model.getBoundary([(3, vol)], oriented=False):
        if dim != 2:
            continue
        typ = gmsh.model.getType(2, s)
        bb = gmsh.model.occ.getBoundingBox(2, s)
        zmin, zmax = bb[2], bb[5]
        ez = zmax - zmin
        is_groove = False
        if typ == "Torus":
            is_groove = True
            torus_surfs.append(s)
        elif typ == "Cylinder":
            if (T - 2.4 < zmin < T - 1.2 and zmax > T - 0.2) or (
                -0.2 < zmin < 0.3 and 1.2 < zmax < 2.5
            ):
                is_groove = True
        elif typ == "Plane":
            zc = 0.5 * (zmin + zmax)
            if abs(zc - (T - 2.2)) < 0.08 or abs(zc - 2.2) < 0.08:
                is_groove = True
        if is_groove:
            groove_surfs.append(s)
    print("groove surfaces", len(groove_surfs), "torus", len(torus_surfs))

    # Fields: fine at fillets, medium around groove, coarse far field
    if groove_surfs:
        d1 = gmsh.model.mesh.field.add("Distance")
        gmsh.model.mesh.field.setNumbers(d1, "SurfacesList", groove_surfs)
        gmsh.model.mesh.field.setNumber(d1, "Sampling", 120)
        th1 = gmsh.model.mesh.field.add("Threshold")
        gmsh.model.mesh.field.setNumber(th1, "InField", d1)
        gmsh.model.mesh.field.setNumber(th1, "SizeMin", groove_size)
        gmsh.model.mesh.field.setNumber(th1, "SizeMax", max_size)
        gmsh.model.mesh.field.setNumber(th1, "DistMin", 0.2)
        gmsh.model.mesh.field.setNumber(th1, "DistMax", 1.5)
        fields = [th1]
        if torus_surfs:
            d2 = gmsh.model.mesh.field.add("Distance")
            gmsh.model.mesh.field.setNumbers(d2, "SurfacesList", torus_surfs)
            gmsh.model.mesh.field.setNumber(d2, "Sampling", 200)
            th2 = gmsh.model.mesh.field.add("Threshold")
            gmsh.model.mesh.field.setNumber(th2, "InField", d2)
            gmsh.model.mesh.field.setNumber(th2, "SizeMin", fillet_size)
            gmsh.model.mesh.field.setNumber(th2, "SizeMax", max_size)
            gmsh.model.mesh.field.setNumber(th2, "DistMin", 0.03)
            gmsh.model.mesh.field.setNumber(th2, "DistMax", fillet_dist)
            fields.append(th2)
        if len(fields) == 1:
            gmsh.model.mesh.field.setAsBackgroundMesh(fields[0])
        else:
            fm = gmsh.model.mesh.field.add("Min")
            gmsh.model.mesh.field.setNumbers(fm, "FieldsList", fields)
            gmsh.model.mesh.field.setAsBackgroundMesh(fm)

    for name, val in (
        ("Mesh.CharacteristicLengthMin", fillet_size * 0.7),
        ("Mesh.CharacteristicLengthMax", max_size),
        ("Mesh.MeshSizeFromCurvature", 0),
        ("Mesh.MeshSizeExtendFromBoundary", 0),
        ("Mesh.CharacteristicLengthFromPoints", 0),
        ("Mesh.ElementOrder", 2),
        ("Mesh.SecondOrderLinear", 1),
        ("Mesh.Binary", 0),
        ("Mesh.MshFileVersion", 4.1),
        ("Mesh.Optimize", 1),
    ):
        gmsh.option.setNumber(name, val)
    gmsh.model.mesh.generate(3)
    out_dir.mkdir(parents=True, exist_ok=True)
    gmsh.write(str(out_dir / f"{variant}_groove_local.msh"))

    # Extract nodes and T10 elements
    node_tags, node_coords, _ = gmsh.model.mesh.getNodes()
    node_tags = np.asarray(node_tags, dtype=np.int64)
    node_coords = np.asarray(node_coords, dtype=np.float64).reshape(-1, 3)
    tag_to_idx = {int(t): i for i, t in enumerate(node_tags)}
    nodes_mm = node_coords.copy()
    tets = []
    for dim, etag in gmsh.model.getEntities(3):
        etypes, _, enodes = gmsh.model.mesh.getElements(3, etag)
        for etype, nf in zip(etypes, enodes):
            if etype != 11:
                continue
            arr = np.asarray(nf, dtype=np.int64).reshape(-1, 10)
            for row in arr:
                idx = [tag_to_idx[int(t)] for t in row]
                cruc = [
                    idx[0],
                    idx[1],
                    idx[2],
                    idx[3],
                    idx[4],
                    idx[5],
                    idx[6],
                    idx[7],
                    idx[9],
                    idx[8],
                ]
                tets.append(cruc + [0])
    tets = np.asarray(tets, dtype=np.int64)
    print(f"local mesh raw: {len(nodes_mm)} nodes, {len(tets)} tets")
    gmsh.finalize()

    # Boundary faces from tets (same extraction as global)
    FACE_LOCAL = [
        (1, 2, 3, 5, 9, 8),
        (0, 3, 2, 7, 9, 6),
        (0, 1, 3, 4, 8, 7),
        (0, 2, 1, 6, 5, 4),
    ]
    face_count = {}
    face_records = []
    for tet in tets:
        tet_c = np.mean(nodes_mm[tet[:4], :], axis=0)
        for fl in FACE_LOCAL:
            nodes_f = [int(tet[j]) for j in fl]
            key = tuple(sorted(nodes_f[:3]))
            face_count[key] = face_count.get(key, 0) + 1
            face_records.append((key, nodes_f, tet_c))
    boundary = [
        (nodes_f, tet_c) for key, nodes_f, tet_c in face_records if face_count[key] == 1
    ]

    faces_out = []
    boundary_nodes = set()
    groove_only_nodes = set()
    for nodes_f, tet_c in boundary:
        pts = nodes_mm[nodes_f]
        c0, c1, c2 = pts[0], pts[1], pts[2]
        normal = np.cross(c1 - c0, c2 - c0)
        nlen = np.linalg.norm(normal)
        if nlen < 1e-12:
            continue
        normal /= nlen
        cent = np.mean(pts, axis=0)
        if np.dot(normal, cent - tet_c) < 0:
            nodes_f = [
                nodes_f[0],
                nodes_f[2],
                nodes_f[1],
                nodes_f[5],
                nodes_f[4],
                nodes_f[3],
            ]
            normal = -normal
        r = math.hypot(cent[0], cent[1])
        nrad = (normal[0] * cent[0] + normal[1] * cent[1]) / r if r > 1e-9 else 0.0
        grp = 0
        # groove pressure groups: upper 1, lower 2. Exclude radial/angular cut planes
        # whose normals are tangential (nrad ~ 0 and nz ~ 0).
        if 63.8 < r < 68.2 and (abs(nrad) > 0.3 or abs(normal[2]) > 0.3):
            if T - 2.35 < cent[2] < T - 0.02:
                grp = 1
            elif 0.02 < cent[2] < 2.35:
                grp = 2
        faces_out.append(nodes_f + [grp, 0])
        for n in nodes_f:
            boundary_nodes.add(n)
            if grp != 0:
                groove_only_nodes.add(n)
    # Dirichlet nodes: all boundary nodes that are not exclusively in groove surfaces
    groove_node_set = set()
    for f in faces_out:
        if f[6] != 0:
            for n in f[:6]:
                groove_node_set.add(n)
    # nodes on groove surfaces that also appear in a non-groove face stay fixed
    nongroove_nodes = set()
    for f in faces_out:
        if f[6] == 0:
            for n in f[:6]:
                nongroove_nodes.add(n)
    dirichlet_nodes = sorted(nongroove_nodes)

    # Save bundle
    nodes_m = nodes_mm * 1e-3
    with open(out_dir / "nodes.txt", "w") as f:
        for p in nodes_m:
            f.write(f"{p[0]:.9f} {p[1]:.9f} {p[2]:.9f}\n")
    with open(out_dir / "tets.txt", "w") as f:
        for tet in tets:
            f.write(" ".join(str(int(v)) for v in tet[:10]) + " 0\n")
    with open(out_dir / "faces.txt", "w") as f:
        for face in faces_out:
            f.write(" ".join(str(int(v)) for v in face[:6]) + f" {int(face[6])} 0\n")
    with open(out_dir / "dirichlet_nodes.txt", "w") as f:
        for n in dirichlet_nodes:
            f.write(f"{n}\n")
    meta = {
        "variant": variant,
        "nodes": int(len(nodes_m)),
        "tets": int(len(tets)),
        "faces": int(len(faces_out)),
        "groove_faces": int(sum(1 for f in faces_out if f[6] != 0)),
        "dirichlet_nodes": int(len(dirichlet_nodes)),
        "T_m": T * 1e-3,
        "theta_deg": [theta0_deg, theta1_deg],
    }
    (out_dir / "meta.json").write_text(json.dumps(meta, indent=2) + "\n")
    print("wrote local bundle", out_dir, meta)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", required=True, choices=sorted(VARIANTS))
    ap.add_argument("--out", default=None)
    ap.add_argument("--theta0", type=float, default=7.5)
    ap.add_argument("--theta1", type=float, default=22.5)
    args = ap.parse_args()
    out = (
        Path(args.out)
        if args.out
        else ROOT / "analysis/fea/meshes" / f"{args.variant}_groove_local"
    )
    build(args.variant, out, theta0_deg=args.theta0, theta1_deg=args.theta1)


if __name__ == "__main__":
    main()
