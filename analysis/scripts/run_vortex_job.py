#!/usr/bin/env python3
"""Run one vortex-cfd case through the approved CLI workflow.

Sequence: inspect -> validate -> plan -> run --approve <plan_hash>.
Writes stdout JSON from inspect/validate/plan/run into the run directory and
returns the CLI exit code.
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path("/Users/ajeet/Projects/CAD/liquid-rocket-injector-plate")
VORTEX = Path("/Users/ajeet/Projects/aerodynamics/vortex-cfd/target/release/vortex")


def call(args, cwd=ROOT, check=True):
    p = subprocess.run(args, cwd=str(cwd), text=True, capture_output=True)
    if check and p.returncode not in (0,):
        sys.stderr.write(
            f"command failed ({p.returncode}): {' '.join(map(str, args))}\n"
        )
        sys.stderr.write(p.stdout + "\n" + p.stderr + "\n")
        raise SystemExit(p.returncode)
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--case", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--steps", type=int, required=True)
    ap.add_argument("--avg-from", type=int, required=True)
    ap.add_argument("--max-mem", default="3G")
    ap.add_argument("--backend", default="gpu")
    ap.add_argument("--timeout-secs", type=int, default=None)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    case = str(Path(args.case).resolve())
    out = Path(args.out)
    if not out.is_absolute():
        out = (ROOT / out).resolve()
    out.mkdir(parents=True, exist_ok=True)

    insp = call([str(VORTEX), "inspect", case, "--json"])
    (out / "inspect.json").write_text(insp.stdout.strip() + "\n")
    val = call([str(VORTEX), "validate", case, "--json"])
    (out / "validate.json").write_text(val.stdout.strip() + "\n")
    v = json.loads(val.stdout)
    if not v.get("valid", False):
        print(val.stdout)
        raise SystemExit(2)

    common = [
        "--steps",
        str(args.steps),
        "--avg-from",
        str(args.avg_from),
        "--out",
        str(out),
        "--max-mem",
        args.max_mem,
    ]
    if args.backend == "gpu":
        common.append("--gpu")
    elif args.backend == "cpu":
        common.append("--cpu")
    else:
        common += ["--backend", args.backend]
    if args.timeout_secs is not None:
        common += ["--timeout-secs", str(args.timeout_secs)]

    plan = call([str(VORTEX), "plan", case, *common, "--json"])
    (out / "plan.json").write_text(plan.stdout.strip() + "\n")
    pr = json.loads(plan.stdout)
    if pr.get("verdict") != "fits":
        print(plan.stdout)
        raise SystemExit(plan.returncode or 4)
    plan_hash = pr["plan_hash"]
    print(
        f"plan ok {pr['case_id']} grid={pr['grid']} cells={pr['cells']} "
        f"steps={args.steps} avg_from={args.avg_from} hash={plan_hash}",
        flush=True,
    )

    run_args = [str(VORTEX), "run", case, "--approve", plan_hash, *common, "--json"]
    if args.force:
        run_args.append("--force")
    p = subprocess.run(run_args, cwd=str(ROOT), text=True, capture_output=True)
    (out / "run_stdout.json").write_text(p.stdout)
    (out / "run_stderr.txt").write_text(p.stderr)
    print(p.stdout.strip(), flush=True)
    if p.returncode != 0:
        print(p.stderr, file=sys.stderr)
    raise SystemExit(p.returncode)


if __name__ == "__main__":
    main()
