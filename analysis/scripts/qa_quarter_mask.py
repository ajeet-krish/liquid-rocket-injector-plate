#!/usr/bin/env python3
"""Verify zero fluid leak cells across interior baffle slices of a quarter snapshot."""

import argparse
import json
import math
import struct
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
VARIANTS = {
    "baffled_baseline": {"top_z": 0.102, "baffle_z": (0.030, 0.035)},
    "baffled_thick_plate": {"top_z": 0.106, "baffle_z": (0.034, 0.039)},
}


def read_solid_shape(path):
    with open(path, "rb") as f:
        magic = f.read(4)
        if magic != b"V3D1":
            raise ValueError(f"unexpected magic {magic!r}")
        nx, ny, nz = struct.unpack("<3I", f.read(12))
        f.seek(4 + 12 + 8 + 6 * 4 * nx * ny * nz)
        solid = np.fromfile(f, dtype=np.uint8, count=nx * ny * nz)
    return solid.reshape((nz, ny, nx))


def check(
    run_dir: Path,
    variant: str,
    ly: float = 0.062,
    lz: float = None,
    snapshot: str = "snapshot_3d.bin",
):
    if lz is None:
        lz = ly
    spec = VARIANTS[variant]
    snap_path = Path(run_dir) / snapshot
    if not snap_path.exists() and snapshot == "snapshot_3d.bin":
        alt = Path(run_dir) / "snapshot_avg_3d.bin"
        if alt.exists():
            snap_path = alt
    solid = read_solid_shape(snap_path)
    nz, ny, nx = solid.shape
    _ = nz
    lx = spec["top_z"] + 0.025
    dx, dy, dz = lx / nx, ly / ny, lz / nz
    z_coords = (np.arange(nz) + 0.5) * dz
    y_coords = (np.arange(ny) + 0.5) * dy
    zz, yy = np.meshgrid(z_coords, y_coords, indexing="ij")
    # 12 windows evenly spaced around full circle, first at 15 deg; quarter has
    # 3 full windows at 15, 45, 75 deg, all inside x >= 0, y >= 0.
    allowed = np.zeros((nz, ny), dtype=bool)
    r_win = 0.008
    r_pos = 0.038
    for ang_deg in (15.0, 45.0, 75.0):
        a = math.radians(ang_deg)
        xc = r_pos * math.cos(a)
        yc = r_pos * math.sin(a)
        allowed |= ((zz - xc) ** 2 + (yy - yc) ** 2) <= r_win**2
    zb0, zb1 = spec["baffle_z"]
    margin = 0.0005
    slices = {}
    for ix in range(nx):
        zcad = spec["top_z"] - (ix + 0.5) * dx
        if not (zb0 + margin < zcad < zb1 - margin):
            continue
        fluid = solid[:, :, ix] == 0
        leak = fluid & ~allowed
        slices[str(ix)] = {
            "z_cad_mm": zcad * 1000.0,
            "window_cells": int(np.sum(fluid & allowed)),
            "leak_cells": int(np.sum(leak)),
            "leak_positions_mm": [
                [float(z * 1000.0), float(y * 1000.0)]
                for z, y in zip(zz[leak], yy[leak])
            ][:10],
        }
    return {
        "run_dir": str(run_dir),
        "variant": variant,
        "snapshot": snap_path.name,
        "grid": {
            "nx": nx,
            "ny": ny,
            "nz": nz,
            "dx_mm": dx * 1000.0,
            "dy_mm": dy * 1000.0,
            "dz_mm": dz * 1000.0,
        },
        "slices": slices,
        "max_leak_cells": max((s["leak_cells"] for s in slices.values()), default=None),
        "zero_leak": all(s["leak_cells"] == 0 for s in slices.values())
        if slices
        else False,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", required=True)
    ap.add_argument("--variant", required=True, choices=sorted(VARIANTS))
    ap.add_argument("--ly", type=float, default=0.062)
    ap.add_argument("--lz", type=float, default=None)
    ap.add_argument("--snapshot", default="snapshot_3d.bin")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    qa = check(Path(args.run_dir), args.variant, args.ly, args.lz, args.snapshot)
    print(json.dumps(qa, indent=2))
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(json.dumps(qa, indent=2) + "\n")


if __name__ == "__main__":
    main()
