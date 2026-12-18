#!/usr/bin/env python3
"""Build the global 4-body T10 assembly mesh and solver bundle for CrucibleFEA.

Uses Gmsh OpenCASCADE to:
  - import the SolidCraft STEP assembly (mm -> m in output)
  - remove O-rings, defeature R0.4 gland fillets in the global mesh (those are
    handled in local submodels at exact geometry)
  - fragment the four 316L bodies so bonded interfaces share nodes
  - split faceplate flange contact surfaces into duplicate nodes for unilateral
    contact
  - classify exterior T6 faces into pressure load groups
  - write a simple mesh bundle for the C++ driver
"""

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
        "thickness_mm": 14.0,
        "baffle_z": (30.0, 35.0),
        "orifice_d_mm": 2.8,
        "top_z_mm": 102.0,
    },
    "thick_plate": {
        "step": ROOT / "exports/rocket_injector_thick_plate_solids.step",
        "thickness_mm": 18.0,
        "baffle_z": (34.0, 39.0),
        "orifice_d_mm": 3.2,
        "top_z_mm": 106.0,
    },
}

BODY_NAMES = {
    0: "chamber_adapter_ring",
    1: "injector_dome",
    2: "baffle_plate",
    3: "injector_faceplate",
}

# Pressure face group ids
GRP_EXTERIOR = 0
GRP_UPSTREAM_BAFFLE = 1  # dome/inlet/baffle top, pressure above baffle
GRP_PLENUM = 2  # baffle bottom, faceplate top, upper groove
GRP_DOWNSTREAM = 3  # faceplate bottom, lower groove, adapter bore
GRP_ORIFICE_WALL = 4  # 49 orifice bore walls, linear z gradient
GRP_BAFFLE_WINDOW = 5  # 12 baffle window walls, linear z gradient


def bolt_centers_mm():
    return [
        (
            81.0 * math.cos(math.radians(30.0 * k)),
            81.0 * math.sin(math.radians(30.0 * k)),
        )
        for k in range(12)
    ]


def orifice_centers_mm():
    pts = [(0.0, 0.0)]
    for r, n in ((20.0, 8), (36.0, 16), (50.0, 24)):
        for k in range(n):
            ang = 2.0 * math.pi * k / n
            pts.append((r * math.cos(ang), r * math.sin(ang)))
    return pts


