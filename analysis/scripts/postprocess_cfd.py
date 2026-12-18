#!/usr/bin/env python3
"""Post-process AK-Vortex 3D injector snapshots into hydraulic metrics."""

import argparse
import json
import math
import struct
from pathlib import Path

import numpy as np

RHO = 998.0
MU = 1.002e-3
U_SCALE = 5.6 / 0.02  # physical m/s per lattice velocity unit

VARIANTS = {
    "unbaffled_baseline": {
        "top_z": 0.102,
        "thickness": 0.014,
        "orifice_d": 0.0028,
        "baffle_z": None,
        "baffled": False,
    },
    "baffled_baseline": {
        "top_z": 0.102,
        "thickness": 0.014,
        "orifice_d": 0.0028,
        "baffle_z": (0.030, 0.035),
        "baffled": True,
    },
    "unbaffled_thick_plate": {
        "top_z": 0.106,
        "thickness": 0.018,
        "orifice_d": 0.0032,
        "baffle_z": None,
        "baffled": False,
    },
    "baffled_thick_plate": {
        "top_z": 0.106,
        "thickness": 0.018,
        "orifice_d": 0.0032,
        "baffle_z": (0.034, 0.039),
        "baffled": True,
    },
}


def read_snapshot(path):
    with open(path, "rb") as f:
        magic = f.read(4)
        if magic != b"V3D1":
            raise ValueError(f"Unexpected magic {magic!r}")
        nx, ny, nz = struct.unpack("<3I", f.read(12))
        step = struct.unpack("<Q", f.read(8))[0]
        n = nx * ny * nz
        out = {"nx": nx, "ny": ny, "nz": nz, "step": step}
        for name in ("u", "v", "w", "speed", "rho", "pressure"):
            out[name] = np.fromfile(f, dtype="<f4", count=n).reshape((nz, ny, nx))
        out["solid"] = np.fromfile(f, dtype=np.uint8, count=n).reshape((nz, ny, nx))
    return out


def ports():
    out = [("Center", 0.0, 0.0)]
    for name, r, n in (
        ("Ring 1", 0.020, 8),
        ("Ring 2", 0.036, 16),
        ("Ring 3", 0.050, 24),
    ):
        for k in range(n):
            th = 2.0 * math.pi * k / n
            out.append((name, r * math.cos(th), r * math.sin(th)))
    return out


def plane_stats(snap, ix, ny, nz, dx, dy, dz, top_z):
    """Area-weighted static pressure and axial flux at solver x index ix."""
    fluid = snap["solid"][:, :, ix] == 0
    if not np.any(fluid):
        return None
    p = snap["pressure"][:, :, ix][fluid].astype(np.float64)
    u = snap["u"][:, :, ix][fluid].astype(np.float64)
    w = snap["w"][:, :, ix][fluid].astype(np.float64)
    v = snap["v"][:, :, ix][fluid].astype(np.float64)
    cell_area = dy * dz
    p_scale = RHO * U_SCALE * U_SCALE
    q = RHO * (u * U_SCALE) * cell_area
    return {
        "ix": int(ix),
        "fluid_cells": int(np.sum(fluid)),
        "p_mean_pa": float(np.mean(p) * p_scale),
        "p_area_weighted_pa": float(np.sum(p) / len(p) * p_scale),
        "m_dot_kg_s": float(np.sum(q)),
        "u_mean_phys_m_s": float(np.mean(u) * U_SCALE),
        "speed_mean_phys_m_s": float(np.mean(np.sqrt(u * u + v * v + w * w)) * U_SCALE),
    }


