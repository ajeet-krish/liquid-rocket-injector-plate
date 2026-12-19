#!/usr/bin/env python3
"""Refresh the two operating CrucibleFEA cases with converged baffle delta-P.

Runs the global operating solve and the local groove operating submodel for
both baseline and thick plate, then updates metrics.json and the operating
entries of analysis/results/fea_summary.json. Proof cases are never touched.
"""

import argparse
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FEA = ROOT / "analysis/fea"
RESULTS = ROOT / "analysis/results"


def run(cmd, log_path):
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with open(log_path, "w") as lf:
        p = subprocess.run(cmd, cwd=str(ROOT), stdout=lf, stderr=subprocess.STDOUT)
    if p.returncode != 0:
        raise RuntimeError(
            f"command failed ({p.returncode}): {' '.join(map(str, cmd))}"
        )


def extract_summary(variant, metrics):
    g = metrics["global"]
    l = metrics.get("local_groove", {})

    def peak_sf(d):
        return d.get("safety_factor") if d else None

    global_peaks = [
        g["peak_overall"],
        g["peak_faceplate_inner_plate"],
        g["peak_dome_r4_root_fillet"],
        g["peak_baffle"],
        g["peak_adapter"],
    ]
    global_sfs = [
        p["safety_factor"] for p in global_peaks if p and p.get("safety_factor")
    ]
    global_min_sf = min(global_sfs) if global_sfs else None
    local_upper = l.get("peak_upper_gland_fillet", {})
    local_lower = l.get("peak_lower_gland_fillet", {})
    sfs = [x for x in [global_min_sf, peak_sf(local_upper), peak_sf(local_lower)] if x]
    return {
        "center_deflection_mm": g["center_deflection"]["mid_surface_center_uz_mm"],
        "peak_overall_mpa": g["peak_overall"]["max_von_mises_mpa"],
        "peak_faceplate_inner_mpa": g["peak_faceplate_inner_plate"][
            "max_von_mises_mpa"
        ],
        "peak_dome_r4_fillet_mpa": g["peak_dome_r4_root_fillet"]["max_von_mises_mpa"],
        "peak_adapter_mpa": g["peak_adapter"]["max_von_mises_mpa"],
        "peak_baffle_mpa": g["peak_baffle"]["max_von_mises_mpa"],
        "local_upper_gland_fillet_mpa": local_upper.get("max_von_mises_mpa"),
        "local_lower_gland_fillet_mpa": local_lower.get("max_von_mises_mpa"),
        "global_min_safety_factor": global_min_sf,
        "min_safety_factor_incl_local_fillets": min(sfs) if sfs else None,
        "flange_upper_separation_mm": g["flange_upper_gland_r66"]["separation_mm"],
        "flange_upper_tilt_ptp_mm": g["flange_upper_gland_r66"]["tilt_ptp_mm"],
        "flange_lower_separation_mm": g["flange_lower_gland_r66"]["separation_mm"],
        "flange_lower_tilt_ptp_mm": g["flange_lower_gland_r66"]["tilt_ptp_mm"],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--baseline-dp-pa", type=float, required=True)
    ap.add_argument("--thick-dp-pa", type=float, required=True)
    args = ap.parse_args()
    dps = {"baseline": args.baseline_dp_pa, "thick_plate": args.thick_dp_pa}
    feasum_path = RESULTS / "fea_summary.json"
    feasum = json.loads(feasum_path.read_text()) if feasum_path.exists() else {}
    for variant, dp in dps.items():
        mesh = FEA / "meshes" / variant
        run_dir = FEA / "runs" / f"{variant}_operating"
        groove_dir = FEA / "runs" / f"{variant}_operating_groove"
        local_mesh = FEA / "meshes" / f"{variant}_groove_local"
        run_dir.mkdir(parents=True, exist_ok=True)
        groove_dir.mkdir(parents=True, exist_ok=True)
        print(f"global operating {variant} baffle_dp_pa={dp:.1f}", flush=True)
        run(
            [
                str(FEA / "injector_fea"),
                str(mesh),
                "operating",
                f"{dp:.1f}",
                str(run_dir),
            ],
            run_dir / "run.log",
        )
        print(f"local groove operating {variant}", flush=True)
        run(
            [
                str(FEA / "local_fea"),
                str(local_mesh),
                str(mesh),
                str(run_dir),
                "operating",
                str(groove_dir),
            ],
            groove_dir / "run.log",
        )
        run(
            [
                "python3",
                str(FEA / "postprocess_fea.py"),
                "--variant",
                variant,
                "--load-case",
                "operating",
            ],
            run_dir / "postprocess.log",
        )
        metrics = json.loads((run_dir / "metrics.json").read_text())
        entry = extract_summary(variant, metrics)
        feasum.setdefault(variant, {})["operating"] = entry
    feasum_path.write_text(json.dumps(feasum, indent=2) + "\n")
    print("wrote", feasum_path)


if __name__ == "__main__":
    main()
