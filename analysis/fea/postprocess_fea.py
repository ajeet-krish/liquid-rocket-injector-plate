#!/usr/bin/env python3
"""Extract structural metrics from CrucibleFEA global and local runs."""

import argparse
import json
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SY = 205.0e6  # 316L yield Pa


def fit_center_deflection(nodes, u, tets, T):
    body = tets[:, 10]
    fp_nodes = np.unique(tets[body == 3, :10])
    r = np.hypot(nodes[fp_nodes, 0], nodes[fp_nodes, 1])
    out = {}
    for name, z0 in (("top", T), ("bottom", 0.0)):
        sel = fp_nodes[(r < 0.020) & (np.abs(nodes[fp_nodes, 2] - z0) < 2e-5)]
        if len(sel) < 10:
            out[name] = None
            continue
        x = nodes[sel, 0]
        y = nodes[sel, 1]
        w = u[sel, 2]
        A = np.column_stack([np.ones_like(x), x, y, x * x + y * y])
        coef, *_ = np.linalg.lstsq(A, w, rcond=None)
        out[name] = {
            "n_nodes": int(len(sel)),
            "center_uz_mm": float(coef[0] * 1e3),
            "tilt_x_rad": float(coef[1]),
            "tilt_y_rad": float(coef[2]),
            "quad_coeff": float(coef[3]),
        }
    if out.get("top") and out.get("bottom"):
        out["mid_surface_center_uz_mm"] = float(
            0.5 * (out["top"]["center_uz_mm"] + out["bottom"]["center_uz_mm"])
        )
    return out


def flange_metrics(nodes, u, pairs, iface):
    sel = pairs[pairs[:, 2] == iface]
    s = sel[:, 0]
    m = sel[:, 1]
    us = u[s, 2]
    um = u[m, 2]
    opening = (um - us) if iface == 0 else (us - um)  # positive = separation
    x = nodes[s, 0]
    y = nodes[s, 1]
    r = np.hypot(x, y)
    near = (r > 0.0595) & (r < 0.076)
    X = np.column_stack(
        [
            np.ones(near.sum()),
            x[near],
            y[near],
            x[near] ** 2,
            x[near] * y[near],
            y[near] ** 2,
        ]
    )
    coef, *_ = np.linalg.lstsq(X, opening[near], rcond=None)
    th = np.linspace(0.0, 2.0 * math.pi, 720, endpoint=False)
    xr = 0.066 * np.cos(th)
    yr = 0.066 * np.sin(th)
    val = (
        coef[0]
        + coef[1] * xr
        + coef[2] * yr
        + coef[3] * xr**2
        + coef[4] * xr * yr
        + coef[5] * yr**2
    )
    sep = float(val.mean())
    ptp = float(val.max() - val.min())
    rot = float(math.hypot(coef[1], coef[2]))
    return {
        "n_pairs": int(len(sel)),
        "separation_mm": sep * 1e3,
        "tilt_ptp_mm": ptp * 1e3,
        "tilt_equiv_angle_mrad": ptp / 0.132 * 1e3,
        "plane_rotation_mrad": rot * 1e3,
        "raw_opening_min_mm": float(opening.min() * 1e3),
        "raw_opening_max_mm": float(opening.max() * 1e3),
        "raw_opening_mean_mm": float(opening.mean() * 1e3),
    }


def analyze_global(mesh_dir: Path, run_dir: Path):
    nodes = np.loadtxt(mesh_dir / "nodes.txt")
    tets = np.loadtxt(mesh_dir / "tets.txt", dtype=np.int64)
    pairs = np.loadtxt(mesh_dir / "contact_pairs.txt", dtype=np.int64)
    params = np.loadtxt(mesh_dir / "params.txt")
    T, z0, z1 = float(params[0]), float(params[1]), float(params[2])
    u = np.fromfile(run_dir / "u.bin", dtype=np.float64).reshape(-1, 3)
    stress = np.fromfile(run_dir / "stress.bin", dtype=np.float64).reshape(-1, 7)
    vm = stress[:, 0]
    cent = nodes[tets[:, :4]].mean(axis=1)
    body = tets[:, 10]
    r = np.hypot(cent[:, 0], cent[:, 1])
    z = cent[:, 2]

    def peak_mask(mask):
        if not np.any(mask):
            return None
        idx = np.where(mask)[0]
        j = idx[np.argmax(vm[idx])]
        return {
            "max_von_mises_mpa": float(vm[j] / 1e6),
            "safety_factor": float(SY / max(vm[j], 1.0)),
            "location_mm": [
                float(cent[j, 0] * 1e3),
                float(cent[j, 1] * 1e3),
                float(cent[j, 2] * 1e3),
            ],
            "radius_mm": float(r[j] * 1e3),
            "body": int(body[j]),
            "elements": int(mask.sum()),
        }

    # Ligament region: faceplate inner plate under the plenum radius
    ligament_mask = (body == 3) & (r < 0.0585)
    fp_plate_mask = (body == 3) & (r < 0.0602)
    dome_r4_mask = (
        (body == 1) & (r > 0.0675) & (r < 0.0765) & (z > T + 0.012) & (z < T + 0.0185)
    )
    groove_mask = (
        (body == 3)
        & (r > 0.064)
        & (r < 0.068)
        & (((z > T - 0.0023) & (z < T + 0.0002)) | ((z > -0.0002) & (z < 0.0023)))
    )
    out = {
        "center_deflection": fit_center_deflection(nodes, u, tets, T),
        "peak_overall": peak_mask(np.ones(len(vm), dtype=bool)),
        "peak_faceplate_inner_plate": peak_mask(fp_plate_mask),
        "peak_faceplate_ligament_zone": peak_mask(ligament_mask),
        "peak_dome_r4_root_fillet": peak_mask(dome_r4_mask),
        "peak_groove_edge_global": peak_mask(groove_mask),
        "peak_baffle": peak_mask(body == 2),
        "peak_adapter": peak_mask(body == 0),
        "flange_upper_gland_r66": flange_metrics(nodes, u, pairs, 0),
        "flange_lower_gland_r66": flange_metrics(nodes, u, pairs, 1),
        "max_displacement_mm": float(np.max(np.linalg.norm(u, axis=1)) * 1e3),
    }
    return out