def analyze(run_dir: Path, variant: str, meta_override=None):
    spec = VARIANTS[variant]
    snap = read_snapshot(run_dir / "snapshot_3d.bin")
    meta = (
        json.loads((run_dir / "meta.json").read_text())
        if (run_dir / "meta.json").exists()
        else {}
    )
    nx, ny, nz = snap["nx"], snap["ny"], snap["nz"]
    lx = spec["top_z"] + 0.025
    ly = lz = 0.124
    dx, dy, dz = lx / nx, ly / ny, lz / nz
    cell_area = dy * dz
    p_scale = RHO * U_SCALE * U_SCALE

    ix_in = 2
    ix_out = nx - 3

    def ix_for_xs(xs):
        return int(round(xs / dx - 0.5))

    # Physical x_s (m) measured from inlet top plane z_cad=top_z.
    xs_plenum = 0.080  # midway between faceplate top and baffle bottom
    xs_baffle_up = 0.062  # plane above baffle top (both plate variants)
    stats_in = plane_stats(snap, ix_in, ny, nz, dx, dy, dz, spec["top_z"])
    stats_out = plane_stats(snap, ix_out, ny, nz, dx, dy, dz, spec["top_z"])
    stats_plenum = plane_stats(
        snap, ix_for_xs(xs_plenum), ny, nz, dx, dy, dz, spec["top_z"]
    )
    stats_baffle_up = plane_stats(
        snap, ix_for_xs(xs_baffle_up), ny, nz, dx, dy, dz, spec["top_z"]
    )
    # Downstream chamber plane 5 mm below faceplate bottom (for orifice-only Cd).
    xs_down = spec["top_z"] + 0.005
    stats_down = plane_stats(
        snap, ix_for_xs(xs_down), ny, nz, dx, dy, dz, spec["top_z"]
    )

    p_in = stats_in["p_mean_pa"]
    p_out = stats_out["p_mean_pa"]
    p_plenum = stats_plenum["p_mean_pa"]
    p_baffle_up = stats_baffle_up["p_mean_pa"]
    p_down = stats_down["p_mean_pa"]
    dp_total = p_in - p_out
    dp_orif = p_plenum - p_down

    m_in = stats_in["m_dot_kg_s"]
    m_out = stats_out["m_dot_kg_s"]

    # Orifice port fluxes at plate mid-plane.
    z_mid = spec["thickness"] * 0.5
    xs_mid = spec["top_z"] - z_mid
    ix_mid = ix_for_xs(xs_mid)
    fluid_mid = snap["solid"][:, :, ix_mid] == 0
    u_mid = snap["u"][:, :, ix_mid].astype(np.float64) * U_SCALE
    y_coords = (np.arange(ny) + 0.5) * dy
    z_coords = (np.arange(nz) + 0.5) * dz
    zz, yy = np.meshgrid(z_coords, y_coords, indexing="ij")
    search_r = 0.0030
    port_flows = []
    for ring, xc, yc in ports():
        ys = yc + 0.062
        zs = xc + 0.062
        mask = fluid_mid & (((yy - ys) ** 2 + (zz - zs) ** 2) <= search_r**2)
        m_port = float(np.sum(u_mid[mask]) * RHO * cell_area)
        port_flows.append(
            {
                "ring": ring,
                "x_mm": xc * 1000.0,
                "y_mm": yc * 1000.0,
                "m_dot_kg_s": m_port,
                "fluid_cells": int(np.sum(mask)),
                "v_exit_m_s": m_port / (RHO * math.pi * (spec["orifice_d"] * 0.5) ** 2),
            }
        )
    m_ports = np.array([p["m_dot_kg_s"] for p in port_flows])
    m_mean = float(np.mean(m_ports))
    m_sum = float(np.sum(m_ports))
    mald = np.abs(m_ports - m_mean) / max(m_mean, 1e-15)
    rms_pct = float(
        np.sqrt(np.mean(((m_ports - m_mean) / max(m_mean, 1e-15)) ** 2)) * 100.0
    )
    max_pct = float(np.max(mald) * 100.0)
    ring_stats = {}
    for rname in ("Center", "Ring 1", "Ring 2", "Ring 3"):
        vals = [p["m_dot_kg_s"] for p in port_flows if p["ring"] == rname]
        ring_stats[rname] = {
            "count": len(vals),
            "mean_kg_s": float(np.mean(vals)),
            "min_kg_s": float(np.min(vals)),
            "max_kg_s": float(np.max(vals)),
            "norm_pct": float(np.mean(vals) / max(m_mean, 1e-15) * 100.0),
        }

    a_orif_total = 49 * math.pi * (spec["orifice_d"] * 0.5) ** 2
    cd_overall = m_in / (
        a_orif_total * math.sqrt(max(2.0 * RHO * max(dp_total, 1.0), 1.0))
    )
    cd_orifice = m_in / (
        a_orif_total * math.sqrt(max(2.0 * RHO * max(dp_orif, 1.0), 1.0))
    )
    v_mean_orif = m_mean / (RHO * math.pi * (spec["orifice_d"] * 0.5) ** 2)
    re_orif = RHO * v_mean_orif * spec["orifice_d"] / MU
    re_inlet = RHO * stats_in["u_mean_phys_m_s"] * 0.032 / MU

    if spec["baffled"]:
        dp_inlet_dome = p_in - p_baffle_up
        dp_baffle = p_baffle_up - p_plenum
        dp_orifice_component = p_plenum - p_out
    else:
        dp_inlet_dome = p_in - p_plenum
        dp_baffle = 0.0
        dp_orifice_component = p_plenum - p_out

    def pct(x):
        return float(x / max(dp_total, 1e-9) * 100.0)

    summary = {
        "run_dir": str(run_dir),
        "variant": variant,
        "grid": {
            "nx": nx,
            "ny": ny,
            "nz": nz,
            "dx_mm": dx * 1000.0,
            "dy_mm": dy * 1000.0,
            "dz_mm": dz * 1000.0,
        },
        "step": int(snap["step"]),
        "meta": meta,
        "u_scale_m_s_per_lat": U_SCALE,
        "planes": {
            "inlet": stats_in,
            "outlet": stats_out,
            "baffle_upstream": stats_baffle_up,
            "plenum_between_baffle_faceplate": stats_plenum,
            "downstream_5mm": stats_down,
        },
        "dp_total_pa": float(dp_total),
        "dp_total_mpa": float(dp_total / 1e6),
        "dp_orifice_pa": float(dp_orif),
        "dp_orifice_mpa": float(dp_orif / 1e6),
        "mass_flow_in_kg_s": float(m_in),
        "mass_flow_out_kg_s": float(m_out),
        "mass_flow_ports_kg_s": float(m_sum),
        "mass_err_in_out_pct": float(abs(m_out - m_in) / max(abs(m_in), 1e-12) * 100.0),
        "mass_err_in_ports_pct": float(
            abs(m_sum - m_in) / max(abs(m_in), 1e-12) * 100.0
        ),
        "cd_overall": float(cd_overall),
        "cd_orifice": float(cd_orifice),
        "reynolds_orifice": float(re_orif),
        "reynolds_inlet": float(re_inlet),
        "v_orifice_mean_m_s": float(v_mean_orif),
        "maldistribution": {
            "mean_kg_s": m_mean,
            "rms_pct": rms_pct,
            "max_pct": max_pct,
            "max_min_ratio": float(np.max(m_ports) / max(np.min(m_ports), 1e-15)),
            "ring_stats": ring_stats,
            "port_flows": port_flows,
        },
        "loss_breakdown": {
            "inlet_dome_pa": float(dp_inlet_dome),
            "baffle_pa": float(dp_baffle),
            "orifices_pa": float(dp_orifice_component),
            "inlet_dome_pct": pct(dp_inlet_dome),
            "baffle_pct": pct(dp_baffle),
            "orifices_pct": pct(dp_orifice_component),
        },
    }
    return summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", required=True)
    ap.add_argument("--variant", required=True, choices=sorted(VARIANTS))
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    summary = analyze(Path(args.run_dir), args.variant)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(summary, indent=2) + "\n")
    m = summary["maldistribution"]
    print(
        f"{args.variant} step={summary['step']} dp={summary['dp_total_mpa']:.4f} MPa "
        f"m={summary['mass_flow_in_kg_s']:.4f} kg/s Cd={summary['cd_overall']:.4f} "
        f"Cd_orif={summary['cd_orifice']:.4f} rms={m['rms_pct']:.2f}% max={m['max_pct']:.2f}% "
        f"mass_err(in-out)={summary['mass_err_in_out_pct']:.2f}% "
        f"mass_err(in-ports)={summary['mass_err_in_ports_pct']:.2f}%"
    )


if __name__ == "__main__":
    main()
