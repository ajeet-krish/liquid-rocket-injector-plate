#!/usr/bin/env python3
"""Run the six dx=0.40 mm quarter-sector production cases sequentially."""

import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path("/Users/ajeet/Projects/CAD/liquid-rocket-injector-plate")
OUT = ROOT / "analysis/cfd/quarter_runs"
GEN = ROOT / "analysis/scripts/gen_quarter_dx040_cases.py"
RUNNER = ROOT / "analysis/scripts/run_vortex_job.py"
STEPS = 24000
AVG_FROM = 12000

RUNS = [
    ("baffled_thick_plate", 1000, 0.0267),
    ("unbaffled_thick_plate", 1000, 0.0267),
    ("baffled_baseline", 1000, 0.0215),
    ("unbaffled_baseline", 1000, 0.0215),
    ("baffled_thick_plate", 200, 0.01215),
    ("baffled_thick_plate", 1500, 0.03327),
]


def main():
    only = set(sys.argv[1:])
    results = {}
    for variant, target, u in RUNS:
        name = f"dx040_{variant}_dp{target}"
        if only and name not in only:
            continue
        u_tag = f"{u:.6f}"
        cid = f"quarter_dx040_{variant}_dp{target}_u{u_tag}"
        gen = subprocess.run(
            [
                "python3",
                str(GEN),
                "--variant",
                variant,
                "--target-kpa",
                str(target),
                "--u",
                u_tag,
            ],
            cwd=str(ROOT),
            text=True,
            capture_output=True,
        )
        if gen.returncode != 0:
            print(f"[genfail] {name}: {gen.stdout}{gen.stderr}", flush=True)
            results[name] = "genfail"
            continue
        case = ROOT / f"analysis/cfd/quarter_cases_dx040/{cid}.json"
        rd = OUT / name
        if rd.exists():
            stamp = int(time.time())
            moved = rd.with_name(f"{name}_prev_{stamp}")
            rd.rename(moved)
            print(f"[move] {rd.name} -> {moved.name}", flush=True)
        t0 = time.time()
        print(f"[run ] {name} u={u} case={case.name}", flush=True)
        drv = OUT / f"{name}_driver.log"
        drv.parent.mkdir(parents=True, exist_ok=True)
        with open(drv, "w") as lf:
            p = subprocess.run(
                [
                    "python3",
                    str(RUNNER),
                    "--case",
                    str(case),
                    "--out",
                    str(rd),
                    "--steps",
                    str(STEPS),
                    "--avg-from",
                    str(AVG_FROM),
                    "--max-mem",
                    "3G",
                ],
                cwd=str(ROOT),
                stdout=lf,
                stderr=subprocess.STDOUT,
            )
        dt = time.time() - t0
        if p.returncode == 0:
            s = subprocess.run(
                [
                    "python3",
                    str(ROOT / "analysis/scripts/postprocess_quarter.py"),
                    "--run-dir",
                    str(rd),
                    "--variant",
                    variant,
                    "--ly",
                    "0.062",
                    "--out",
                    str(rd / "summary.json"),
                ],
                cwd=str(ROOT),
                text=True,
                capture_output=True,
            )
            print(
                f"[done] {name} {dt:.0f}s {s.stdout.strip()} {s.stderr.strip()}",
                flush=True,
            )
            results[name] = f"ok {s.stdout.strip()}"
        else:
            print(f"[fail] {name} rc={p.returncode} {dt:.0f}s", flush=True)
            results[name] = f"rc={p.returncode}"
    print("SUITE_RESULTS " + json.dumps(results), flush=True)


if __name__ == "__main__":
    main()