def analyze_local(local_mesh_dir: Path, local_run_dir: Path):
    nodes = np.loadtxt(local_mesh_dir / "nodes.txt")
    tets = np.loadtxt(local_mesh_dir / "tets.txt", dtype=np.int64)
    meta = json.loads((local_mesh_dir / "meta.json").read_text())
    T = float(meta["T_m"])
    th0, th1 = meta.get("theta_deg", [7.5, 22.5])
    u = np.fromfile(local_run_dir / "u.bin", dtype=np.float64).reshape(-1, 3)
    stress = np.fromfile(local_run_dir / "stress.bin", dtype=np.float64).reshape(-1, 7)
    vm = stress[:, 0]
    cent = nodes[tets[:, :4]].mean(axis=1)
    r = np.hypot(cent[:, 0], cent[:, 1]) * 1e3
    z = cent[:, 2] * 1e3
    ang = np.degrees(np.arctan2(cent[:, 1], cent[:, 0]))
    T_mm = T * 1e3
    margin = (ang > th0 + 1.5) & (ang < th1 - 1.5)

    def peak_mask(mask):
        if not np.any(mask):
            return None
        idx = np.where(mask)[0]
        j = idx[np.argmax(vm[idx])]
        return {
            "max_von_mises_mpa": float(vm[j] / 1e6),
            "safety_factor": float(SY / max(vm[j], 1.0)),
            "location_mm": [float(cent[j, 0] * 1e3), float(cent[j, 1] * 1e3), float(cent[j, 2] * 1e3)],
            "radius_mm": float(r[j]),
            "elements": int(mask.sum()),
        }

    # R0.4 fillet tori: major radii 64.65 and 67.35 mm; centers at floor +/- 0.4 mm
    fillet_r = ((np.abs(r - 64.65) < 0.55) | (np.abs(r - 67.35) < 0.55))
    upper = fillet_r & (np.abs(z - (T_mm - 1.8)) < 0.55) & margin
    lower = fillet_r & (np.abs(z - 1.8) < 0.55) & margin
    groove_upper = (r > 63.8) & (r < 68.2) & (z > T_mm - 2.35) & (z < T_mm - 0.5) & margin
    groove_lower = (r > 63.8) & (r < 68.2) & (z > 0.5) & (z < 2.35) & margin
    return {
        "peak_upper_gland_fillet": peak_mask(upper),
        "peak_lower_gland_fillet": peak_mask(lower),
        "peak_upper_groove_interior": peak_mask(groove_upper),
        "peak_lower_groove_interior": peak_mask(groove_lower),
        "max_displacement_mm": float(np.max(np.linalg.norm(u, axis=1)) * 1e3),
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", required=True)
    ap.add_argument("--load-case", required=True, choices=["operating", "proof"])
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    mesh_dir = ROOT / "analysis/fea/meshes" / args.variant
    run_dir = ROOT / "analysis/fea/runs" / f"{args.variant}_{args.load_case}"
    result = {
        "variant": args.variant,
        "load_case": args.load_case,
        "global": analyze_global(mesh_dir, run_dir),
    }
    local_mesh = ROOT / "analysis/fea/meshes" / f"{args.variant}_groove_local"
    local_run = ROOT / "analysis/fea/runs" / f"{args.variant}_{args.load_case}_groove"
    if local_run.exists() and (local_run / "stress.bin").exists():
        result["local_groove"] = analyze_local(local_mesh, local_run)
    out = Path(args.out) if args.out else run_dir / "metrics.json"
    out.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
