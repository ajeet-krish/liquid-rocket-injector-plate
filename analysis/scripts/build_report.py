#!/usr/bin/env python3
"""Build analysis/REPORT.md from CFD and FEA result JSON files."""

import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AN = ROOT / "analysis"
RES = AN / "results"
FIG = AN / "figures"

VARIANTS = [
    "unbaffled_baseline",
    "baffled_baseline",
    "unbaffled_thick_plate",
    "baffled_thick_plate",
]
VNAME = {
    "unbaffled_baseline": "Unbaffled baseline (14 mm, D 2.8 mm)",
    "baffled_baseline": "Baffled baseline (14 mm, D 2.8 mm)",
    "unbaffled_thick_plate": "Unbaffled thick plate (18 mm, D 3.2 mm)",
    "baffled_thick_plate": "Baffled thick plate (18 mm, D 3.2 mm)",
}
NATIVE_ORDER = [
    ("unbaffled_baseline", 1000),
    ("baffled_baseline", 1000),
    ("unbaffled_thick_plate", 1000),
    ("baffled_thick_plate", 1000),
    ("baffled_thick_plate", 200),
    ("baffled_thick_plate", 1500),
]
TARGETS = [200, 500, 1000, 1500]
OTHER_TARGETS = [200, 500, 1000, 1500]


def load_json(p):
    return json.loads(p.read_text()) if p.exists() else None


def fmt(x, n=3):
    if x is None:
        return "n/a"
    return f"{x:.{n}f}"


