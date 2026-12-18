#!/usr/bin/env python3
"""Sequentially run the remaining 256-grid CFD production matrix (10k steps each)."""

import json
import math
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VORTEX = Path("/Users/ajeet/Projects/aerodynamics/AK-Vortex/target/release/vortex")
CASES = ROOT / "analysis/cfd/cases"
RUNS = ROOT / "analysis/cfd/runs"
POST = ROOT / "analysis/scripts/postprocess_cfd.py"
GEN = ROOT / "analysis/scripts/gen_cfd_cases.py"
STEPS = 10000

# estimated lattice inlet velocity for a 1.0 MPa total delta-P point
U1000_EST = {
    "baffled_baseline": 0.02325,
    "unbaffled_baseline": 0.02229,
    "baffled_thick_plate": 0.02704,
    "unbaffled_thick_plate": 0.02593,
}
TARGETS = [200, 500, 1000, 1500]


def run_dir(variant, target):
    return RUNS / f"prod_{variant}_dp{target}"


def case_id(variant, target):
    return f"prod_{variant}_dp{target}"


def ensure_case(variant, target, u_lat):
    cid = case_id(variant, target)
    p = CASES / f"{cid}.json"
    subprocess.run(
        [
            "python3",
            str(GEN),
            "--variant",
            variant,
            "--level",
            "256",
            "--u-lat",
            f"{u_lat:.6f}",
            "--case-id",
            cid,
            "--out-dir",
            str(CASES),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
    )
    return p


def summarize(variant, target):
    rd = run_dir(variant, target)
    out = rd / "summary.json"
    if not out.exists():
        subprocess.run(
            [
                "python3",
                str(POST),
                "--run-dir",
                str(rd),
                "--variant",
                variant,
                "--out",
                str(out),
            ],
            check=True,
        )
    return json.loads(out.read_text())


def wait_for_run(rd: Path):
    meta = rd / "meta.json"
    t0 = time.time()
    while not meta.exists():
        time.sleep(15)
        if time.time() - t0 > 4 * 3600:
            raise RuntimeError(f"timeout waiting for {meta}")
    # let the writer settle
    time.sleep(2)


def run_case(variant, target, u_lat):
    cid = case_id(variant, target)
    rd = run_dir(variant, target)
    meta = rd / "meta.json"
    if meta.exists():
        try:
            md = json.loads(meta.read_text())
            if not md.get("diverged", False):
                print(f"[skip] {cid} already has valid meta", flush=True)
                return summarize(variant, target)
            print(f"[redo] {cid} previous run diverged", flush=True)
        except Exception:
            print(f"[redo] {cid} invalid meta", flush=True)
    case_path = ensure_case(variant, target, u_lat)
    for omega in (1.90, 1.85, 1.80, 1.75):
        case = json.loads(case_path.read_text())
        case["omega_max"] = omega
        case_path.write_text(json.dumps(case, indent=2) + "\n")
        rd.mkdir(parents=True, exist_ok=True)
        log = rd / "run.log"
        print(f"[run ] {cid} u_lat={u_lat:.6f} steps={STEPS} omega_max={omega}", flush=True)
        with open(log, "w") as lf:
            subprocess.run(
                [str(VORTEX), "run", str(case_path), "--steps", str(STEPS),
                 "--gpu", "--out", str(rd)],
                cwd=str(ROOT), stdout=lf, stderr=subprocess.STDOUT, check=True,
            )
        if meta.exists():
            md = json.loads(meta.read_text())
            if not md.get("diverged", False):
                print(f"[done] {cid} omega_max={omega}", flush=True)
                return summarize(variant, target)
        print(f"[fail] {cid} diverged at omega_max={omega}", flush=True)
    raise RuntimeError(f"all omega_max attempts diverged for {cid}")

def main():
    for variant in [
        "baffled_baseline",
        "unbaffled_baseline",
        "baffled_thick_plate",
        "unbaffled_thick_plate",
    ]:
        u1000 = U1000_EST[variant]
        s = run_case(variant, 1000, u1000)
        dp_meas = s["dp_total_mpa"]
        print(f"[cal ] {variant} dp1000 measured={dp_meas:.4f} MPa", flush=True)
        corr = math.sqrt(1.0 / max(dp_meas, 1e-6))
        for target in TARGETS:
            if target == 1000:
                continue
            dp_t = target / 1000.0
            u = u1000 * corr * math.sqrt(dp_t)
            run_case(variant, target, u)
    print("CFD_MATRIX_DONE", flush=True)


if __name__ == "__main__":
    main()
