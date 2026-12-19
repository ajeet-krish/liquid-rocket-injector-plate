#!/usr/bin/env python3
"""Generate dx = 0.40 mm quarter-sector TRT production cases for the injector.

Grid target: 155 x 155 lateral cells on ly = lz = 0.062 m (60 mm quarter
fluid plus 2 mm outer solid padding, matching the full-domain 124 mm box),
with dx ~= 0.40 mm axially: 318 cells for the 14 mm baseline plate and 328
cells for the 18 mm thick plate (lx = top_z + 0.025 m). This gives about
7.64M cells baseline and 7.88M cells thick plate, 7.0 cells across the
2.8 mm baseline orifices and 8.0 cells across the 3.2 mm thick-plate
orifices.

The inlet lattice velocities are chosen to hit a nominal total delta-P
after scaling by the measured 1.0 MPa point (u ~= sqrt(delta-P)).
"""

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "analysis/cfd/quarter_cases_dx040"
OUT.mkdir(parents=True, exist_ok=True)
STL_DIR = "analysis/cfd/quarter_stl"

VARIANTS = {
    "unbaffled_baseline": {"top_z": 0.102, "plate": 0.014, "orifice_d": 0.0028},
    "baffled_baseline": {"top_z": 0.102, "plate": 0.014, "orifice_d": 0.0028},
    "unbaffled_thick_plate": {"top_z": 0.106, "plate": 0.018, "orifice_d": 0.0032},
    "baffled_thick_plate": {"top_z": 0.106, "plate": 0.018, "orifice_d": 0.0032},
}

DX_TARGET = 0.0004
LATERAL = 0.062


def grid_for(variant):
    top = VARIANTS[variant]["top_z"]
    lx = top + 0.025
    ny = nz = round(LATERAL / DX_TARGET)
    dy = dz = LATERAL / ny
    nx = round(lx / DX_TARGET)
    dx = lx / nx
    return (
        {"nx": nx, "ny": ny, "nz": nz, "lx": lx, "ly": LATERAL, "lz": LATERAL},
        dx,
        dy,
        dz,
    )


def make_case(variant, target_kpa, u_inflow, suffix=None, steps=20000, omega_max=1.995):
    if variant not in VARIANTS:
        raise ValueError(f"unknown variant {variant}")
    grid, dx, dy, dz = grid_for(variant)
    tag = f"quarter_dx040_{variant}_dp{target_kpa}"
    if suffix:
        tag += f"_{suffix}"
    tag += f"_u{u_inflow:.6f}"
    cid = tag
    case = {
        "id": cid,
        "name": f"Quarter-sector manifold {variant} dx0.40 dp{target_kpa}kPa",
        "dimension": "D3",
        "backend": "GpuLbm",
        "grid": grid,
        "fluid": {
            "reynolds": 60000.0,
            "mach": 0.03,
            "gamma": 1.4,
            "t_ref": 293.15,
            "u_inflow": u_inflow,
        },
        "geometry": [
            {
                "id": f"geo-{cid}",
                "name": "Quarter fluid domain",
                "visible": True,
                "kind": {
                    "MeshFile": {
                        "path": f"{STL_DIR}/quarter_{variant}_fluid.stl",
                        "format": "Stl",
                        "invert_mask": True,
                        "scale": 0.001,
                        "rotate_z_to_x": True,
                        "offset": [VARIANTS[variant]["top_z"], 0.0, 0.0],
                    }
                },
            },
        ],
        "boundaries": [
            {
                "id": "bc-inlet",
                "name": "Inlet",
                "target_patch": "west",
                "kind": {"VelocityInlet": {"velocity": [u_inflow, 0.0, 0.0]}},
            },
            {
                "id": "bc-outlet",
                "name": "Outlet",
                "target_patch": "east",
                "kind": {"PressureOutlet": {"p_gauge": 0.0}},
            },
        ],
        "wall_treatment": "NoSlip",
        "inlet_profile": "Uniform",
        "internal_flow": True,
        "initial_rest": True,
        "quarter_symmetry": True,
        "min_tau": 0.505,
        "omega_max": omega_max,
        "trt": True,
        "disable_les": False,
    }
    out = OUT / f"{cid}.json"
    out.write_text(json.dumps(case, indent=2) + "\n")
    print(
        f"{out} grid={grid['nx']}x{grid['ny']}x{grid['nz']} "
        f"dx={dx * 1000:.4f}mm dy={dy * 1000:.4f}mm cells={grid['nx'] * grid['ny'] * grid['nz']}"
    )
    return out, case


# Initial guesses for the 1.0 MPa point. These are refined from short probes
# or from the measured 1.0 MPa run and then the sub/super points are scaled
# by sqrt(target / measured_dp).
DEFAULT_U1000 = {
    "unbaffled_baseline": 0.0300,
    "baffled_baseline": 0.0300,
    "unbaffled_thick_plate": 0.0340,
    "baffled_thick_plate": 0.0340,
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", choices=sorted(VARIANTS), required=True)
    ap.add_argument("--target-kpa", type=int, default=1000)
    ap.add_argument("--u", type=float, default=None)
    ap.add_argument("--u-ref", type=float, default=None, help="1.0 MPa u reference")
    ap.add_argument("--suffix", default=None)
    ap.add_argument("--omega-max", type=float, default=1.995)
    args = ap.parse_args()
    if args.u is not None:
        u = args.u
    else:
        u_ref = args.u_ref if args.u_ref is not None else DEFAULT_U1000[args.variant]
        u = u_ref * (args.target_kpa / 1000.0) ** 0.5
    make_case(args.variant, args.target_kpa, u, args.suffix, omega_max=args.omega_max)


if __name__ == "__main__":
    main()
