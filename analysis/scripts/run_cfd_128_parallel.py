#!/usr/bin/env python3
"""Run all 16 128-grid CFD cases with 10k steps, 4 variant workers in parallel."""
import json, math, subprocess, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VORTEX = Path("/Users/ajeet/Projects/aerodynamics/AK-Vortex/target/release/vortex")
CASES = ROOT / "analysis/cfd/cases"
RUNS = ROOT / "analysis/cfd/runs"
POST = ROOT / "analysis/scripts/postprocess_cfd.py"
GEN = ROOT / "analysis/scripts/gen_cfd_cases.py"
STEPS = 10000
LEVEL = "128"
TARGETS = [200, 500, 1000, 1500]
U1000 = {
    "baffled_baseline": 0.01707,
    "unbaffled_baseline": 0.01637,
    "baffled_thick_plate": 0.01985,
    "unbaffled_thick_plate": 0.01904,
}

def case_id(v, t): return f"prod_{v}_{LEVEL}_dp{t}"
def run_dir(v, t): return RUNS / case_id(v, t)

def summarize(v, t):
    rd = run_dir(v, t)
    out = rd / "summary.json"
    if not out.exists():
        subprocess.run(["python3", str(POST), "--run-dir", str(rd), "--variant", v, "--out", str(out)], check=True)
    return json.loads(out.read_text())

def run_one(v, t, u):
    cid = case_id(v, t)
    rd = run_dir(v, t)
    if (rd / "meta.json").exists():
        md = json.loads((rd / "meta.json").read_text())
        if not md.get("diverged", False):
            print(f"[skip] {cid}", flush=True)
            return summarize(v, t)
    subprocess.run(["python3", str(GEN), "--variant", v, "--level", LEVEL, "--u-lat", f"{u:.6f}", "--case-id", cid, "--out-dir", str(CASES)], check=True, stdout=subprocess.DEVNULL)
    case_path = CASES / f"{cid}.json"
    for omega in (1.90, 1.85, 1.80):
        case = json.loads(case_path.read_text()); case["omega_max"] = omega
        case_path.write_text(json.dumps(case, indent=2) + "\n")
        rd.mkdir(parents=True, exist_ok=True)
        print(f"[run ] {cid} u={u:.5f} omega={omega}", flush=True)
        with open(rd / "run.log", "w") as lf:
            subprocess.run([str(VORTEX), "run", str(case_path), "--steps", str(STEPS), "--gpu", "--out", str(rd)], cwd=str(ROOT), stdout=lf, stderr=subprocess.STDOUT, check=True)
        md = json.loads((rd / "meta.json").read_text())
        if not md.get("diverged", False):
            print(f"[done] {cid}", flush=True)
            return summarize(v, t)
        print(f"[fail] {cid} diverged omega={omega}", flush=True)
    raise RuntimeError(f"diverged {cid}")

def worker(v):
    u1000 = U1000[v]
    s = run_one(v, 1000, u1000)
    dp = s["dp_total_mpa"]
    corr = math.sqrt(1.0 / max(dp, 1e-6))
    print(f"[cal ] {v} dp1000={dp:.4f} corr={corr:.3f}", flush=True)
    for t in TARGETS:
        if t == 1000: continue
        u = u1000 * corr * math.sqrt(t / 1000.0)
        run_one(v, t, u)
    return v

def main():
    with ThreadPoolExecutor(max_workers=4) as ex:
        for r in ex.map(worker, list(U1000.keys())):
            print("[worker done]", r, flush=True)
    print("CFD128_DONE", flush=True)

if __name__ == "__main__":
    main()