def build(
    variant: str,
    out_dir: Path,
    mesh_max: float = 15.0,
    mesh_min: float = 5.0,
    fillet_size: float = 1.0,
    fillet_dist: float = 2.5,
    hole_size: float = 2.0,
    hole_dist: float = 1.0,
):
    spec = VARIANTS[variant]
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 1)
    gmsh.model.add(f"injector_{variant}")

    gmsh.model.occ.importShapes(str(spec["step"]))
    gmsh.model.occ.synchronize()

    # Identify volumes by geometry, remove O-rings.
    vol_info = {}
    for dim, tag in gmsh.model.getEntities(3):
        bb = gmsh.model.occ.getBoundingBox(dim, tag)
        vol_info[tag] = bb
    adapter_tag = dome_tag = baffle_tag = faceplate_tag = None
    oring_tags = []
    for tag, bb in vol_info.items():
        zmin, zmax = bb[2], bb[5]
        if zmax < 5.0 and zmin < -5.0:
            adapter_tag = tag
        elif zmax > 50.0:
            dome_tag = tag
        elif 13.0 < zmax < 19.5 and abs(bb[3] - 93.0) < 1.0:
            faceplate_tag = tag
        elif 25.0 < zmin < 45.0 and abs(bb[0] + 60.0) < 1.0:
            baffle_tag = tag
        else:
            oring_tags.append(tag)
    assert None not in (adapter_tag, dome_tag, baffle_tag, faceplate_tag), vol_info
    if oring_tags:
        gmsh.model.occ.remove([(3, t) for t in oring_tags], recursive=True)
        gmsh.model.occ.synchronize()

    # Defeature R0.4 toroidal gland fillets on the faceplate for the global mesh.
    torus_surfaces = []
    for dim, tag in gmsh.model.getBoundary([(3, faceplate_tag)], oriented=False):
        if dim == 2 and gmsh.model.getType(2, tag) == "Torus":
            torus_surfaces.append(tag)
    if torus_surfaces:
        gmsh.model.occ.defeature([faceplate_tag], torus_surfaces, removeVolume=True)
        gmsh.model.occ.synchronize()

    # Re-identify body tags after defeature (usually unchanged).
    body_vol_tags = {}
    for dim, tag in gmsh.model.getEntities(3):
        bb = gmsh.model.occ.getBoundingBox(dim, tag)
        zmin, zmax = bb[2], bb[5]
        if zmax < 5.0 and zmin < -5.0:
            body_vol_tags[0] = tag
        elif zmax > 50.0:
            body_vol_tags[1] = tag
        elif 25.0 < zmin < 45.0 and abs(bb[0] + 60.0) < 1.0:
            body_vol_tags[2] = tag
        elif 13.0 < zmax < 19.5 and abs(bb[3] - 93.0) < 1.0:
            body_vol_tags[3] = tag

    tags = [body_vol_tags[i] for i in range(4)]
    out_dt, out_map = gmsh.model.occ.fragment([(3, t) for t in tags], [])
    gmsh.model.occ.synchronize()
    # Map fragment volume tags back to body ids.
    frag_to_body = {}
    for bi, t in enumerate(tags):
        if bi < len(out_map):
            for dim, ftag in out_map[bi]:
                if dim == 3:
                    frag_to_body[ftag] = bi
    # Sometimes fragment output preserves tags; guard.
    if not frag_to_body:
        for bi, (dim, ftag) in enumerate(out_dt):
            frag_to_body[ftag] = min(bi, 3)

    # Find dome fillet torus surfaces after fragment for local refinement.
    dome_frag_tags = [ft for ft, b in frag_to_body.items() if b == 1]
    dome_torus = []
    for dt in dome_frag_tags:
        for dim, s in gmsh.model.getBoundary([(3, dt)], oriented=False):
            if dim == 2 and gmsh.model.getType(2, s) == "Torus":
                dome_torus.append(s)

    # Identify faceplate hole cylinder surfaces (49 orifices and 12 bolt holes).
    faceplate_frag_tags = [ft for ft, b in frag_to_body.items() if b == 3]
    hole_surfaces = []
    T_mm = spec["thickness_mm"]
    for ft in faceplate_frag_tags:
        for dim, s in gmsh.model.getBoundary([(3, ft)], oriented=False):
            if dim != 2 or gmsh.model.getType(2, s) != "Cylinder":
                continue
            bb = gmsh.model.occ.getBoundingBox(2, s)
            ex, ey, ez = bb[3] - bb[0], bb[4] - bb[1], bb[5] - bb[2]
            if max(ex, ey) < 15.0 and ez > T_mm - 0.5:
                bx = 0.5 * (bb[0] + bb[3])
                by = 0.5 * (bb[1] + bb[4])
                if min(math.hypot(bx - ox, by - oy) for ox, oy in orifice_centers_mm()) < 0.8:
                    hole_surfaces.append(s)

    field_ids = []
    if dome_torus:
        fdist = gmsh.model.mesh.field.add("Distance")
        gmsh.model.mesh.field.setNumbers(fdist, "SurfacesList", dome_torus)
        gmsh.model.mesh.field.setNumber(fdist, "Sampling", 80)
        fth = gmsh.model.mesh.field.add("Threshold")
        gmsh.model.mesh.field.setNumber(fth, "InField", fdist)
        gmsh.model.mesh.field.setNumber(fth, "SizeMin", fillet_size)
        gmsh.model.mesh.field.setNumber(fth, "SizeMax", mesh_max)
        gmsh.model.mesh.field.setNumber(fth, "DistMin", 0.4)
        gmsh.model.mesh.field.setNumber(fth, "DistMax", fillet_dist)
        field_ids.append(fth)
    if hole_surfaces:
        hdist = gmsh.model.mesh.field.add("Distance")
        gmsh.model.mesh.field.setNumbers(hdist, "SurfacesList", hole_surfaces)
        gmsh.model.mesh.field.setNumber(hdist, "Sampling", 80)
        hth = gmsh.model.mesh.field.add("Threshold")
        gmsh.model.mesh.field.setNumber(hth, "InField", hdist)
        gmsh.model.mesh.field.setNumber(hth, "SizeMin", hole_size)
        gmsh.model.mesh.field.setNumber(hth, "SizeMax", mesh_max)
        gmsh.model.mesh.field.setNumber(hth, "DistMin", 0.4)
        gmsh.model.mesh.field.setNumber(hth, "DistMax", hole_dist)
        field_ids.append(hth)
    if field_ids:
        if len(field_ids) == 1:
            gmsh.model.mesh.field.setAsBackgroundMesh(field_ids[0])
        else:
            fmin = gmsh.model.mesh.field.add("Min")
            gmsh.model.mesh.field.setNumbers(fmin, "FieldsList", field_ids)
            gmsh.model.mesh.field.setAsBackgroundMesh(fmin)

    for name, val in (
        ("Mesh.CharacteristicLengthMin", min(mesh_min, fillet_size)),
        ("Mesh.CharacteristicLengthMax", mesh_max),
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
    msh_path = out_dir / f"{variant}_global.msh"
    gmsh.write(str(msh_path))

    # ---------------- extract nodes and T10 elements -----------------
    node_tags, node_coords, _ = gmsh.model.mesh.getNodes()
    node_tags = np.asarray(node_tags, dtype=np.int64)
    node_coords = np.asarray(node_coords, dtype=np.float64).reshape(-1, 3)
    tag_to_idx = {int(t): i for i, t in enumerate(node_tags)}
    nodes_mm = node_coords.copy()

    tets = []  # (10 node indices Crucible order, body_id)
    for dim, etag in gmsh.model.getEntities(3):
        body = frag_to_body.get(etag, None)
        if body is None:
            continue
        etypes, _, enodes = gmsh.model.mesh.getElements(3, etag)
        for etype, nodes_flat in zip(etypes, enodes):
            if etype != 11:
                continue
            arr = np.asarray(nodes_flat, dtype=np.int64).reshape(-1, 10)
            for row in arr:
                idx = [tag_to_idx[int(t)] for t in row]
                # Gmsh T10 -> Crucible T10 (swap edge nodes 8 and 9)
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
                tets.append(cruc + [body])
    gmsh.finalize()

    tets = np.asarray(tets, dtype=np.int64)
    print(f"[{variant}] raw mesh: {len(nodes_mm)} nodes, {len(tets)} T10 elements")
    for b in range(4):
        print(f"  body {BODY_NAMES[b]}: {int(np.sum(tets[:, 10] == b))} tets")

    # ---------------- node splitting for flange contact ---------------
    T = spec["thickness_mm"]
    z_b0, z_b1 = spec["baffle_z"]
    node_bodies = [set() for _ in range(len(nodes_mm))]
    for tet in tets:
        b = int(tet[10])
        for n in tet[:10]:
            node_bodies[int(n)].add(b)

    new_nodes = []
    split_map = {}
    contact_pairs = []
    for i in range(len(nodes_mm)):
        x, y, z = nodes_mm[i]
        r = math.hypot(x, y)
        bodies = node_bodies[i]
        if 3 in bodies and 1 in bodies and abs(z - T) < 0.08 and 59.4 < r < 90.6:
            new_idx = len(nodes_mm) + len(new_nodes)
            new_nodes.append([x, y, z])
            split_map[i] = new_idx
            contact_pairs.append((new_idx, i, 0))  # upper interface
        elif 3 in bodies and 0 in bodies and abs(z) < 0.08 and 59.4 < r < 90.6:
            new_idx = len(nodes_mm) + len(new_nodes)
            new_nodes.append([x, y, z])
            split_map[i] = new_idx
            contact_pairs.append((new_idx, i, 1))  # lower interface
    if new_nodes:
        nodes_mm = np.vstack([nodes_mm, np.asarray(new_nodes, dtype=np.float64)])
    # Reassign faceplate elements to duplicate nodes
    if split_map:
        for ei in range(len(tets)):
            if int(tets[ei, 10]) != 3:
                continue
            for k in range(10):
                ni = int(tets[ei, k])
                if ni in split_map:
                    tets[ei, k] = split_map[ni]
    print(
        f"[{variant}] contact split: {len(new_nodes)} duplicated nodes, {len(contact_pairs)} contact pairs"
    )

    # ---------------- boundary faces and classification ---------------
    FACE_LOCAL = [
        (1, 2, 3, 5, 9, 8),  # opposite vertex 0
        (0, 3, 2, 7, 9, 6),  # opposite vertex 1
        (0, 1, 3, 4, 8, 7),  # opposite vertex 2
        (0, 2, 1, 6, 5, 4),  # opposite vertex 3
    ]

    def face_key(corners):
        return tuple(sorted(int(corners[i]) for i in range(3)))

    face_count = {}
    face_records = []
    for tet in tets:
        body = int(tet[10])
        tet_c = np.mean(nodes_mm[tet[:4], :], axis=0)
        for fl in FACE_LOCAL:
            nodes_f = [int(tet[j]) for j in fl]
            corners = nodes_f[:3]
            key = face_key(corners)
            face_count[key] = face_count.get(key, 0) + 1
            face_records.append((key, body, nodes_f, tet_c))
    boundary = [
        (body, nodes_f, tet_c)
        for key, body, nodes_f, tet_c in face_records
        if face_count[key] == 1
    ]
    print(f"[{variant}] boundary T6 faces: {len(boundary)}")

    bolt_c = bolt_centers_mm()
    orif_c = orifice_centers_mm()
    orif_r = spec["orifice_d_mm"] * 0.5

    def classify_face(body, nodes_f_pc, centroid, normal):
        """Return pressure group id for an outward-oriented face."""
        cx, cy, cz = centroid
        rc = math.hypot(cx, cy)
        nx, ny, nz = normal
        nr = (nx * cx + ny * cy) / rc if rc > 1e-9 else 0.0

        if body == 0:  # adapter ring
            if 59.5 < rc < 60.25 and abs(nz) < 0.6 and -12.1 < cz < 0.1:
                return GRP_DOWNSTREAM
            return GRP_EXTERIOR

        if body == 1:  # dome
            inner = False
            # Inlet bore wall, radius 16 mm, inward-facing
            if 15.4 < rc < 16.4 and nr < -0.4 and cz > T + 0.5:
                inner = True
            elif T + 0.2 < cz < T + 45.6 and rc < 60.4:
                zrel = cz - (T + 21.0)
                if zrel <= 0.0:
                    r_cav = 60.0
                elif zrel < 24.0:
                    r_cav = 60.0 * math.sqrt(max(0.0, 1.0 - (zrel / 24.0) ** 2))
                else:
                    r_cav = 0.0
                if rc <= r_cav + 0.4 and (nr < 0.35 or nz < 0.35):
                    inner = True
            if inner:
                return GRP_UPSTREAM_BAFFLE if cz > z_b1 + 0.1 else GRP_PLENUM
            return GRP_EXTERIOR

        if body == 2:  # baffle plate
            if abs(cz - z_b1) < 0.25 and nz > 0.5:
                return GRP_UPSTREAM_BAFFLE
            if abs(cz - z_b0) < 0.25 and nz < -0.5:
                return GRP_PLENUM
            if z_b0 - 0.25 < cz < z_b1 + 0.25 and rc < 60.4:
                return GRP_BAFFLE_WINDOW
            return GRP_EXTERIOR

        if body == 3:  # faceplate
            # Top/bottom wetted faces inside the 60 mm cavity radius
            if abs(cz - T) < 0.2 and nz > 0.5:
                return GRP_PLENUM if rc < 60.2 else GRP_EXTERIOR
            if abs(cz) < 0.2 and nz < -0.5:
                return GRP_DOWNSTREAM if rc < 60.2 else GRP_EXTERIOR
            # Upper and lower O-ring gland wetted surfaces
            if 64.0 < rc < 68.0 and T - 2.35 < cz < T + 0.15:
                return GRP_PLENUM
            if 64.0 < rc < 68.0 and -0.15 < cz < 2.35:
                return GRP_DOWNSTREAM
            # 49 orifice bore walls
            if -0.2 < cz < T + 0.2 and abs(nz) < 0.75:
                dmin = min(math.hypot(cx - ox, cy - oy) for ox, oy in orif_c)
                if dmin < orif_r + 0.45 and rc > 2.0:
                    return GRP_ORIFICE_WALL
                # central orifice
                if dmin < orif_r + 0.45:
                    return GRP_ORIFICE_WALL
            return GRP_EXTERIOR
        return GRP_EXTERIOR

    group_area = {g: 0.0 for g in range(6)}
    group_force_axial = {g: 0.0 for g in range(6)}
    faces_out = []
    for body, nodes_f, tet_c in boundary:
        pts = nodes_mm[nodes_f]
        c0, c1, c2 = pts[0], pts[1], pts[2]
        normal = np.cross(c1 - c0, c2 - c0)
        nlen = np.linalg.norm(normal)
        if nlen < 1e-12:
            continue
        normal = normal / nlen
        cent = np.mean(pts, axis=0)
        # orient outward from owning tet centroid
        if np.dot(normal, cent - tet_c) < 0.0:
            # flip ordering: [c0,c2,c1,m20,m12,m01]
            nodes_f = [
                nodes_f[0],
                nodes_f[2],
                nodes_f[1],
                nodes_f[5],
                nodes_f[4],
                nodes_f[3],
            ]
            # recompute centroid same; normal flips
            normal = -normal
        # area of planar T6 face (use corner triangle)
        area = 0.5 * np.linalg.norm(
            np.cross(
                nodes_mm[nodes_f[1]] - nodes_mm[nodes_f[0]],
                nodes_mm[nodes_f[2]] - nodes_mm[nodes_f[0]],
            )
        )
        grp = classify_face(body, nodes_f, cent, normal)
        group_area[grp] += area
        faces_out.append(nodes_f + [grp, body])

    print(f"[{variant}] face groups and areas (mm^2):")
    for g in range(6):
        print(f"  group {g}: area={group_area[g]:.1f}")
    print(f"[{variant}] physical projected axial face area by group (mm^2):")
    # Also compute z-normal force coefficient sanity (sum nz*area per group)
    zn = {g: 0.0 for g in range(6)}
    for face in faces_out:
        nf = face[:6]
        grp = face[6]
        p = nodes_mm[nf]
        cr = np.cross(p[1] - p[0], p[2] - p[0])
        a = 0.5 * np.linalg.norm(cr)
        nz = cr[2] / (2 * a) if a > 0 else 0.0
        zn[grp] += nz * a
    for g in range(6):
        print(f"  group {g}: sum(nz*A)={zn[g]:.1f} mm^2")

    # ---------------- fixed bolt-hole nodes ---------------------------
    fixed = []
    for i, (x, y, z) in enumerate(nodes_mm):
        for bx, by in bolt_c:
            if abs(math.hypot(x - bx, y - by) - 4.5) <= 0.12:
                fixed.append(i)
                break
    print(f"[{variant}] fixed bolt-hole nodes: {len(fixed)}")

    # ---------------- write bundle ------------------------------------
    nodes_m = nodes_mm * 1e-3
    with open(out_dir / "nodes.txt", "w") as f:
        for p in nodes_m:
            f.write(f"{p[0]:.9f} {p[1]:.9f} {p[2]:.9f}\n")
    with open(out_dir / "tets.txt", "w") as f:
        for tet in tets:
            f.write(" ".join(str(int(v)) for v in tet[:10]) + f" {int(tet[10])}\n")
    with open(out_dir / "faces.txt", "w") as f:
        for face in faces_out:
            f.write(
                " ".join(str(int(v)) for v in face[:6])
                + f" {int(face[6])} {int(face[7])}\n"
            )
    with open(out_dir / "contact_pairs.txt", "w") as f:
        for s, m, iface in contact_pairs:
            f.write(f"{s} {m} {iface}\n")
    with open(out_dir / "fixed_nodes.txt", "w") as f:
        for i in fixed:
            f.write(f"{i}\n")
    meta = {
        "variant": variant,
        "nodes": int(len(nodes_m)),
        "tets": int(len(tets)),
        "faces": int(len(faces_out)),
        "contact_pairs": int(len(contact_pairs)),
        "fixed_nodes": int(len(fixed)),
        "plate_thickness_m": T * 1e-3,
        "baffle_z_m": [z_b0 * 1e-3, z_b1 * 1e-3],
        "orifice_d_m": spec["orifice_d_mm"] * 1e-3,
        "top_z_m": spec["top_z_mm"] * 1e-3,
        "face_group_areas_mm2": {str(g): group_area[g] for g in range(6)},
    }
    (out_dir / "meta.json").write_text(json.dumps(meta, indent=2) + "\n")
    (out_dir / "params.txt").write_text(
        f"{T * 1e-3:.9f} {z_b0 * 1e-3:.9f} {z_b1 * 1e-3:.9f}\n"
    )
    print(f"[{variant}] wrote bundle to {out_dir}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", required=True, choices=sorted(VARIANTS))
    ap.add_argument("--out", default=None)
    ap.add_argument("--mesh-max", type=float, default=15.0)
    ap.add_argument("--mesh-min", type=float, default=5.0)
    ap.add_argument("--fillet-size", type=float, default=1.0)
    ap.add_argument("--hole-size", type=float, default=2.0)
    args = ap.parse_args()
    out = Path(args.out) if args.out else ROOT / "analysis/fea/meshes" / args.variant
    build(
        args.variant,
        out,
        mesh_max=args.mesh_max,
        mesh_min=args.mesh_min,
        fillet_size=args.fillet_size,
        hole_size=args.hole_size,
    )


if __name__ == "__main__":
    main()
