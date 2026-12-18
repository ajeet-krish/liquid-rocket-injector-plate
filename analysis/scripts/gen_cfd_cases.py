#!/usr/bin/env python3
"""Generate AK-Vortex 3D LBM case JSON files for the injector CFD matrix."""

import argparse
import json
import math
from pathlib import Path
from typing import Optional

ROOT = Path(__file__).resolve().parents[2]

VARIANTS = {
    "unbaffled_baseline": {
        "stl": "exports/injector_unbaffled_fluid.stl",
        "top_z": 0.102,
        "thickness": 0.014,
        "orifice_d": 0.0028,
        "baffle_z": None,
    },
    "baffled_baseline": {
        "stl": "exports/injector_baffled_baseline_fluid.stl",
        "top_z": 0.102,
        "thickness": 0.014,
        "orifice_d": 0.0028,
        "baffle_z": (0.030, 0.035),
    },
    "unbaffled_thick_plate": {
        "stl": "exports/injector_unbaffled_thick_plate_fluid.stl",
        "top_z": 0.106,
        "thickness": 0.018,
        "orifice_d": 0.0032,
        "baffle_z": None,
    },
    "baffled_thick_plate": {
        "stl": "exports/injector_baffled_thick_plate_fluid.stl",
        "top_z": 0.106,
        "thickness": 0.018,
        "orifice_d": 0.0032,
        "baffle_z": (0.034, 0.039),
    },
}

# Lattice-to-physical inlet velocity scale (m/s per lattice unit) used consistently
# for every run. Calibrated from the reference 0.02 lattice inlet speed and
# the former 5.6 m/s flow-bench reference point.
U_SCALE = 5.6 / 0.02


def grid_for(variant: str, level: str, dx_target: Optional[float] = None):
    spec = VARIANTS[variant]
    lx = spec["top_z"] + 0.025  # STL spans z = -25 mm to top_z
    ly = lz = 0.124
    if level == "256":
        nx, ny, nz = 256, 248, 248
        if variant.endswith("thick_plate"):
            # Same ~0.496 mm dx as baseline, lx = 0.131 m.
            nx = round(lx / (0.127 / 256))
        return nx, ny, nz, lx, ly, lz
    if level == "384":
        nx = round(lx / (0.127 / 384))
        ny = nz = 376
        return nx, ny, nz, lx, ly, lz
    if level == "192":
        nx = round(lx / (0.127 / 192))
        ny = nz = 186
        return nx, ny, nz, lx, ly, lz
    if level == "64":
        return 64, 64, 64, lx, ly, lz
    if level == "128":
        nx = round(lx / (0.127 / 128))
        ny = nz = 124
        return nx, ny, nz, lx, ly, lz
    raise ValueError(level)


def make_case(
    variant: str, level: str, u_lat: float = 0.02, case_id: Optional[str] = None
):
    spec = VARIANTS[variant]
    nx, ny, nz, lx, ly, lz = grid_for(variant, level)
    case_id = case_id or f"inj_{variant}_{level}_u{u_lat:.5f}"
    return {
        "id": case_id,
        "name": f"3D Liquid Rocket Injector ({variant}, {level} grid)",
        "dimension": "D3",
        "backend": "GpuLbm",
        "grid": {"nx": nx, "ny": ny, "nz": nz, "lx": lx, "ly": ly, "lz": lz},
        "fluid": {
            "reynolds": 60000.0,
            "mach": 0.03,
            "gamma": 1.4,
            "t_ref": 293.15,
            "u_inflow": u_lat,
        },
        "geometry": [
            {
                "id": f"geo-{variant}",
                "name": f"Injector Fluid Domain ({variant})",
                "visible": True,
                "kind": {
                    "MeshFile": {
                        "path": spec["stl"],
                        "format": "Stl",
                        "invert_mask": True,
                        "scale": 0.001,
                        "rotate_z_to_x": True,
                        "offset": [spec["top_z"], 0.062, 0.062],
                    }
                },
            }
        ],
        "boundaries": [
            {
                "id": "bc-inlet",
                "name": "Inlet Bore",
                "target_patch": "west",
                "kind": {"VelocityInlet": {"velocity": [u_lat, 0.0, 0.0]}},
            },
            {
                "id": "bc-outlet",
                "name": "Chamber Outlet",
                "target_patch": "east",
                "kind": {"PressureOutlet": {"p_gauge": 0.0}},
            },
        ],
        "wall_treatment": "NoSlip",
        "inlet_profile": "Uniform",
        "ref_length": 0.032,
        "internal_flow": False,
        "initial_rest": False,
        "omega_max": 1.90,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", required=True, choices=sorted(VARIANTS))
    ap.add_argument("--level", default="256", choices=["64", "128", "192", "256", "384"])
    ap.add_argument("--u-lat", type=float, default=0.02)
    ap.add_argument("--case-id", default=None)
    ap.add_argument("--out-dir", default=str(ROOT / "analysis/cfd/cases"))
    args = ap.parse_args()
    case = make_case(args.variant, args.level, args.u_lat, args.case_id)
    out = Path(args.out_dir) / f"{case['id']}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(case, indent=2) + "\n")
    print(out)


if __name__ == "__main__":
    main()