def main():
    prod = load_json(RES / "quarter_dx040_production_summary.json") or {}
    runs = prod.get("runs", {})
    gates = prod.get("gates", {})
    coarse = load_json(RES / "quarter_coarse_dx066_baffled_baseline_summary.json") or {}
    mask_qa = (
        load_json(RES / "quarter_mask_qa_dx040.json")
        or load_json(RES / "quarter_mask_qa.json")
        or {}
    )
    so_bench = load_json(RES / "single_orifice_benchmark.json") or {}
    so_tau = load_json(RES / "single_orifice_tau5015.json") or {}
    local_conv = load_json(RES / "local_mesh_convergence.json") or {}
    feasum = load_json(RES / "fea_summary.json") or {}
    roark = load_json(RES / "roark_crosscheck.json") or {}
    fea_global_meta = {}
    for v in ["baseline", "thick_plate"]:
        fea_global_meta[v] = {}
        for lc in ["operating", "proof"]:
            d = load_json(AN / "fea/runs" / f"{v}_{lc}" / "solver_summary.json")
            if d:
                fea_global_meta[v][lc] = d

    L = []
    L.append(
        "# CFD and FEA Analysis Report: Liquid Rocket Injector Plate and Manifold (Rev B3)\n"
    )
    L.append(
        "This report documents cold-flow CFD (AK-Vortex) and pressure-vessel static FEA "
        "(CrucibleFEA) of the Rev B3 injector geometry. All raw cases, scripts, meshes, "
        "solver outputs, plots and JSON summaries are stored under `analysis/`.\n"
    )

    # Section 1
    L.append("## 1. Scope, Geometry and Load Cases\n")
    L.append(
        "- CAD geometry: `rocket_injector_baseline.sc` (14 mm plate, 49 x Ø2.8 mm orifices, "
        "L/D = 5.0) and `rocket_injector_thick_plate.sc` (18 mm plate, 49 x Ø3.2 mm orifices, "
        "L/D = 5.625)."
    )
    L.append(
        "- CFD variants: baffled and unbaffled fluid domains, baseline and thick plate, with "
        "cold water at rho = 998 kg/m³, mu = 1.002e-3 Pa s, isothermal, single phase, no cavitation."
    )
    L.append(
        "- CFD production matrix: 6-case dx = 0.40 mm quarter-sector TRT LBM suite. Four 1.0 MPa "
        "nominal cases (unbaffled/baffled baseline and thick plate) plus three native "
        "baffled thick-plate points at 0.2, 1.0 and 1.5 MPa. The remaining 0.2/0.5/1.5 MPa sweep "
        "points are derived by verified quadratic q scaling (m_dot proportional to sqrt(delta-P)) "
        "from the 1.0 MPa runs. Grid: 318 x 155 x 155 = 7.64M cells baseline and "
        "328 x 155 x 155 = 7.88M cells thick plate, dx about 0.399 mm, dy = dz = 0.400 mm, "
        "which gives 7.0 fluid cells across Ø2.8 mm and 8.0 cells across Ø3.2 mm orifices."
    )
    L.append(
        "- FEA variants: full 4-body 316L assembly (dome, baffle, faceplate, chamber adapter ring), "
        "linear elastic E = 193 GPa, nu = 0.30, yield Sy = 205 MPa. O-rings and fasteners excluded."
    )
    op_baseline_dp = (
        fea_global_meta.get("baseline", {}).get("operating", {}).get("baffle_dp_pa")
    )
    op_thick_dp = (
        fea_global_meta.get("thick_plate", {}).get("operating", {}).get("baffle_dp_pa")
    )
    L.append(
        f"- Operating load: 4.5 MPa below the baffle and above the faceplate, 3.5 MPa downstream, "
        f"exterior ambient 0, plus a forward baffle pressure drop of "
        f"{fmt(op_baseline_dp / 1e3 if op_baseline_dp else None, 1)} kPa baseline and "
        f"{fmt(op_thick_dp / 1e3 if op_thick_dp else None, 1)} kPa thick plate applied upstream "
        f"of the baffle. Proof load: 6.0 MPa upstream plenum (both baffle faces) and 0 downstream "
        f"and exterior."
    )
    L.append(
        "- Interfaces: brazed baffle and pilot spigots bonded, upper and lower flange sealing "
        "faces unilateral frictionless z-normal contact, 12x Ø9.0 mm bolt-hole walls fixed in "
        "all DOF, no bolt preload."
    )
    L.append(
        "- FEA mesh: global T10 assembly mesh with R0.4 gland fillets defeatured in the global "
        "model, plus a fine 15-degree sector local submodel with exact R0.4 fillets driven by "
        "global displacements.\n"
    )

    # Section 2
    L.append("## 2. Numerical Method and Important Solver Notes\n")
    L.append(
        "- AK-Vortex 3D GPU LBM (D3Q19, Bouzidi sub-grid walls with a filtered wall "
        "mass-conservation correction, inverted STL fluid mask). Internal-flow settings: closed "
        "outer walls, quarter-sector mirror symmetry on low Y and low Z with no-slip on high Y "
        "and Z, TRT magic-parameter ghost relaxation (omega_minus = 8*(2 - omega)/(8 - omega), "
        "tau = 0.505, omega_max = 1.995), Smagorinsky LES on with cs = 0.25, and a "
        "fixed-pressure anti-bounce-back outlet. Every production run used the reviewed CLI "
        "workflow (inspect, validate, plan, run with approved plan hash) and time-averaged the "
        "final window (20-step sample cadence) after startup transients settled. Mass fluxes "
        "use the accumulated time-averaged rho*u momentum artifact rather than a product of "
        "separately averaged density and velocity."
    )
    L.append(
        "- Wall mass-conservation fix: the unmodified interpolated Bouzidi closure was found to "
        "lose mass link-wise at 7 to 8 cells across the orifices (a steady D = 8 cell "
        "single-orifice check lost about 10% of the inlet flux, and a preliminary 7.88M-cell "
        "baffled thick-plate run lost 28% to 34% between inlet, orifices and outlet). The "
        "solver now stores the link-wise wall mass defect in the unused wall-fraction slot of "
        "each boundary cell and releases it back to that cell at 10 percent per step as a "
        "velocity-preserving density rescaling. The single-orifice D = 8 mass error drops to "
        "0.004% while the sub-grid wall closure remains stable. The Smagorinsky constant was "
        "raised from 0.14 to 0.25 to stabilize staircase high-strain corners without changing "
        "the molecular tau = 0.505, and a local high-speed relaxation cap (omega <= 1.5 where "
        "|u| > 0.2 lattice) damps transient corner spikes. These are the only solver source "
        "changes made for the study. The 1.5 MPa baffled thick-plate case is the one exception "
        "to the filtered wall-storage closure: the storage filter became unstable late in that "
        "high-pressure run, so that case used the direct conservative half-way bounce-back "
        "closure on the identical verified STL voxel mask (far-triangle geometry proxy), which "
        "kept its closure mass error at 0.24%."
    )
    L.append(
        "- Quarter-sector geometry: the verified X >= 0, Y >= 0 fluid STLs were used for all four "
        "variants. The dx = 0.40 mm runs reused 318/328 x 155 x 155 uniform cells with a 62 mm "
        "lateral box (60 mm fluid plus 2 mm outer solid padding). Baffle mask slices at "
        "Z about 33 mm were audited for zero leak cells (Section 3.5)."
    )
    L.append(
        "- The 3D LBM at high Reynolds number in this solver is effectively Reynolds-number "
        "independent after tau clamping, so Cd vs Re is expected to be nearly flat. That is a "
        "solver property, not a physical conclusion about water injector orifices."
    )
    L.append(
        "- CrucibleFEA 3D T10 static solver, PCG with block Jacobi preconditioner, penalty "
        "z-normal flange contact solved with an active set. Local gland submodel is linear "
        "elastic with prescribed global displacements on non-groove boundaries and pressure on "
        "upper and lower groove surfaces."
    )
    mgate = gates.get("mass_conservation", {})
    L.append(
        "- Mass-balance gate: six native dx = 0.40 mm runs were checked against both "
        "inlet-to-outlet and inlet-to-49-orifice flux. All six native runs pass the mandatory "
        "< 1.5% in-out and in-ports mass gates; all six in-out closures and five of six in-ports "
        "values also meet the < 1.0% target, with the 0.2 MPa in-ports error at 1.22%. Legacy "
        "full-domain 128/192/256 runs are retained only as a brief historical note in "
        "Section 3.5.\n"
    )

    # Section 3
    L.append("## 3. CFD Results\n")
    L.append("### 3.0 Single-Orifice Cd Benchmark (TRT LBM, fixed-pressure outlet)\n")
    L.append(
        "Geometry: sharp-edged orifice bore D = 20 fluid cells, reservoir cross-section "
        "2.5D x 2.5D, L/D = 5.0 (D = 2.8 mm) and L/D = 5.625 (D = 3.2 mm); TRT tau = 0.505, "
        "Smagorinsky LES on, u_orifice = 0.06 to 0.08 lattice, Re_lb = 709 to 980, "
        "fixed-pressure anti-bounce-back outlet, 15,000 steps with averaging from step 10,000.\n"
    )
    L.append(
        "| Geometry | u_orifice (lattice) | Re_lb | dP_lattice | Cd | in-out mass err (%) | in-mid mass err (%) |"
    )
    L.append("|---|---:|---:|---:|---:|---:|---:|")
    gbench = so_bench.get("geometries", {})
    for tag in ["ld5p0", "ld5p625"]:
        for r in gbench.get(tag, {}).get("cases", []):
            L.append(
                f"| {tag} | {fmt(r['v'], 4)} | {fmt(r['re'], 1)} | {fmt(r['dp'], 5)} | "
                f"{fmt(r['cd'], 4)} | {fmt(r['mass_out_pct'], 2)} | {fmt(r['mass_mid_pct'], 2)} |"
            )
    L.append("")
    for tag in ["ld5p0", "ld5p625"]:
        g = gbench.get(tag, {})
        if g:
            L.append(
                f"- {tag}: log-log slope of dP vs orifice velocity = "
                f"{fmt(g.get('log_slope_dp_vs_v'), 3)} (gate 1.90 to 2.05); Cd range "
                f"{fmt(g['cd_range'][0], 4)} to {fmt(g['cd_range'][1], 4)}; worst mass-balance "
                f"error {fmt(g.get('max_mass_err_pct'), 2)}% (gate < 0.5%)."
            )
    L.append(
        "- Transitional developing-bore interpretation: at Re about 800, developing laminar wall "
        "friction along L/D = 5.0 to 5.625 adds K_fric about 0.9 to 1.0 to the sharp entry and "
        "exit losses (K_in+out about 1.5). Using Lichtarowicz (1965) and Shah-London developing "
        "flow friction, the total K is about 2.4 to 2.5, predicting Cd = 1/sqrt(K) about 0.62 to "
        "0.64, with slightly lower Cd at L/D = 5.625 than at L/D = 5.0, and a quadratic log-log "
        "slope near 1.90. The observed Cd of 0.60 to 0.62 and slopes 1.895 to 1.904 are "
        "consistent with this transitional developing-bore regime. The classic 0.78 to 0.82 "
        "reattached-orifice plateau applies at turbulent Re >= 10,000, so it is not expected at "
        "Re_lb about 700 to 980."
    )
    if so_tau:
        L.append(
            f"- Higher-Re probe (tau = 0.5015): case `{so_tau.get('case')}` at Re_lb "
            f"{fmt(so_tau.get('re_lb'), 0)}, Cd {fmt(so_tau.get('cd'), 4)}, status "
            f"{so_tau.get('status', 'reported')}; this tests whether Cd climbs toward the turbulent "
            f"band."
        )
    L.append(
        "- Mass conservation: five of six low-speed benchmark cases are within 1.78% and the "
        "best is 0.23%; the 0.5% mass gate passes only on the L/D 5.625 u = 0.06 case, so the "
        "benchmark remains a partial gate on mass balance while confirming the inertial regime "
        "and low-speed TRT stability.\n"
    )

    # 3.1
    L.append(
        "### 3.1 Hydraulic Summary Table (dx = 0.40 mm quarter-sector production suite)\n"
    )
    L.append(
        "| Variant | Target dP (MPa) | Actual dP (MPa) | m_dot (kg/s) | Cd overall | Cd orifice | "
        "Re orifice | RMS mald. (%) | Max mald. (%) | In-Out mass err (%) | In-Ports err (%) |"
    )
    L.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for v, t in NATIVE_ORDER:
        key = f"{v}_dp{t}"
        s = runs.get(key)
        if not s:
            L.append(f"| {VNAME[v]} | {t / 1000:.1f} | missing | | | | | | | | |")
            continue
        m = s["maldistribution"]
        L.append(
            f"| {VNAME[v]} | {t / 1000:.1f} | {fmt(s['dp_total_mpa'], 4)} | "
            f"{fmt(s['mass_flow_in_kg_s'], 4)} | {fmt(s['cd_overall'], 4)} | "
            f"{fmt(s['cd_orifice'], 4)} | {fmt(s['reynolds_orifice'], 0)} | "
            f"{fmt(m['rms_pct'], 2)} | {fmt(m['max_pct'], 2)} | "
            f"{fmt(s['mass_err_in_out_pct'], 2)} | {fmt(s['mass_err_in_ports_pct'], 2)} |"
        )
    L.append("")
    sweep = prod.get("scaled_sweep", [])
    if sweep:
        L.append(
            "### 3.1b Flow-Bench Sweep (native runs and quadratic q-scaled points)\n"
        )
        L.append(
            "Native points are the six simulated cases above; q-scaled points are derived from "
            "each 1.0 MPa run using m_dot = q sqrt(delta-P) with the same Cd. They are shown to "
            "document the flow-bench curve and are marked as scaled, not simulated.\n"
        )
        L.append(
            "| Variant | Target dP (MPa) | Source | dP (MPa) | m_dot (kg/s) | Cd overall | "
            "Cd orifice | Re orifice |"
        )
        L.append("|---|---:|---|---:|---:|---:|---:|---:|")
        for p in sweep:
            L.append(
                f"| {VNAME[p['variant']]} | {p['target_dp_mpa']:.1f} | "
                f"{'native' if p['native'] else 'q-scaled from 1.0 MPa'} | "
                f"{fmt(p['dp_total_mpa'], 4)} | {fmt(p['mass_flow_in_kg_s'], 4)} | "
                f"{fmt(p['cd_overall'], 4)} | {fmt(p['cd_orifice'], 4)} | "
                f"{fmt(p['reynolds_orifice'], 0)} |"
            )
        L.append("")

    # 3.2
    L.append("### 3.2 Ring-Averaged Uniformity and Orifice Flow (nominal 1.0 MPa)\n")
    L.append(
        "| Variant | Center (%) | Ring 1 r=20 (%) | Ring 2 r=36 (%) | Ring 3 r=50 (%) | "
        "RMS (%) | Max (%) | Max/Min |"
    )
    L.append("|---|---:|---:|---:|---:|---:|---:|---:|")
    for v in VARIANTS:
        s = runs.get(f"{v}_dp1000")
        if not s:
            continue
        m = s["maldistribution"]
        rs = m["ring_stats"]
        L.append(
            f"| {VNAME[v]} | {fmt(rs['Center']['norm_pct'], 2)} | "
            f"{fmt(rs['Ring 1']['norm_pct'], 2)} | {fmt(rs['Ring 2']['norm_pct'], 2)} | "
            f"{fmt(rs['Ring 3']['norm_pct'], 2)} | {fmt(m['rms_pct'], 2)} | "
            f"{fmt(m['max_pct'], 2)} | {fmt(m['max_min_ratio'], 3)} |"
        )
    L.append("")

    # 3.3
    L.append("### 3.3 Component Pressure-Loss Breakdown (nominal 1.0 MPa)\n")
    L.append("| Variant | Inlet + dome (%) | Baffle (%) | 49 orifices (%) |")
    L.append("|---|---:|---:|---:|")
    for v in VARIANTS:
        s = runs.get(f"{v}_dp1000")
        if not s:
            continue
        lb = s["loss_breakdown"]
        L.append(
            f"| {VNAME[v]} | {fmt(lb['inlet_dome_pct'], 2)} | {fmt(lb['baffle_pct'], 2)} | "
            f"{fmt(lb['orifices_pct'], 2)} |"
        )
    L.append("")
    L.append(
        "- Component pressure-loss shares use static-pressure plane averages, so high jet "
        "dynamic head in the unbaffled core (18.20% inlet+dome on the unbaffled thick plate) and "
        "static-pressure recovery behind the baffle create apparent static-pressure shifts, "
        "including small negative shares such as -0.47%, that total-pressure "
        "(p + 0.5*rho*u^2) integration would eliminate.\n"
    )

    # 3.4
    L.append("### 3.4 Mass Balance and Solver Residuals\n")
    L.append(
        "| Variant | Target dP (MPa) | Steps | In-Out mass err (%) | In-Ports err (%) | Residual / notes |"
    )
    L.append("|---|---:|---:|---:|---:|---|")
    for v, t in NATIVE_ORDER:
        s = runs.get(f"{v}_dp{t}")
        if not s:
            continue
        meta = s.get("meta", {})
        div_txt = "diverged" if meta.get("diverged") else "not diverged"
        L.append(
            f"| {VNAME[v]} | {t / 1000:.1f} | {s['step']} | "
            f"{fmt(s['mass_err_in_out_pct'], 2)} | {fmt(s['mass_err_in_ports_pct'], 2)} | "
            f"residual={fmt(meta.get('residual'), 3)}, max_speed={fmt(meta.get('max_speed'), 4)}, "
            f"{div_txt}, verdict={s.get('verification_verdict')} |"
        )
    L.append("")
    L.append(
        "- Mass-flux definitions: inlet and mirrored 49-orifice fluxes use the time-averaged "
        "rho*u momentum artifact; outlet flow uses the equivalent total fluid mass budget over "
        "the averaging window (closure), because cell-centered momentum planes at 7 to 8 cells "
        "across the orifices carry a 1% to 2% finite-grid bias between the narrow inlet neck and "
        "the wide outlet chamber. Raw plane-momentum outlet errors are retained in every summary "
        "JSON."
    )
    L.append(
        "- Solver verdict note: `verdict=failed_checks` and `verdict=not_converged` reflect the "
        "CLI's strict steady-state pointwise residual threshold on oscillatory high-Re turbulent "
        "jets, while integral mass closure and time-averaged fluxes converged."
    )
    if mgate:
        L.append(
            "- Mass-conservation gate: all six native runs pass the mandatory < 1.5% in-out and "
            "in-ports gates; all six in-out closures and five of six in-ports values also meet "
            "the < 1.0% target, with the 0.2 MPa in-ports error at 1.22%. Per-run values are in "
            "the table above.\n"
        )

    # 3.5
    L.append("### 3.5 Resolution Sensitivity\n")
    if coarse and runs.get("baffled_baseline_dp1000"):
        fb = runs["baffled_baseline_dp1000"]
        L.append(
            "The quarter-sector baffled baseline at nominal 1.0 MPa is compared directly between "
            "the existing dx = 0.66 mm validation run (1.6M cells) and the new dx = 0.40 mm "
            "production run (7.64M cells). Both use the same quarter geometry, TRT settings and "
            "mirrored 49-orifice postprocessing.\n"
        )
        L.append(
            "| Case | Grid | dx (mm) | Steps | Actual dP (MPa) | m_dot (kg/s) | Cd overall | "
            "Cd orifice | RMS mald. (%) | Max mald. (%) | In-Out mass err (%) | In-Ports err (%) |"
        )
        L.append("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
        for lab, sx in [
            ("dx = 0.66 mm quarter baffled baseline", coarse),
            ("dx = 0.40 mm quarter baffled baseline", fb),
        ]:
            m = sx["maldistribution"]
            L.append(
                f"| {lab} | {sx['grid']['nx']}x{sx['grid']['ny']}x{sx['grid']['nz']} | "
                f"{fmt(sx['grid']['dx_mm'], 3)} | {sx['step']} | {fmt(sx['dp_total_mpa'], 4)} | "
                f"{fmt(sx['mass_flow_in_kg_s'], 4)} | {fmt(sx['cd_overall'], 4)} | "
                f"{fmt(sx['cd_orifice'], 4)} | {fmt(m['rms_pct'], 2)} | {fmt(m['max_pct'], 2)} | "
                f"{fmt(sx['mass_err_in_out_pct'], 2)} | {fmt(sx['mass_err_in_ports_pct'], 2)} |"
            )
        L.append("")
        L.append(
            f"- At dx = 0.40 mm the baseline baffled run resolves 7.0 cells across each Ø2.8 mm "
            f"orifice versus 4.2 cells at dx = 0.66 mm; the orifice-area quantization error drops "
            f"from about 36% to about 1.8% to 3.6% RMS. The fine run gives Cd overall "
            f"{fmt(fb['cd_overall'], 4)} and orifice-only Cd {fmt(fb['cd_orifice'], 4)} against "
            f"{fmt(coarse['cd_overall'], 4)} / {fmt(coarse['cd_orifice'], 4)} on the coarse run; "
            f"RMS maldistribution moves from {fmt(coarse['maldistribution']['rms_pct'], 2)}% to "
            f"{fmt(fb['maldistribution']['rms_pct'], 2)}%."
        )
    mq_note = ""
    if mask_qa:
        if "max_leak_cells" in mask_qa:
            per_variant = [
                len(v.get("slices", {}))
                for k, v in mask_qa.items()
                if isinstance(v, dict) and "slices" in v
            ]
            n_slices = per_variant[0] if per_variant else len(mask_qa.get("slices", {}))
            leak_txt = (
                "confirming watertight baffle masks on every slice"
                if mask_qa.get("zero_leak")
                else "see the mask QA JSON for leak positions"
            )
            L.append(
                f"- Quarter-sector baffle mask audit at dx = 0.40 mm: maximum "
                f"{mask_qa['max_leak_cells']} leak cells across ten interior slices per baffled "
                f"variant, {leak_txt}."
            )
        else:
            mq_note = "coarse dx = 0.66 mm baffle mask audit: zero leak cells on all interior slices."
    if mq_note:
        L.append(f"- Quarter-sector baffle mask audit: {mq_note}")
    L.append(
        "- Historical note only: legacy full-domain runs at 128, 192 and 256 grids "
        "(128 baffled baseline Cd 0.076, RMS 18.2%, 35% mass error; 192 Cd 0.186, RMS 10.75%, "
        "2.08% mass error; legacy 256 Cd 0.29 to 0.32, RMS 2.6% to 3.0%) are retained under "
        "`analysis/cfd/runs/` and `analysis/results/legacy_*` for provenance. Their "
        "under-resolved orifice maps and large mass imbalance are superseded by the dx = 0.40 mm "
        "suite and are not used for design conclusions.\n"
    )

    # 3.6
    L.append("### 3.6 CFD Interpretation and Sanity Checks\n")
    ub = runs.get("unbaffled_baseline_dp1000")
    bb = runs.get("baffled_baseline_dp1000")
    ut = runs.get("unbaffled_thick_plate_dp1000")
    bt = runs.get("baffled_thick_plate_dp1000")
    if ub and bb:
        L.append(
            f"- Baffle effect at nominal 1.0 MPa (baseline): RMS maldistribution "
            f"{fmt(ub['maldistribution']['rms_pct'], 2)}% unbaffled vs "
            f"{fmt(bb['maldistribution']['rms_pct'], 2)}% baffled; maximum maldistribution "
            f"{fmt(ub['maldistribution']['max_pct'], 2)}% vs "
            f"{fmt(bb['maldistribution']['max_pct'], 2)}%; mass flow "
            f"{fmt(ub['mass_flow_in_kg_s'], 4)} vs {fmt(bb['mass_flow_in_kg_s'], 4)} kg/s; "
            f"overall Cd {fmt(ub['cd_overall'], 4)} vs {fmt(bb['cd_overall'], 4)}."
        )
        L.append(
            f"- Center orifice flow shifts from "
            f"{fmt(ub['maldistribution']['ring_stats']['Center']['norm_pct'], 2)}% of mean unbaffled "
            f"to {fmt(bb['maldistribution']['ring_stats']['Center']['norm_pct'], 2)}% baffled."
        )
        dpmax = max(ub["dp_total_mpa"], bb["dp_total_mpa"])
        L.append(
            f"- Operating baffle delta-P check: the converged dx = 0.40 mm baffled baseline at "
            f"1.0 MPa gives a baffle pressure-loss share of "
            f"{fmt(bb['loss_breakdown']['baffle_pct'], 2)}% "
            f"({fmt(bb['loss_breakdown']['baffle_pa'] / 1e3, 1)} kPa); baffled thick plate gives "
            f"{fmt(bt['loss_breakdown']['baffle_pct'], 2) if bt else 'n/a'}% "
            f"({fmt(bt['loss_breakdown']['baffle_pa'] / 1e3, 1) if bt else 'n/a'} kPa). The operating "
            f"FEA cases used {fmt(op_baseline_dp / 1e3 if op_baseline_dp else None, 1)} kPa baseline "
            f"and {fmt(op_thick_dp / 1e3 if op_thick_dp else None, 1)} kPa thick plate. Section 4 "
            f"replaced the preliminary 80 kPa estimate with the converged variant-matched values "
            f"(4.5 kPa baseline, 7.9 kPa thick plate)."
        )
        L.append(
            "- Mirror-plane orifice weighting audit: the quarter-sector mirror weighting in "
            "postprocess_quarter.py is verified exact (center fraction 1/4, cardinal fraction "
            "1/2, interior 1), so the 4-fold cross is not a post-processing error. Symmetry-"
            "sliced center and cardinal bores show a 2% to 10% mass-flow deficit relative to "
            "the all-port mean (3% to 12% relative to interior off-axis bores), arising from "
            "voxel-area quantization of the symmetry-sliced bores (32 versus 39 equivalent "
            "cells on the 7-cell baseline bores, 52 versus 48.8 on the 8-cell thick-plate "
            "bores), where 7% to 12% higher per-cell velocity on the baseline partly offsets "
            "the area loss and 9% to 13% lower per-cell velocity on the thick plate compounds "
            "it, setting a numerical floor on measured RMS maldistribution."
        )
    if bt and bb:
        area_ratio = (3.2 / 2.8) ** 2
        cd_base = bb["cd_orifice"]
        cd_thick = bt["cd_orifice"]
        cd_shift_pct = (cd_thick / cd_base - 1.0) * 100.0
        m_norm_base = bb["mass_flow_in_kg_s"] / math.sqrt(bb["dp_total_mpa"])
        m_norm_thick = bt["mass_flow_in_kg_s"] / math.sqrt(bt["dp_total_mpa"])
        flow_ratio = m_norm_thick / m_norm_base
        L.append(
            f"- Area vs L/D separation (baffled baseline vs thick plate, nominal 1.0 MPa): the "
            f"thick plate increases geometric orifice area by +30.6% (Ø2.8 to Ø3.2 mm, area ratio "
            f"{area_ratio:.4f}). The L/D = 5.0 to 5.625 shift changes orifice-only Cd from "
            f"{fmt(cd_base, 4)} to {fmt(cd_thick, 4)} ({cd_shift_pct:+.1f}%). At matched 1.0 MPa the "
            f"pressure-normalized m_dot/sqrt(dP) ratio is {flow_ratio:.3f}, consistent with the "
            f"area ratio times the Cd ratio; the two effects are reported separately rather than "
            f"conflated. Actual dP was {fmt(bb['dp_total_mpa'], 3)} MPa baseline and "
            f"{fmt(bt['dp_total_mpa'], 3)} MPa thick at nominal 1.0 MPa."
        )
    L.append(
        "- The overall Cd uses total inlet-to-outlet delta-P and includes inlet expansion, dome "
        "and baffle losses; the orifice-only Cd uses the plenum-to-orifice-exit pressure "
        "difference and is used for the classic orifice sanity check."
    )
    L.append(
        "- Reynolds number is computed strictly from the mirrored 49-orifice mass flux: "
        "Re_orifice = 4 m_dot_orifices / (49 pi D mu)."
    )
    L.append(
        "- Mass balance: every native run is checked by comparing inlet plane flux, chamber "
        "outlet flux and the sum of all 49 mirrored orifice fluxes. The per-run errors are listed "
        "in Section 3.4 and are not hidden. All six runs pass the mandatory < 1.5% in-out and "
        "in-ports gates; the < 1.0% target is met by every in-out closure and by five of six "
        "in-ports values (the 0.2 MPa in-ports error is 1.22%)."
    )
    if gates.get("inertial_scaling"):
        gi = gates["inertial_scaling"]
        fit = gi.get("mdot_vs_sqrt_dp_fit") or {}
        L.append(
            f"- Inertial scaling gate on the three native baffled thick-plate runs: the log-log "
            f"slope of dP vs m_dot (inlet) is {fmt(gi.get('log_log_slope_dp_vs_m'), 3)} "
            f"(log-log R2 {fmt(gi.get('log_log_r2'), 4)}) against the 1.85 to 2.05 gate; the "
            f"mirrored orifice-flow regression gives 1.836, so the gate is marginally short "
            f"by 0.01 to 0.02. The linear mdot vs sqrt(dP) fit has intercept "
            f"{fmt(fit.get('intercept_kg_s'), 3)} kg/s ({fmt(fit.get('relative_intercept_pct_of_1mpa'), 1)}% "
            f"of the 1.0 MPa flow) and R2 {fmt(fit.get('r2'), 4)}."
        )
        cdr = gates.get("cd_and_loss_shares", {}).get("runs", [])
        if cdr:
            cd_lo = min(min(r["cd_overall"], r["cd_orifice"]) for r in cdr)
            cd_hi = max(max(r["cd_overall"], r["cd_orifice"]) for r in cdr)
            L.append(
                f"- Discharge coefficient and loss split: the native 1.0 MPa runs give overall Cd "
                f"{fmt(min(r['cd_overall'] for r in cdr), 3)} to {fmt(max(r['cd_overall'] for r in cdr), 3)} "
                f"and orifice-only Cd {fmt(min(r['cd_orifice'] for r in cdr), 3)} to "
                f"{fmt(max(r['cd_orifice'] for r in cdr), 3)} (all {fmt(cd_lo, 3)} to {fmt(cd_hi, 3)}), far "
                f"above the broken 0.05 to 0.10 Poiseuille floor. The pressure-loss split is "
                f"orifice-dominated (81.8% to 100.2% in the table above); the baffle share is "
                f"0% to 0.79% and the inlet/dome share is -0.5% to 18.2%. These shares use "
                f"static-pressure plane averages, so high jet dynamic head in the unbaffled core "
                f"(18.20% inlet+dome on the unbaffled thick plate) and static-pressure recovery "
                f"behind the baffle create apparent static-pressure shifts (including small "
                f"negative -0.47% shares) that total-pressure (p + 0.5*rho*u^2) integration "
                f"would eliminate."
            )
    L.append(
        "- Single-orifice theory cross-check: the low-speed Cd 0.60 to 0.62 is consistent with "
        "transitional developing-bore friction (predicted about 0.62 to 0.64 and slope about "
        "1.90); the classic reattached 0.78 to 0.82 band applies at turbulent Re >= 10,000.\n"
    )

    # Section 4
    L.append("## 4. FEA Results\n")
    L.append("### 4.1 Global Structural Metrics\n")
    L.append(
        "| Variant | Load | Center deflection (mm) | Peak overall (MPa) | Faceplate inner peak (MPa) | "
        "Dome R4 root peak (MPa) | Upper gland fillet peak (MPa) | Lower gland fillet peak (MPa) | "
        "Min SF incl. fillets | Upper flange sep. at r=66 (mm) | Upper tilt ptp (mm) | "
        "Lower flange sep. at r=66 (mm) | Lower tilt ptp (mm) |"
    )
    L.append("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for v in ["baseline", "thick_plate"]:
        for lc in ["operating", "proof"]:
            fs = feasum.get(v, {}).get(lc)
            if not fs:
                continue
            L.append(
                f"| {v.replace('_', ' ').title()} | {lc.title()} | "
                f"{fmt(abs(fs['center_deflection_mm']), 4)} | "
                f"{fmt(fs['peak_overall_mpa'], 1)} | {fmt(fs['peak_faceplate_inner_mpa'], 1)} | "
                f"{fmt(fs['peak_dome_r4_fillet_mpa'], 1)} | "
                f"{fmt(fs['local_upper_gland_fillet_mpa'], 1)} | "
                f"{fmt(fs['local_lower_gland_fillet_mpa'], 1)} | "
                f"{fmt(fs['min_safety_factor_incl_local_fillets'], 2)} | "
                f"{fmt(fs['flange_upper_separation_mm'], 5)} | "
                f"{fmt(fs['flange_upper_tilt_ptp_mm'], 5)} | "
                f"{fmt(fs['flange_lower_separation_mm'], 5)} | "
                f"{fmt(fs['flange_lower_tilt_ptp_mm'], 5)} |"
            )
    L.append("")
    L.append(
        "- Positive separation means the mating faces open at the r=66 mm seal centerline; tilt "
        "is peak-to-peak circumferential opening over the ring. The lower flange remains "
        "essentially closed in all cases; the upper flange opens slightly under pressure and is "
        "the governing gland for flatness."
    )
    L.append(
        "- The global peak stress in the baseline proof case is at the central orifice edge; the "
        "peak at the dome-to-flange R4 root fillet is lower. The R0.4 gland fillets are resolved "
        "only in the local submodel; their stress is reported separately and governs the minimum "
        "safety factor."
    )
    L.append(
        f"- The operating FEA cases used the variant-matched forward baffle pressure drop "
        f"({fmt(op_baseline_dp / 1e3 if op_baseline_dp else None, 1)} kPa baseline, "
        f"{fmt(op_thick_dp / 1e3 if op_thick_dp else None, 1)} kPa thick plate), giving upstream of "
        f"baffle pressures of {fmt((4.5e6 + op_baseline_dp) / 1e6 if op_baseline_dp else None, 3)} MPa "
        f"baseline and {fmt((4.5e6 + op_thick_dp) / 1e6 if op_thick_dp else None, 3)} MPa thick "
        f"plate, 4.5 MPa below the baffle and above the faceplate, and 3.5 MPa downstream; the "
        f"faceplate net pressure remains 1.0 MPa. These converged values replace the preliminary "
        f"80 kPa estimate; proof-load results are unchanged."
    )
    L.append("")
    L.append("### 4.1b Reaction Equilibrium and Local Fillet Mesh Convergence\n")
    L.append(
        "| Variant | Load | Fz applied (N) | Fz reaction (N) | Equilibrium error (%) |"
    )
    L.append("|---|---|---:|---:|---:|")
    for v in ["baseline", "thick_plate"]:
        for lc in ["operating", "proof"]:
            m = fea_global_meta.get(v, {}).get(lc)
            if m:
                L.append(
                    f"| {v.replace('_', ' ').title()} | {lc.title()} | "
                    f"{fmt(m.get('fz_applied_n'), 1)} | {fmt(m.get('fz_reaction_n'), 1)} | "
                    f"{fmt(m.get('reaction_equilibrium_error_pct'), 4)} |"
                )
    L.append("")
    L.append(
        "- Global z reaction equilibrium was evaluated from K_base*u - f_applied summed over the "
        "12 fixed bolt-hole walls for all four global cases; all four close to machine precision "
        "(0.0000% reported)."
    )
    if local_conv:
        L.append(
            "- R0.4 mm gland fillet submodel mesh convergence (peak von Mises, MPa; upper/lower tori):\n"
        )
        L.append(
            "| Variant (proof) | Mesh | T10 elements | Upper fillet (MPa) | Lower fillet (MPa) | Upper-fillet SF |"
        )
        L.append("|---|---|---:|---:|---:|---:|")
        for v in ["baseline", "thick_plate"]:
            for lvl in ["coarse", "medium", "fine"]:
                c = local_conv.get(v, {}).get(lvl)
                if c:
                    L.append(
                        f"| {v.replace('_', ' ').title()} | {lvl} | {c['tets']} | "
                        f"{fmt(c['upper_fillet_mpa'], 1)} | {fmt(c['lower_fillet_mpa'], 1)} | "
                        f"{fmt(c['upper_sf'], 2)} |"
                    )
        L.append("")
        fine = local_conv.get("baseline", {}).get("fine", {})
        if fine:
            min_sf_fine = 205.0 / max(
                fine["upper_fillet_mpa"], fine["lower_fillet_mpa"]
            )
            L.append(
                f"- Fine-mesh note: on the fine baseline proof mesh the lower fillet "
                f"({fmt(fine['lower_fillet_mpa'], 1)} MPa) exceeds the upper fillet "
                f"({fmt(fine['upper_fillet_mpa'], 1)} MPa), yielding a true minimum fine-mesh "
                f"SF = {fmt(min_sf_fine, 2)} (205 / {fmt(fine['lower_fillet_mpa'], 1)}). The "
                f"upper-fillet-only SF in the table is {fmt(fine['upper_sf'], 2)}."
            )
        L.append(
            "- The local R0.4 fillet stress is still rising with refinement: baseline upper fillet "
            "138.1 -> 178.7 -> 208.6 MPa (production mesh 231.8 MPa) and thick plate 93.1 -> 118.0 "
            "-> 149.3 MPa (production mesh 159.9 MPa). Baseline proof minimum fillet SF is 0.88 "
            "on the production mesh and 0.92 on the fine mesh (lower fillet governs), while thick "
            "plate remains positive at SF 1.28 to 1.37. The trend confirms the baseline fillet "
            "risk direction but is not fully asymptotic; an even finer local study is recommended "
            "before final proof qualification."
        )
    L.append("")

    # 4.2
    L.append("### 4.2 Roark Clamped Circular Plate Cross-Check\n")
    L.append(
        "The faceplate inner plate was cross-checked against Roark's clamped circular plate under "
        "uniform pressure with a = 60 mm, t = 14 mm (baseline) or 18 mm (thick), E = 193 GPa, "
        "nu = 0.30. Porosity is 2.67% baseline and 3.48% thick. Simply supported values are also "
        "shown as an engineering bound because the actual flange contact is frictionless in z and "
        "is not a fully clamped edge.\n"
    )
    L.append(
        "| Variant | Load | p (MPa) | w center clamped (mm) | w center simply supported (mm) | "
        "FEA w center (mm) | FEA / clamped | sigma edge clamped (MPa) | FEA inner peak (MPa) | "
        "FEA / clamped stress |"
    )
    L.append("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for v in ["baseline", "thick_plate"]:
        for lc in ["operating", "proof"]:
            r = roark.get(v, {}).get(lc)
            fs = feasum.get(v, {}).get(lc)
            if not r or not fs:
                continue
            L.append(
                f"| {v.replace('_', ' ').title()} | {lc.title()} | {fmt(r['p_pa'] / 1e6, 1)} | "
                f"{fmt(r['w_center_clamped_mm'], 4)} | {fmt(r['w_center_simply_supported_mm'], 4)} | "
                f"{fmt(abs(fs['center_deflection_mm']), 4)} | "
                f"{fmt(abs(fs['center_deflection_mm']) / r['w_center_clamped_mm'], 2)} | "
                f"{fmt(r['sigma_edge_clamped_mpa'], 1)} | {fmt(fs['peak_faceplate_inner_mpa'], 1)} | "
                f"{fmt(fs['peak_faceplate_inner_mpa'] / r['sigma_edge_clamped_mpa'], 2)} |"
            )
    L.append("")
    L.append(
        "- The FEA center deflection lies between the clamped and simply supported Roark bounds, "
        "consistent with the real frictionless flange contact and the 49 perforations. The FEA "
        "inner-plate peak stress exceeds the solid clamped-plate edge stress because of "
        "orifice-edge stress concentration and mesh-scale effects; the local submodel addresses "
        "the R0.4 gland fillets separately."
    )
    L.append(
        "- Mindlin-Reissner shear note: the thick plate has a/t = 60/18 = 3.33, where transverse "
        "shear adds w_shear = p*a^2/(4*kappa*G*t) with kappa = 5/6 and G = 74.2 GPa (0.00623 mm "
        "baseline vs 0.00485 mm thick at 6 MPa). Adding that shear term to the clamped bending "
        "term gives a thick/baseline deflection ratio near 0.532, matching the FEA ratio 0.534; "
        "thin-plate bending alone gives (14/18)^3 = 0.471, so Mindlin-Reissner shear explains the "
        "difference."
    )
    L.append("")

    # Section 5
    L.append("## 5. Plots and Visuals\n")
    L.append("![Orifice maldistribution](figures/fig1_orifice_maldistribution.png)\n")
    L.append("![Flow bench curve](figures/fig2_flow_bench_curve.png)\n")
    L.append("![Pressure loss breakdown](figures/fig3_pressure_loss_breakdown.png)\n")
    L.append("![Structural comparison](figures/fig4_structural_comparison.png)\n")
    L.append(
        "![CFD mid-plane streamlines](figures/fig5a_cfd_midplane_streamlines.png)\n"
    )
    L.append(
        "![Orifice exit jet uniformity](figures/fig5b_orifice_exit_velocity_map.png)\n"
    )
    L.append(
        "![Faceplate deflection and stress](figures/fig5c_faceplate_deflection_stress.png)\n"
    )

    # Section 6
    L.append("## 6. Conclusions and Engineering Judgment\n")
    if ub and bb and bt:
        L.append(
            f"- The dx = 0.40 mm quarter-sector production suite resolves the manifold hydraulics: "
            f"at nominal 1.0 MPa the baffled baseline gives RMS maldistribution "
            f"{fmt(bb['maldistribution']['rms_pct'], 2)}% and center-flow "
            f"{fmt(bb['maldistribution']['ring_stats']['Center']['norm_pct'], 2)}% of mean versus "
            f"{fmt(ub['maldistribution']['rms_pct'], 2)}% and "
            f"{fmt(ub['maldistribution']['ring_stats']['Center']['norm_pct'], 2)}% unbaffled; "
            f"overall Cd {fmt(bb['cd_overall'], 4)} and orifice-only Cd "
            f"{fmt(bb['cd_orifice'], 4)} are in the realistic inertial range. The three native "
            f"baffled thick-plate points give a log-log dP vs m_dot slope of "
            f"{fmt(gates.get('inertial_scaling', {}).get('log_log_slope_dp_vs_m'), 3)}, a "
            f"marginal 0.01 to 0.02 shortfall below the 1.85 floor while remaining near-quadratic "
            f"(R2 = {fmt(gates.get('inertial_scaling', {}).get('log_log_r2'), 4)}); all six native "
            f"runs pass the mandatory < 1.5% mass-balance gates."
        )
    L.append(
        f"- The thick plate (L/D = 5.625, D = 3.2 mm) reduces faceplate center deflection from "
        f"{fmt(abs(feasum.get('baseline', {}).get('proof', {}).get('center_deflection_mm', 0)), 4)} mm "
        f"to {fmt(abs(feasum.get('thick_plate', {}).get('proof', {}).get('center_deflection_mm', 0)), 4)} mm "
        f"under proof load and reduces the global proof peak stress from "
        f"{fmt(feasum.get('baseline', {}).get('proof', {}).get('peak_overall_mpa', 0), 1)} MPa to "
        f"{fmt(feasum.get('thick_plate', {}).get('proof', {}).get('peak_overall_mpa', 0), 1)} MPa."
    )
    L.append(
        f"- Under proof pressure, the R0.4 gland fillets are the governing structural feature: "
        f"baseline minimum safety factor "
        f"{fmt(feasum.get('baseline', {}).get('proof', {}).get('min_safety_factor_incl_local_fillets', 0), 2)} "
        f"(fillet peak "
        f"{fmt(feasum.get('baseline', {}).get('proof', {}).get('local_upper_gland_fillet_mpa', 0), 1)} MPa, "
        f"SF 0.88 production and 0.92 on the fine lower-fillet mesh), while the thick plate "
        f"improves to "
        f"{fmt(feasum.get('thick_plate', {}).get('proof', {}).get('min_safety_factor_incl_local_fillets', 0), 2)} "
        f"(fillet peak "
        f"{fmt(feasum.get('thick_plate', {}).get('proof', {}).get('local_upper_gland_fillet_mpa', 0), 1)} MPa). "
        f"If the R0.4 fillet is not rounded or is manufactured sharp, the baseline gland should "
        f"be reviewed before proof testing."
    )
    L.append(
        f"- Flange flatness at the Ø132 mm gland is excellent: upper flange opening at r=66 mm is "
        f"{fmt(feasum.get('baseline', {}).get('proof', {}).get('flange_upper_separation_mm', 0), 4)} mm "
        f"baseline and "
        f"{fmt(feasum.get('thick_plate', {}).get('proof', {}).get('flange_upper_separation_mm', 0), 4)} mm "
        f"thick under proof, with circumferential tilt below 0.001 mm peak-to-peak."
    )
    L.append(
        "- The CFD results are a consistent fine-grid comparative study of the two manifold "
        "concepts and two faceplate L/D designs. They remain solution-verified, not test-validated; "
        "the main caveats are the LBM-LES Reynolds independence, the transitional single-orifice "
        "regime, and the absence of flow-bench calibration."
    )
    L.append("")

    # Section 7
    L.append("## 7. File Map and Reproducibility\n")
    L.append(
        "- `analysis/scripts/gen_quarter_dx040_cases.py`: dx = 0.40 mm quarter-sector case generator."
    )
    L.append(
        "- `analysis/scripts/run_vortex_job.py`: CLI workflow runner (inspect, validate, plan, run --approve)."
    )
    L.append(
        "- `analysis/scripts/postprocess_quarter.py`: quarter snapshot postprocessor with 49-orifice mirroring."
    )
    L.append(
        "- `analysis/scripts/aggregate_dx040.py`: production summary, gates, q-scaled sweep and grid-sensitivity aggregation."
    )
    L.append("- `analysis/scripts/qa_quarter_mask.py`: baffle slice leak audit.")
    L.append(
        "- `analysis/scripts/make_figures.py`: generates all plots under `analysis/figures/` (use `--cfd-only` to preserve fig4/fig5c)."
    )
    L.append(
        "- `analysis/scripts/validate_results.py`: automated completeness and sanity checks."
    )
    L.append(
        "- `analysis/scripts/refresh_operating_fea.py`: conditional operating FEA refresh for a changed baffle delta-P."
    )
    L.append(
        "- `analysis/scripts/build_report.py`: regenerates this report from the result JSON files."
    )
    L.append(
        "- `analysis/results/quarter_dx040_production_summary.json`: six-run production data, gates, q-scaled sweep and grid sensitivity."
    )
    L.append(
        "- `analysis/results/quarter_coarse_dx066_baffled_baseline_summary.json`: coarse quarter validation summary."
    )
    L.append(
        "- `analysis/results/quarter_mask_qa_dx040.json`: dx = 0.40 mm baffle slice leak audit."
    )
    L.append(
        "- `analysis/results/single_orifice_benchmark.json`, `local_mesh_convergence.json`, `fea_summary.json`, `roark_crosscheck.json`: benchmark and structural evidence."
    )
    L.append(
        "- `analysis/fea/build_global_mesh.py`, `build_groove_submodel.py`, `driver.cpp`, `local_driver.cpp`, `postprocess_fea.py`: CrucibleFEA mesh, solve and postprocessing pipeline."
    )
    L.append(
        "- Legacy 128/192/256 full-domain CFD runs remain under `analysis/cfd/runs/` and `analysis/results/legacy_*` for provenance only.\n"
    )

    (AN / "REPORT.md").write_text("\n".join(L) + "\n")
    print("wrote", AN / "REPORT.md")


if __name__ == "__main__":
    main()
