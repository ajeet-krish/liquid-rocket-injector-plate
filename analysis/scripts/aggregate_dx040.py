#!/usr/bin/env python3
"""Post-process the dx = 0.40 mm production runs and evaluate hydraulic gates."""

import argparse
import json
import math
from pathlib import Path

import numpy as np

import postprocess_quarter as pq

ROOT = Path(__file__).resolve().parents[2]
RUNS = ROOT / "analysis/cfd/quarter_runs"
RESULTS = ROOT / "analysis/results"
RESULTS.mkdir(parents=True, exist_ok=True)

RUN_SPECS = [
    ("unbaffled_baseline", 1000, "dx040_unbaffled_baseline_dp1000"),
    ("baffled_baseline", 1000, "dx040_baffled_baseline_dp1000"),
    ("unbaffled_thick_plate", 1000, "dx040_unbaffled_thick_plate_dp1000"),
    ("baffled_thick_plate", 1000, "dx040_baffled_thick_plate_dp1000"),
    ("baffled_thick_plate", 200, "dx040_baffled_thick_plate_dp200"),
    ("baffled_thick_plate", 1500, "dx040_baffled_thick_plate_dp1500"),
]
OPTIONAL_SPECS = [
    ("baffled_thick_plate", 500, "dx040_baffled_thick_plate_dp500"),
]
VARIANTS = [
    "unbaffled_baseline",
    "baffled_baseline",
    "unbaffled_thick_plate",
    "baffled_thick_plate",
]
TARGETS = [200, 500, 1000, 1500]


def get_summary(run_name, variant, ly=0.062, repost=False):
    rd = RUNS / run_name
    out = rd / "summary.json"
    if repost or not out.exists():
        s = pq.summarize(rd, variant, ly=ly)
        out.write_text(json.dumps(s, indent=2) + "\n")
    else:
        s = json.loads(out.read_text())
    return s


