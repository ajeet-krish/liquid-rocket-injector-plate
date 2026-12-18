#!/usr/bin/env python3
"""Validate outputs and sanity checks for the injector CFD/FEA study."""

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FIG = ROOT / "analysis/figures"
CFD = ROOT / "analysis/cfd/runs"
FEA = ROOT / "analysis/fea/runs"

VARIANTS = [
    "unbaffled_baseline",
    "baffled_baseline",
    "unbaffled_thick_plate",
    "baffled_thick_plate",
]
TARGETS = [200, 500, 1000, 1500]

errors = []
warnings = []


def check(cond, msg, warning=False):
    if not cond:
        (warnings if warning else errors).append(msg)


def main():
    # Figures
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

    # CFD summaries
    rows = []
    for v in VARIANTS:
        m_by_dp = []
        for t in TARGETS:
            p = CFD / f"prod_{v}_128_dp{t}" / "summary.json"
            if not p.exists():
                errors.append(f"missing CFD summary {v} dp{t}")
                continue
            s = json.loads(p.read_text())
            m = s["maldistribution"]
            ports = m["port_flows"]
            check(len(ports) == 49, f"{v} dp{t}: expected 49 ports got {len(ports)}")
            counts = {}
            for port in ports:
                counts[port["ring"]] = counts.get(port["ring"], 0) + 1
            check(
                counts == {"Center": 1, "Ring 1": 8, "Ring 2": 16, "Ring 3": 24},
                f"{v} dp{t}: ring counts {counts}",
            )
            check(
                math.isfinite(s["dp_total_mpa"]) and s["dp_total_mpa"] > 0,
                f"{v} dp{t}: invalid dp {s['dp_total_mpa']}",
            )
            check(
                math.isfinite(s["mass_flow_in_kg_s"]) and s["mass_flow_in_kg_s"] > 0,
                f"{v} dp{t}: invalid mass flow",
            )
            lb = s["loss_breakdown"]
            tot_pct = lb["inlet_dome_pct"] + lb["baffle_pct"] + lb["orifices_pct"]
            check(
                abs(tot_pct - 100.0) < 1e-3, f"{v} dp{t}: loss split sums to {tot_pct}"
            )
            if s["mass_err_in_out_pct"] > 2.0:
                warnings.append(
                    f"{v} dp{t}: in-out mass imbalance {s['mass_err_in_out_pct']:.2f}%"
                )
            rows.append(
                (
                    v,
                    t,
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
            m_by_dp.append((t, s["mass_flow_in_kg_s"]))
        m_by_dp.sort()
        for i in range(1, len(m_by_dp)):
            check(
                m_by_dp[i][1] > m_by_dp[i - 1][1],
                f"{v}: mass flow not increasing with target delta-P",
            )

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
        (ROOT / "analysis/results/roark_crosscheck.json").exists(),
        "missing Roark crosscheck",
    )

    print("CFD summary rows:")
    for row in rows:
        print(
            "  %-24s dp%-4d dp=%6.4f MPa m=%6.4f kg/s Cd=%6.4f Cd_or=%6.4f Re=%8.0f rms=%5.2f%% max=%5.2f%% mass_err=%5.2f%%/%5.2f%%"
            % row
        )
    print(f"checks: {len(errors)} errors, {len(warnings)} warnings")
    for w in warnings:
        print("WARN:", w)
    for e in errors:
        print("ERROR:", e)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
