#!/usr/bin/env python3
"""Validate outputs and sanity checks for the injector CFD/FEA study."""

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FIG = ROOT / "analysis/figures"
CFD = ROOT / "analysis/cfd/quarter_runs"
RES = ROOT / "analysis/results"
FEA = ROOT / "analysis/fea/runs"

VARIANTS = [
    "unbaffled_baseline",
    "baffled_baseline",
    "unbaffled_thick_plate",
    "baffled_thick_plate",
]
NATIVE = [
    ("unbaffled_baseline", 1000, "dx040_unbaffled_baseline_dp1000"),
    ("baffled_baseline", 1000, "dx040_baffled_baseline_dp1000"),
    ("unbaffled_thick_plate", 1000, "dx040_unbaffled_thick_plate_dp1000"),
    ("baffled_thick_plate", 1000, "dx040_baffled_thick_plate_dp1000"),
    ("baffled_thick_plate", 200, "dx040_baffled_thick_plate_dp200"),
    ("baffled_thick_plate", 1500, "dx040_baffled_thick_plate_dp1500"),
]

errors = []
warnings = []


def check(cond, msg, warning=False):
    if not cond:
        (warnings if warning else errors).append(msg)


def main():
    for name in [
        "fig1_orifice_maldistribution.png",
        "fig2_flow_bench_curve.png",
        "fig3_pressure_loss_breakdown.png",
        "fig4_structural_comparison.png",
        "fig5a_cfd_midplane_streamlines.png",
        "fig5b_orifice_exit_velocity_map.png",
        "fig5c_faceplate_deflection_stress.png",
    ]:
        p = FIG / name
        check(p.exists() and p.stat().st_size > 10000, f"missing figure {name}")

    rows = []
    summaries = {}
    for v, t, rdname in NATIVE:
        p = CFD / rdname / "summary.json"
        if not p.exists():
            errors.append(f"missing CFD summary {rdname}")
            continue
        s = json.loads(p.read_text())
        summaries[(v, t)] = s
        m = s["maldistribution"]
        ports = m["port_flows"]
        check(len(ports) == 49, f"{rdname}: expected 49 ports got {len(ports)}")
        counts = {}
        for port in ports:
            counts[port["ring"]] = counts.get(port["ring"], 0) + 1
        check(
            counts == {"Center": 1, "Ring 1": 8, "Ring 2": 16, "Ring 3": 24},
            f"{rdname}: ring counts {counts}",
        )
        check(
            math.isfinite(s["dp_total_mpa"]) and s["dp_total_mpa"] > 0,
            f"{rdname}: invalid dp {s['dp_total_mpa']}",
        )
        check(
            math.isfinite(s["mass_flow_in_kg_s"]) and s["mass_flow_in_kg_s"] > 0,
            f"{rdname}: invalid mass flow",
        )
        lb = s["loss_breakdown"]
        tot_pct = lb["inlet_dome_pct"] + lb["baffle_pct"] + lb["orifices_pct"]
        check(abs(tot_pct - 100.0) < 1e-3, f"{rdname}: loss split sums to {tot_pct}")
        check(
            s["mass_err_in_out_pct"] < 1.5,
            f"{rdname}: in-out mass error {s['mass_err_in_out_pct']:.2f}% exceeds 1.5%",
        )
        check(
            s["mass_err_in_ports_pct"] < 1.5,
            f"{rdname}: in-ports mass error {s['mass_err_in_ports_pct']:.2f}% exceeds 1.5%",
        )
        if s["mass_err_in_out_pct"] >= 1.0 or s["mass_err_in_ports_pct"] >= 1.0:
            warnings.append(
                f"{rdname}: mass error above 1.0% target "
                f"({s['mass_err_in_out_pct']:.2f}% / {s['mass_err_in_ports_pct']:.2f}%)"
            )
        rows.append(
            (
                rdname,
                s["dp_total_mpa"],
                s["mass_flow_in_kg_s"],
                s["cd_overall"],
                s["cd_orifice"],
                s["reynolds_orifice"],
                m["rms_pct"],
                m["max_pct"],
                s["mass_err_in_out_pct"],
                s["mass_err_in_ports_pct"],
            )
        )

    # Inertial scaling across native baffled_thick_plate points
    bt = [
        summaries[("baffled_thick_plate", t)]
        for t in (200, 1000, 1500)
        if ("baffled_thick_plate", t) in summaries
    ]
    if len(bt) == 3:
        import numpy as np

        dp = np.array([s["dp_total_mpa"] for s in bt])
        m = np.array([s["mass_flow_in_kg_s"] for s in bt])
        slope_m_vs_dp = np.polyfit(np.log(dp), np.log(m), 1)[0]
        slope = 1.0 / slope_m_vs_dp
        check(
            1.85 <= slope <= 2.05,
            f"baffled_thick_plate inertial log-log dP-vs-m slope {slope:.3f} outside 1.85 to 2.05",
        )
        check(slope == slope, "nan slope")
    else:
        errors.append("missing one or more native baffled_thick_plate scaling points")

    # Coarse vs fine grid sensitivity
    coarse_p = CFD / "test_bb_coarse_long" / "summary.json"
    check(coarse_p.exists(), "missing dx=0.66 coarse validation summary")
    if coarse_p.exists() and ("baffled_baseline", 1000) in summaries:
        c = json.loads(coarse_p.read_text())
        f = summaries[("baffled_baseline", 1000)]
        check(
            c["grid"]["dx_mm"] > f["grid"]["dx_mm"],
            "coarse dx not larger than fine dx",
        )

    # Mask QA
    mq = RES / "quarter_mask_qa_dx040.json"
    if not mq.exists():
        mq = RES / "quarter_mask_qa.json"
    check(mq.exists(), "missing quarter mask QA json")
    if mq.exists():
        d = json.loads(mq.read_text())
        if "max_leak_cells" in d:
            check(d["max_leak_cells"] == 0, "quarter mask leak cells present")
        else:
            for sl in d.get("slices", {}).values():
                check(sl.get("leak_cells", 0) == 0, "quarter mask leak cells present")

    # FEA metrics
    for v in ["baseline", "thick_plate"]:
        for lc in ["operating", "proof"]:
            p = FEA / f"{v}_{lc}" / "metrics.json"
            check(p.exists(), f"missing FEA metrics {v} {lc}")
            if p.exists():
                d = json.loads(p.read_text())
                check(
                    d["global"]["peak_overall"] is not None,
                    f"FEA {v} {lc} missing peak",
                )
                check(
                    d["global"]["center_deflection"]["mid_surface_center_uz_mm"] < 0,
                    f"FEA {v} {lc} center deflection not downward",
                )
                check(
                    d.get("local_groove", {}).get("peak_upper_gland_fillet")
                    is not None,
                    f"FEA {v} {lc} missing local fillet result",
                )
    check(
        (RES / "roark_crosscheck.json").exists(),
        "missing Roark crosscheck",
    )

    print("CFD native summary rows:")
    for row in rows:
        print(
            "  %-42s dp=%6.4f MPa m=%6.4f kg/s Cd=%6.4f Cd_or=%6.4f Re=%8.0f "
            "rms=%5.2f%% max=%5.2f%% mass_err=%5.2f%%/%5.2f%%" % row
        )
    print(f"checks: {len(errors)} errors, {len(warnings)} warnings")
    for w in warnings:
        print("WARN:", w)
    for e in errors:
        print("ERROR:", e)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