def fmt_point(key, summary, target, native):
    return {
        "key": key,
        "variant": summary["variant"],
        "target_dp_mpa": target / 1000.0,
        "native": native,
        "dp_total_mpa": summary["dp_total_mpa"],
        "mass_flow_in_kg_s": summary["mass_flow_in_kg_s"],
        "mass_flow_out_kg_s": summary["mass_flow_out_kg_s"],
        "mass_flow_ports_kg_s": summary["mass_flow_ports_kg_s"],
        "cd_overall": summary["cd_overall"],
        "cd_orifice": summary["cd_orifice"],
        "reynolds_orifice": summary["reynolds_orifice"],
        "mass_err_in_out_pct": summary["mass_err_in_out_pct"],
        "mass_err_in_out_plane_momentum_pct": summary.get(
            "mass_err_in_out_plane_momentum_pct"
        ),
        "mass_err_in_ports_pct": summary["mass_err_in_ports_pct"],
        "rms_maldistribution_pct": summary["maldistribution"]["rms_pct"],
        "max_maldistribution_pct": summary["maldistribution"]["max_pct"],
        "loss_breakdown": summary["loss_breakdown"],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repost", action="store_true")
    ap.add_argument("--include-optional", action="store_true")
    args = ap.parse_args()

    runs = {}
    missing = []
    specs = RUN_SPECS + (OPTIONAL_SPECS if args.include_optional else [])
    for variant, target, name in specs:
        rd = RUNS / name
        if (
            not (rd / "snapshot_avg_3d.bin").exists()
            and not (rd / "snapshot_3d.bin").exists()
        ):
            missing.append(name)
            continue
        try:
            s = get_summary(name, variant, repost=args.repost)
            runs[f"{variant}_dp{target}"] = s
        except Exception as exc:
            missing.append(f"{name}: {exc}")

    # dx = 0.66 mm quarter validation comparison
    coarse = None
    coarse_dir = RUNS / "test_bb_coarse_long"
    if (coarse_dir / "snapshot_avg_3d.bin").exists():
        coarse = get_summary(
            "test_bb_coarse_long", "baffled_baseline", ly=0.060, repost=args.repost
        )
        (RESULTS / "quarter_coarse_dx066_baffled_baseline_summary.json").write_text(
            json.dumps(coarse, indent=2) + "\n"
        )

    # Gate 1: mass conservation on every native run
    mass_rows = []
    for key, s in runs.items():
        if (
            key.endswith("dp200")
            or key.endswith("dp1500")
            or key.endswith("dp500")
            or key.startswith("baffled_thick_plate")
        ):
            pass
        mass_rows.append(
            {
                "key": key,
                "mass_err_in_out_pct": s["mass_err_in_out_pct"],
                "mass_err_in_out_plane_momentum_pct": s.get(
                    "mass_err_in_out_plane_momentum_pct"
                ),
                "mass_err_in_ports_pct": s["mass_err_in_ports_pct"],
                "pass_1p5": s["mass_err_in_out_pct"] < 1.5
                and s["mass_err_in_ports_pct"] < 1.5,
                "target_1p0": s["mass_err_in_out_pct"] < 1.0
                and s["mass_err_in_ports_pct"] < 1.0,
            }
        )
    # Only the six native production runs count for the mandatory gates.
    native_keys = [
        k
        for k in [
            "unbaffled_baseline_dp1000",
            "baffled_baseline_dp1000",
            "unbaffled_thick_plate_dp1000",
            "baffled_thick_plate_dp1000",
            "baffled_thick_plate_dp200",
            "baffled_thick_plate_dp1500",
        ]
        if k in runs
    ]
    native_mass = [r for r in mass_rows if r["key"] in native_keys]

    # Gate 2: inertial scaling across native baffled_thick_plate 0.2 / 1.0 / 1.5
    bt_pts = []
    for t in (200, 1000, 1500):
        k = f"baffled_thick_plate_dp{t}"
        if k in runs:
            s = runs[k]
            bt_pts.append(
                {
                    "target_dp_mpa": t / 1000.0,
                    "dp_total_mpa": s["dp_total_mpa"],
                    "mass_flow_in_kg_s": s["mass_flow_in_kg_s"],
                    "mass_flow_ports_kg_s": s["mass_flow_ports_kg_s"],
                }
            )
    slope = None
    r2 = None
    sqrt_fit = None
    scaling_pass = False
    if len(bt_pts) == 3:
        m = np.array([p["mass_flow_in_kg_s"] for p in bt_pts])
        dp = np.array([p["dp_total_mpa"] for p in bt_pts])
        lx = np.log(dp)
        ly = np.log(m)
        slope_m_vs_dp, intercept = np.polyfit(lx, ly, 1)
        slope = 1.0 / slope_m_vs_dp
        pred = slope_m_vs_dp * lx + intercept
        r2 = float(1.0 - np.sum((ly - pred) ** 2) / np.sum((ly - ly.mean()) ** 2))
        x = np.sqrt(dp)
        # fit mdot = q * sqrt(dp) + b
        q, b = np.polyfit(x, m, 1)
        pred_m = q * x + b
        r2_m = float(1.0 - np.sum((m - pred_m) ** 2) / np.sum((m - m.mean()) ** 2))
        sqrt_fit = {
            "q_kg_s_per_sqrt_mpa": float(q),
            "intercept_kg_s": float(b),
            "r2": r2_m,
            "extrapolated_at_zero_kg_s": float(b),
            "relative_intercept_pct_of_1mpa": float(abs(b) / m[1] * 100.0)
            if len(m) > 1
            else None,
        }
        scaling_pass = 1.85 <= slope <= 2.05

    # Gate 3: Cd and loss shares at nominal 1.0 MPa
    cd_rows = []
    for v in VARIANTS:
        k = f"{v}_dp1000"
        if k in runs:
            s = runs[k]
            cd_rows.append(
                {
                    "variant": v,
                    "cd_overall": s["cd_overall"],
                    "cd_orifice": s["cd_orifice"],
                    "reynolds_orifice": s["reynolds_orifice"],
                    "loss_breakdown": s["loss_breakdown"],
                }
            )

    # Gate 4: grid sensitivity dx = 0.66 vs dx = 0.40 (baffled baseline, 1.0 MPa)
    grid_sens = {}
    fb = runs.get("baffled_baseline_dp1000")
    if fb and coarse:
        grid_sens = {
            "coarse_dx066": {
                "grid": coarse["grid"],
                "cells": coarse["grid"]["cells"],
                "dp_total_mpa": coarse["dp_total_mpa"],
                "mass_flow_in_kg_s": coarse["mass_flow_in_kg_s"],
                "cd_overall": coarse["cd_overall"],
                "cd_orifice": coarse["cd_orifice"],
                "rms_maldistribution_pct": coarse["maldistribution"]["rms_pct"],
                "max_maldistribution_pct": coarse["maldistribution"]["max_pct"],
                "mass_err_in_out_pct": coarse["mass_err_in_out_pct"],
                "mass_err_in_ports_pct": coarse["mass_err_in_ports_pct"],
            },
            "fine_dx040": {
                "grid": fb["grid"],
                "cells": fb["grid"]["cells"],
                "dp_total_mpa": fb["dp_total_mpa"],
                "mass_flow_in_kg_s": fb["mass_flow_in_kg_s"],
                "cd_overall": fb["cd_overall"],
                "cd_orifice": fb["cd_orifice"],
                "rms_maldistribution_pct": fb["maldistribution"]["rms_pct"],
                "max_maldistribution_pct": fb["maldistribution"]["max_pct"],
                "mass_err_in_out_pct": fb["mass_err_in_out_pct"],
                "mass_err_in_ports_pct": fb["mass_err_in_ports_pct"],
            },
        }

    # Q-scaled sweep from each 1.0 MPa run, with native markers where available
    sweep = []
    for v in VARIANTS:
        base = runs.get(f"{v}_dp1000")
        if not base:
            continue
        for t in TARGETS:
            nk = f"{v}_dp{t}"
            if nk in runs:
                sweep.append(fmt_point(nk, runs[nk], t, True))
            else:
                dp_target = t / 1000.0
                factor = math.sqrt(dp_target / base["dp_total_mpa"])
                m_scaled = base["mass_flow_in_kg_s"] * factor
                p = fmt_point(f"{v}_dp{t}_qscaled", base, t, False)
                p["mass_flow_in_kg_s"] = m_scaled
                p["mass_flow_out_kg_s"] = base["mass_flow_out_kg_s"] * factor
                p["mass_flow_ports_kg_s"] = base["mass_flow_ports_kg_s"] * factor
                p["reynolds_orifice"] = base["reynolds_orifice"] * factor
                p["dp_total_mpa"] = dp_target
                p["source_native_key"] = f"{v}_dp1000"
                sweep.append(p)

    gates = {
        "mass_conservation": {
            "gate_lt_1p5_pct": all(r["pass_1p5"] for r in native_mass)
            if native_mass
            else False,
            "target_lt_1p0_pct": all(r["target_1p0"] for r in native_mass)
            if native_mass
            else False,
            "runs": native_mass,
        },
        "inertial_scaling": {
            "points": bt_pts,
            "log_log_slope_dp_vs_m": float(slope) if slope is not None else None,
            "log_log_slope_m_vs_dp": float(slope_m_vs_dp)
            if slope is not None
            else None,
            "log_log_r2": r2,
            "gate_1p85_to_2p05": bool(scaling_pass),
            "mdot_vs_sqrt_dp_fit": sqrt_fit,
        },
        "cd_and_loss_shares": {
            "runs": cd_rows,
            "realistic_inertial_cd": all(
                r["cd_orifice"] > 0.2 and r["cd_overall"] > 0.2 for r in cd_rows
            )
            if cd_rows
            else False,
        },
        "reynolds": {
            "definition": "4 * m_dot_orifices / (49 * pi * D * mu) from mirrored 49-orifice flux",
            "runs": [
                {
                    "variant": v,
                    "reynolds_orifice": runs[f"{v}_dp1000"]["reynolds_orifice"],
                    "mass_flow_ports_kg_s": runs[f"{v}_dp1000"]["mass_flow_ports_kg_s"],
                }
                for v in VARIANTS
                if f"{v}_dp1000" in runs
            ],
        },
        "grid_sensitivity": grid_sens,
    }

    out = {
        "note": (
            "dx = 0.40 mm quarter-sector TRT LBM production suite. "
            "Metrics are computed from time-averaged snapshots and mirrored "
            "from the low-Y/low-Z quarter to the full 49-orifice layout."
        ),
        "missing_runs": missing,
        "runs": runs,
        "optional_runs": {k: runs[k] for k in runs if k.endswith("dp500")},
        "scaled_sweep": sweep,
        "gates": gates,
    }
    if "baffled_thick_plate_dp500" in runs:
        out["optional_runs"] = {
            "baffled_thick_plate_dp500": runs["baffled_thick_plate_dp500"]
        }
    out_path = RESULTS / "quarter_dx040_production_summary.json"
    out_path.write_text(json.dumps(out, indent=2) + "\n")
    print(f"wrote {out_path}")
    print(
        json.dumps(
            {
                "missing_runs": missing,
                "gates": {
                    "mass_conservation": gates["mass_conservation"]["gate_lt_1p5_pct"],
                    "target_lt_1p0": gates["mass_conservation"]["target_lt_1p0_pct"],
                    "slope": gates["inertial_scaling"]["log_log_slope_m_vs_dp"],
                    "scaling_pass": gates["inertial_scaling"]["gate_1p85_to_2p05"],
                },
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
