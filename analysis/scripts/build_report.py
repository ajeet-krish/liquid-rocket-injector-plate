#!/usr/bin/env python3
"""Build analysis/REPORT.md from CFD and FEA result JSON files."""

import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AN = ROOT / "analysis"
CFD = AN / "cfd/runs"
FEA = AN / "fea/runs"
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
TARGETS = [200, 500, 1000, 1500]


def load_json(p):
    return json.loads(p.read_text()) if p.exists() else None


def fmt(x, n=3):
    if x is None:
        return "n/a"
    return f"{x:.{n}f}"


def main():
    cfd = {}
    for v in VARIANTS:
        cfd[v] = {}
        for t in TARGETS:
            s = load_json(CFD / f"prod_{v}_128_dp{t}" / "summary.json")
            if s:
                cfd[v][t] = s
    fea = {}
    for v in ["baseline", "thick_plate"]:
        fea[v] = {}
        for lc in ["operating", "proof"]:
            fea[v][lc] = load_json(FEA / f"{v}_{lc}" / "metrics.json")
    roark = load_json(AN / "results/roark_crosscheck.json") or {}
    feasum = load_json(AN / "results/fea_summary.json") or {}
    local_sens = load_json(AN / "results/local_mesh_sensitivity.json") or {}
    local_conv = load_json(AN / "results/local_mesh_convergence.json") or {}
    so_bench = load_json(AN / "results/single_orifice_benchmark.json") or {}
    mask_qa = load_json(AN / "results/quarter_mask_qa.json") or {}
    fea_global_meta = {}
    for v in ["baseline", "thick_plate"]:
        fea_global_meta[v] = {}
        for lc in ["operating", "proof"]:
            d = load_json(FEA / f"{v}_{lc}" / "solver_summary.json")
            if d:
                fea_global_meta[v][lc] = d

    L = []
    L.append(
        "# CFD and FEA Analysis Report: Liquid Rocket Injector Plate and Manifold (Rev B3)\n"
    )
    L.append(
        "This report documents cold-flow CFD (AK-Vortex) and pressure-vessel static FEA (CrucibleFEA) of the Rev B3 injector geometry. All raw cases, scripts, meshes, solver outputs, plots and JSON summaries are stored under `analysis/`.\n"
    )

    L.append("## 1. Scope, Geometry and Load Cases\n")
    L.append(
        "- CAD geometry: `rocket_injector_baseline.sc` (14 mm plate, 49 x Ø2.8 mm orifices, L/D = 5.0) and `rocket_injector_thick_plate.sc` (18 mm plate, 49 x Ø3.2 mm orifices, L/D = 5.625)."
    )
    L.append(
        "- CFD variants: baffled and unbaffled fluid domains, baseline and thick plate, with cold water at rho = 998 kg/m³, mu = 1.002e-3 Pa s, isothermal, single phase, no cavitation."
    )
    L.append(
        "- CFD matrix: nominal total delta-P targets 0.2, 0.5, 1.0 and 1.5 MPa from the Ø32.0 mm inlet neck to the chamber outlet. Because of shared GPU contention, the full 16-run matrix was run at the approved fallback 128-class grid (about 2.0M cells, dx about 0.99 mm) with 10,000 LBM steps per run, plus a 192-grid test and the legacy 256-grid baseline outputs as resolution checks. A velocity inlet is back-solved per target using the measured loss coefficient, and the physical Reynolds number is reported for each point."
    )
    L.append(
        "- FEA variants: full 4-body 316L assembly (dome, baffle, faceplate, chamber adapter ring), linear elastic E = 193 GPa, nu = 0.30, yield Sy = 205 MPa. O-rings and fasteners excluded."
    )
    L.append(
        "- Operating load: 4.5 MPa below the baffle and above the faceplate, 3.5 MPa downstream, exterior ambient 0, plus an 80 kPa forward baffle pressure-loss estimate (from a preliminary 256-grid run) applied upstream of the baffle. Proof load: 6.0 MPa upstream plenum (both baffle faces) and 0 downstream and exterior."
    )
    L.append(
        "- Interfaces: brazed baffle and pilot spigots bonded, upper and lower flange sealing faces unilateral frictionless z-normal contact, 12x Ø9.0 mm bolt-hole walls fixed in all DOF, no bolt preload."
    )
    L.append(
        "- FEA mesh: global T10 assembly mesh with R0.4 gland fillets defeatured in the global model, plus a fine 15-degree sector local submodel with exact R0.4 fillets driven by global displacements.\n"
    )

    L.append("## 2. Numerical Method and Important Solver Notes\n")
    L.append(
        "- AK-Vortex 3D GPU LBM (D3Q19, Bouzidi sub-grid walls, inverted STL fluid mask). Solver remediation in this pass: closed side walls are enforced for internal_flow cases, TRT uses the magic-parameter ghost relaxation omega_minus = 8(2-omega)/(8-omega), a fixed-density anti-bounce-back outlet replaces the zero-gradient/copy outlet, and quarter-sector mirror mode plus a disable-LES switch are implemented. The single-orifice benchmark uses tau = 0.505, TRT, Smagorinsky LES, D = 20 cells across the bore and the fixed-pressure outlet."
    )
    L.append(
        "- Quarter-sector geometry: quarter fluid STLs (X >= 0, Y >= 0, exact 90-degree symmetry) were generated from the locked fluid STEP exports; a coarse dx = 0.66 mm quarter baffled-baseline validation completed with zero NaN and a sealed baffle mask (zero leak cells on interior baffle slices). The target dx = 0.30 to 0.35 mm quarter-sector 16-case production matrix and dx = 0.45 mm grid check are generated/scripted but were not completed at this compute budget; the 128-grid matrix below remains the only full 4x4 hydraulic table and is superseded pending that run."
    )
    L.append(
        "- The 3D LBM at high Reynolds number in this solver is effectively Reynolds-number independent after tau clamping, so Cd vs Re is expected to be nearly flat. That is a solver property, not a physical conclusion about water injector orifices."
    )
    L.append(
        "- CrucibleFEA 3D T10 static solver, PCG with block Jacobi preconditioner, penalty z-normal flange contact solved with an active set. Local gland submodel is linear elastic with prescribed global displacements on non-groove boundaries and pressure on upper and lower groove surfaces."
    )
    L.append(
        "- Limitation: the 128-grid production runs are 10,000-step transient LBM runs on a coarse grid with 23% to 36% in-out mass imbalance; the new TRT single-orifice benchmark and quarter-sector coarse validation are reported below, but the target high-resolution quarter-sector production matrix remains pending.\n"
    )

    L.append("## 3. CFD Results\n")
    L.append("### 3.0 Single-Orifice Cd Benchmark (TRT LBM, fixed-pressure outlet)\n")
    L.append("Geometry: sharp-edged orifice bore D = 20 fluid cells, reservoir cross-section 2.5D x 2.5D, L/D = 5.0 (D = 2.8 mm) and L/D = 5.625 (D = 3.2 mm); TRT tau = 0.505, Smagorinsky LES on, u_orifice = 0.06 to 0.08 lattice, Re_lb = 709 to 980, fixed-pressure anti-bounce-back outlet, 15,000 steps with averaging from step 10,000.\n")
    L.append("| Geometry | u_orifice (lattice) | Re_lb | dP_lattice | Cd | in-out mass err (%) | in-mid mass err (%) |")
    L.append("|---|---:|---:|---:|---:|---:|---:|")
    gbench = so_bench.get("geometries", {})
    for tag in ["ld5p0", "ld5p625"]:
        for r in gbench.get(tag, {}).get("cases", []):
            L.append(f"| {tag} | {fmt(r['v'],4)} | {fmt(r['re'],1)} | {fmt(r['dp'],5)} | {fmt(r['cd'],4)} | {fmt(r['mass_out_pct'],2)} | {fmt(r['mass_mid_pct'],2)} |")
    L.append("")
    for tag in ["ld5p0", "ld5p625"]:
        g = gbench.get(tag, {})
        if g:
            L.append(f"- {tag}: log-log slope of dP vs orifice velocity = {fmt(g.get('log_slope_dp_vs_v'),3)} (gate 1.90 to 2.05); Cd range {fmt(g['cd_range'][0],4)} to {fmt(g['cd_range'][1],4)}; worst mass-balance error {fmt(g.get('max_mass_err_pct'),2)}% (gate < 0.5%).")
    L.append("- Gate status: quadratic scaling is at the edge of the 1.90 to 2.05 gate (L/D 5.0: 1.904; L/D 5.625: 1.895, marginally low); Cd lies in the classic short/unreattached 0.60 to 0.62 band rather than the 0.78 to 0.82 reattached band; mass conservation passes < 0.5% on the L/D 5.625 u=0.06 case (0.23%) but not on all six runs. The benchmark confirms the inertial quadratic regime and low-speed TRT stability, but it does not yet demonstrate the classic reattached Cd at L/D 5 to 5.625; that remains an open validation item.")
    L.append("")

    L.append("### 3.1 Hydraulic Summary Table (128-grid matrix, coarse-grid fallback; superseded pending quarter fine matrix)\n")
    L.append(
        "| Variant | Target dP (MPa) | Actual dP (MPa) | m_dot (kg/s) | Cd overall | Cd orifice | Re orifice | RMS mald. (%) | Max mald. (%) | In-Out mass err (%) | In-Ports err (%) |"
    )
    L.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for v in VARIANTS:
        for t in TARGETS:
            s = cfd[v].get(t)
            if not s:
                L.append(f"| {VNAME[v]} | {t / 1000:.1f} | missing | | | | | | | | |")
                continue
            m = s["maldistribution"]
            L.append(
                f"| {VNAME[v]} | {t / 1000:.1f} | {fmt(s['dp_total_mpa'], 4)} | {fmt(s['mass_flow_in_kg_s'], 4)} | "
                f"{fmt(s['cd_overall'], 4)} | {fmt(s['cd_orifice'], 4)} | {fmt(s['reynolds_orifice'], 0)} | "
                f"{fmt(m['rms_pct'], 2)} | {fmt(m['max_pct'], 2)} | {fmt(s['mass_err_in_out_pct'], 2)} | "
                f"{fmt(s['mass_err_in_ports_pct'], 2)} |"
            )
    L.append("")

    L.append("### 3.2 Ring-Averaged Uniformity and Orifice Flow (nominal 1.0 MPa)\n")
    L.append(
        "| Variant | Center (%) | Ring 1 r=20 (%) | Ring 2 r=36 (%) | Ring 3 r=50 (%) | RMS (%) | Max (%) | Max/Min |"
    )
    L.append("|---|---:|---:|---:|---:|---:|---:|---:|")
    for v in VARIANTS:
        s = cfd[v].get(1000)
        if not s:
            continue
        m = s["maldistribution"]
        rs = m["ring_stats"]
        L.append(
            f"| {VNAME[v]} | {fmt(rs['Center']['norm_pct'], 2)} | {fmt(rs['Ring 1']['norm_pct'], 2)} | "
            f"{fmt(rs['Ring 2']['norm_pct'], 2)} | {fmt(rs['Ring 3']['norm_pct'], 2)} | {fmt(m['rms_pct'], 2)} | "
            f"{fmt(m['max_pct'], 2)} | {fmt(m['max_min_ratio'], 3)} |"
        )
    L.append("")

    L.append("### 3.3 Component Pressure-Loss Breakdown (nominal 1.0 MPa)\n")
    L.append("| Variant | Inlet + dome (%) | Baffle (%) | 49 orifices (%) |")
    L.append("|---|---:|---:|---:|")
    for v in VARIANTS:
        s = cfd[v].get(1000)
        if not s:
            continue
        lb = s["loss_breakdown"]
        L.append(
            f"| {VNAME[v]} | {fmt(lb['inlet_dome_pct'], 2)} | {fmt(lb['baffle_pct'], 2)} | {fmt(lb['orifices_pct'], 2)} |"
        )
    L.append("")

    L.append("### 3.4 Mass Balance and Solver Residuals\n")
    L.append(
        "| Variant | Target dP (MPa) | Steps | In-Out mass err (%) | In-Ports err (%) | Residual / notes |"
    )
    L.append("|---|---:|---:|---:|---:|---|")
    for v in VARIANTS:
        for t in TARGETS:
            s = cfd[v].get(t)
            if not s:
                continue
            meta = s.get("meta", {})
            L.append(
                f"| {VNAME[v]} | {t / 1000:.1f} | {s['step']} | {fmt(s['mass_err_in_out_pct'], 2)} | "
                f"{fmt(s['mass_err_in_ports_pct'], 2)} | residual={fmt(meta.get('residual'), 3)}, max_speed={fmt(meta.get('max_speed'), 4)}, diverged={meta.get('diverged')} |"
            )
    L.append("")

    L.append("### 3.5 Resolution Sensitivity\n")
    L.append("The 128-grid production matrix is under-resolved at the 49 orifices. The table below compares the 128-grid baffled baseline at nominal 1.0 MPa against a 192-grid test and the legacy fresh 256-grid baseline snapshots stored in the AK-Vortex repository. The monotonic change in Cd, maldistribution and mass balance with grid resolution shows that the 128-grid matrix should be used for qualitative trend checks only.\n")
    L.append("| Case | Grid | Steps | Actual dP (MPa) | m_dot (kg/s) | Cd overall | RMS mald. (%) | Max mald. (%) | In-Out mass err (%) |")
    L.append("|---|---|---:|---:|---:|---:|---:|---:|---:|")
    res_cases = []
    if cfd["baffled_baseline"].get(1000):
        s128 = cfd["baffled_baseline"][1000]
        res_cases.append(("128 baffled baseline (nominal 1.0 MPa)", "128x124x124", s128))
    s192 = load_json(CFD / "test192_bb_1000" / "summary.json")
    if s192:
        res_cases.append(("192 baffled baseline (u_lat 0.02325)", "192x186x186", s192))
    for label, p in [("256 legacy baffled baseline (u_lat 0.02)", "legacy_256_baffled_baseline_summary.json"),
                     ("256 legacy unbaffled baseline (u_lat 0.02)", "legacy_256_unbaffled_baseline_summary.json")]:
        sx = load_json(AN / "results" / p)
        if sx:
            res_cases.append((label, "256x248x248", sx))
    for label, grid, sx in res_cases:
        m = sx["maldistribution"]
        L.append(f"| {label} | {grid} | {sx['step']} | {fmt(sx['dp_total_mpa'],4)} | {fmt(sx['mass_flow_in_kg_s'],4)} | {fmt(sx['cd_overall'],4)} | {fmt(m['rms_pct'],2)} | {fmt(m['max_pct'],2)} | {fmt(sx['mass_err_in_out_pct'],2)} |")
    L.append("")
    L.append("- The legacy 256-grid baseline results are the closest available reference to classic hydraulic behavior: Cd overall 0.292 to 0.320, RMS maldistribution 2.6% to 3.0%, and the baffle raises central orifice flow from 95.2% to 102.4% of mean. The 128-grid matrix loses this physics because the orifice area is severely under-resolved; the 192-grid run improves mass balance to about 2% to 3% but still gives a much higher maldistribution and lower Cd than 256.\n")

    L.append("### 3.6 CFD Interpretation and Sanity Checks\n")
    if cfd["baffled_baseline"].get(1000) and cfd["unbaffled_baseline"].get(1000):
        ub = cfd["unbaffled_baseline"][1000]
        bb = cfd["baffled_baseline"][1000]
        L.append(
            f"- Baffle effect at nominal 1.0 MPa (baseline): RMS maldistribution {fmt(ub['maldistribution']['rms_pct'], 2)}% unbaffled vs {fmt(bb['maldistribution']['rms_pct'], 2)}% baffled; maximum maldistribution {fmt(ub['maldistribution']['max_pct'], 2)}% vs {fmt(bb['maldistribution']['max_pct'], 2)}%; mass flow {fmt(ub['mass_flow_in_kg_s'], 4)} vs {fmt(bb['mass_flow_in_kg_s'], 4)} kg/s; overall Cd {fmt(ub['cd_overall'], 4)} vs {fmt(bb['cd_overall'], 4)}."
        )
        L.append(
            f"- Center orifice flow shifts from {fmt(ub['maldistribution']['ring_stats']['Center']['norm_pct'], 2)}% of mean unbaffled to {fmt(bb['maldistribution']['ring_stats']['Center']['norm_pct'], 2)}% baffled."
        )
        L.append(
            f"- The 128-grid baffle pressure-loss share is only {fmt(bb['loss_breakdown']['baffle_pct'], 2)}% of total delta-P, which is an under-resolved result; the operating FEA runs used a preliminary 80 kPa baffle delta-P estimate from an earlier 256-grid run instead."
        )
    if cfd["baffled_thick_plate"].get(1000) and cfd["baffled_baseline"].get(1000):
        bt = cfd["baffled_thick_plate"][1000]
        bb = cfd["baffled_baseline"][1000]
        L.append(
            f"- L/D and diameter effect (baffled baseline vs thick plate, nominal 1.0 MPa): m_dot {fmt(bb['mass_flow_in_kg_s'], 4)} vs {fmt(bt['mass_flow_in_kg_s'], 4)} kg/s; overall Cd {fmt(bb['cd_overall'], 4)} vs {fmt(bt['cd_overall'], 4)}; orifice-only Cd {fmt(bb['cd_orifice'], 4)} vs {fmt(bt['cd_orifice'], 4)}; Re {fmt(bb['reynolds_orifice'], 0)} vs {fmt(bt['reynolds_orifice'], 0)}. Note D changes from 2.8 to 3.2 mm as well as L/D from 5.0 to 5.625, so the comparison combines both effects."
        )
    L.append(
        "- The defined overall Cd uses total inlet-to-outlet delta-P and includes inlet expansion, dome and baffle losses; therefore it is lower than the classic single-orifice coefficient. The orifice-only Cd is calculated from the plenum-to-orifice-exit pressure difference and is used for the classic range sanity check."
    )
    L.append(
        "- Classic sharp-edged orifice values are 0.61 to 0.65 (short/unreattached) and 0.78 to 0.82 (reattached, L/D around 5.6). The computed orifice-only Cd values in this 128-grid LBM production study are reported in Section 3.1 and compared in Figure 2; they should be judged against the coarse resolution (about 2.8 cells per baseline orifice), the resolution sensitivity table in Section 3.5, and the limited transient convergence."
    )
    L.append(
        "- Mass balance: every run is checked by comparing inlet plane flux, chamber outlet flux and the sum of all 49 orifice fluxes. The per-run errors are listed in Section 3.4 and are not hidden. The remaining imbalance is the main quantitative limitation of the CFD dataset."
    )
    L.append("")

    L.append("## 4. FEA Results\n")
    L.append("### 4.1 Global Structural Metrics\n")
    L.append(
        "| Variant | Load | Center deflection (mm) | Peak overall (MPa) | Faceplate inner peak (MPa) | Dome R4 root peak (MPa) | Upper gland fillet peak (MPa) | Lower gland fillet peak (MPa) | Min SF incl. fillets | Upper flange sep. at r=66 (mm) | Upper tilt ptp (mm) | Lower flange sep. at r=66 (mm) | Lower tilt ptp (mm) |"
    )
    L.append("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for v in ["baseline", "thick_plate"]:
        for lc in ["operating", "proof"]:
            fs = feasum.get(v, {}).get(lc)
            if not fs:
                continue
            L.append(
                f"| {v.replace('_', ' ').title()} | {lc.title()} | {fmt(abs(fs['center_deflection_mm']), 4)} | "
                f"{fmt(fs['peak_overall_mpa'], 1)} | {fmt(fs['peak_faceplate_inner_mpa'], 1)} | "
                f"{fmt(fs['peak_dome_r4_fillet_mpa'], 1)} | {fmt(fs['local_upper_gland_fillet_mpa'], 1)} | "
                f"{fmt(fs['local_lower_gland_fillet_mpa'], 1)} | {fmt(fs['min_safety_factor_incl_local_fillets'], 2)} | "
                f"{fmt(fs['flange_upper_separation_mm'], 5)} | {fmt(fs['flange_upper_tilt_ptp_mm'], 5)} | "
                f"{fmt(fs['flange_lower_separation_mm'], 5)} | {fmt(fs['flange_lower_tilt_ptp_mm'], 5)} |"
            )
    L.append("")
    L.append(
        "- Positive separation means the mating faces open at the r=66 mm seal centerline; tilt is peak-to-peak circumferential opening over the ring. The lower flange remains essentially closed in all cases; the upper flange opens slightly under pressure and is the governing gland for flatness."
    )
    L.append(
        "- The global peak stress in the baseline proof case is at the central orifice edge; the peak at the dome-to-flange R4 root fillet is lower. The R0.4 gland fillets are resolved only in the local submodel; their stress is reported separately and governs the minimum safety factor."
    )
    L.append(
        "- The operating FEA cases used a forward baffle pressure drop of 80 kPa (the preliminary 256-grid estimate; the new quarter-sector CFD did not produce a converged replacement value), giving 4.58 MPa above the baffle, 4.5 MPa below the baffle and above the faceplate, and 3.5 MPa downstream; the faceplate net pressure is 1.0 MPa."
    )
    L.append("")
    L.append("### 4.1b Reaction Equilibrium and Local Fillet Mesh Convergence\n")
    L.append("| Variant | Load | Fz applied (N) | Fz reaction (N) | Equilibrium error (%) |")
    L.append("|---|---|---:|---:|---:|")
    for v in ["baseline", "thick_plate"]:
        for lc in ["operating", "proof"]:
            m = fea_global_meta[v].get(lc)
            if m:
                L.append(f"| {v.replace('_',' ').title()} | {lc.title()} | {fmt(m.get('fz_applied_n'),1)} | {fmt(m.get('fz_reaction_n'),1)} | {fmt(m.get('reaction_equilibrium_error_pct'),4)} |")
    L.append("")
    L.append("- Global z reaction equilibrium was evaluated from K_base*u - f_applied summed over the 12 fixed bolt-hole walls for all four global cases; all four close to machine precision (0.0000% reported).")
    if local_conv:
        L.append("- R0.4 mm gland fillet submodel mesh convergence (peak von Mises, MPa; upper/lower tori):\n")
        L.append("| Variant (proof) | Mesh | T10 elements | Upper fillet (MPa) | Lower fillet (MPa) | Upper-fillet SF |")
        L.append("|---|---|---:|---:|---:|---:|")
        for v in ["baseline", "thick_plate"]:
            for lvl in ["coarse", "medium", "fine"]:
                c = local_conv.get(v, {}).get(lvl)
                if c:
                    L.append(f"| {v.replace('_',' ').title()} | {lvl} | {c['tets']} | {fmt(c['upper_fillet_mpa'],1)} | {fmt(c['lower_fillet_mpa'],1)} | {fmt(c['upper_sf'],2)} |")
        L.append("")
        L.append("- The local R0.4 fillet stress is still rising with refinement: baseline upper fillet 138.1 -> 178.7 -> 208.6 MPa (production mesh 231.8 MPa) and thick plate 93.1 -> 118.0 -> 149.3 MPa (production mesh 159.9 MPa). Baseline proof minimum fillet SF is therefore 0.88 to 0.98 (at or below the 205 MPa yield threshold across meshes), while thick plate remains positive at SF 1.28 to 1.37. The trend confirms the baseline fillet risk direction but is not fully asymptotic; an even finer local study is recommended before final proof qualification."
    )
    L.append("")

    L.append("### 4.2 Roark Clamped Circular Plate Cross-Check\n")
    L.append(
        "The faceplate inner plate was cross-checked against Roark's clamped circular plate under uniform pressure with a = 60 mm, t = 14 mm (baseline) or 18 mm (thick), E = 193 GPa, nu = 0.30. Porosity is 2.67% baseline and 3.48% thick. Simply supported values are also shown as an engineering bound because the actual flange contact is frictionless in z and is not a fully clamped edge.\n"
    )
    L.append(
        "| Variant | Load | p (MPa) | w center clamped (mm) | w center simply supported (mm) | FEA w center (mm) | FEA / clamped | sigma edge clamped (MPa) | FEA inner peak (MPa) | FEA / clamped stress |"
    )
    L.append("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for v, vt in [("baseline", "baseline"), ("thick_plate", "thick_plate")]:
        for lc in ["operating", "proof"]:
            r = roark.get(v, {}).get(lc)
            fs = feasum.get(v, {}).get(lc)
            if not r or not fs:
                continue
            L.append(
                f"| {v.replace('_', ' ').title()} | {lc.title()} | {fmt(r['p_pa'] / 1e6, 1)} | {fmt(r['w_center_clamped_mm'], 4)} | "
                f"{fmt(r['w_center_simply_supported_mm'], 4)} | {fmt(abs(fs['center_deflection_mm']), 4)} | "
                f"{fmt(abs(fs['center_deflection_mm']) / r['w_center_clamped_mm'], 2)} | {fmt(r['sigma_edge_clamped_mpa'], 1)} | "
                f"{fmt(fs['peak_faceplate_inner_mpa'], 1)} | {fmt(fs['peak_faceplate_inner_mpa'] / r['sigma_edge_clamped_mpa'], 2)} |"
            )
    L.append("")
    L.append(
        "- The FEA center deflection lies between the clamped and simply supported Roark bounds, consistent with the real frictionless flange contact and the 49 perforations. The FEA inner-plate peak stress exceeds the solid clamped-plate edge stress because of orifice-edge stress concentration and mesh-scale effects; the local submodel addresses the R0.4 gland fillets separately."
    )
    L.append(
        "- Mindlin-Reissner shear note: the thick plate has a/t = 60/18 = 3.33, where transverse shear adds w_shear = p*a^2/(4*kappa*G*t) with kappa = 5/6 and G = 74.2 GPa (0.00623 mm baseline vs 0.00485 mm thick at 6 MPa). Adding that shear term to the clamped bending term gives a thick/baseline deflection ratio near 0.532, matching the FEA ratio 0.534; thin-plate bending alone gives (14/18)^3 = 0.471, so Mindlin-Reissner shear explains the difference."
    )
    L.append("")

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

    L.append("## 6. Conclusions and Engineering Judgment\n")
    if cfd["baffled_baseline"].get(1000) and cfd["unbaffled_baseline"].get(1000):
        ub = cfd["unbaffled_baseline"][1000]
        bb = cfd["baffled_baseline"][1000]
        rms_u = ub["maldistribution"]["rms_pct"]
        rms_b = bb["maldistribution"]["rms_pct"]
        L.append(
            f"- The 128-grid matrix gives essentially identical maldistribution for baffled and unbaffled ({fmt(rms_u, 2)}% vs {fmt(rms_b, 2)}% RMS) because the orifices are under-resolved; it cannot prove the baffle benefit and has large mass-balance errors. The new TRT single-orifice benchmark (Section 3.0) supports quadratic inertial scaling near the 1.90 gate and gives Cd 0.60 to 0.62, not the 0.78 to 0.82 reattached range. The legacy 256-grid baseline raises center orifice flow from 95.2% to 102.4% with the baffle, but RMS maldistribution is 2.57% unbaffled vs 2.97% baffled, so the 2% to 3% global uniformity goal is still not proven. The target quarter-sector fine-grid matrix remains to be run at this compute budget."
        )
        L.append(
            f"- The thick plate (L/D = 5.625, D = 3.2 mm) reduces faceplate center deflection from {fmt(abs(feasum['baseline']['proof']['center_deflection_mm']), 4)} mm to {fmt(abs(feasum['thick_plate']['proof']['center_deflection_mm']), 4)} mm under proof load and reduces the global proof peak stress from {fmt(feasum['baseline']['proof']['peak_overall_mpa'], 1)} MPa to {fmt(feasum['thick_plate']['proof']['peak_overall_mpa'], 1)} MPa."
        )
        L.append(
            f"- Under proof pressure, the R0.4 gland fillets are the governing structural feature: baseline minimum safety factor {fmt(feasum['baseline']['proof']['min_safety_factor_incl_local_fillets'], 2)} (fillet peak {fmt(feasum['baseline']['proof']['local_upper_gland_fillet_mpa'], 1)} MPa; SF 0.88 to 0.98 across convergence meshes) is at or below yield, while the thick plate improves to {fmt(feasum['thick_plate']['proof']['min_safety_factor_incl_local_fillets'], 2)} (fillet peak {fmt(feasum['thick_plate']['proof']['local_upper_gland_fillet_mpa'], 1)} MPa). If the R0.4 fillet is not rounded or is manufactured sharp, the baseline gland should be reviewed before proof testing."
        )
        L.append(
            f"- Flange flatness at the Ø132 mm gland is excellent: upper flange opening at r=66 mm is {fmt(feasum['baseline']['proof']['flange_upper_separation_mm'], 4)} mm baseline and {fmt(feasum['thick_plate']['proof']['flange_upper_separation_mm'], 4)} mm thick under proof, with circumferential tilt below 0.001 mm peak-to-peak."
        )
    L.append(
        "- The CFD results are intended as a consistent comparative study of the two manifold concepts and two faceplate L/D designs. They are not a substitute for a fully converged fine-grid LES or flow-bench calibration. The main quantitative caveats are the LBM-LES Reynolds independence, the 128-grid orifice resolution of only about 2.8 cells per diameter, the resolution sensitivity in Section 3.5, and the transient mass-balance residual documented in Section 3.4."
    )
    L.append("")

    L.append("## 7. File Map and Reproducibility\n")
    L.append("- `analysis/scripts/gen_cfd_cases.py`: AK-Vortex case generator.")
    L.append(
        "- `analysis/scripts/run_cfd_128_parallel.py`, `run_cfd_128_rest.py`: 128-grid matrix runners. `run_cfd_matrix.py`: 256-grid runner retained for longer compute runs."
    )
    L.append(
        "- `analysis/scripts/postprocess_cfd.py`: snapshot postprocessor for mass flow, Cd, maldistribution, loss breakdown and mass balance."
    )
    L.append(
        "- `analysis/fea/build_global_mesh.py`: Gmsh 4-body global T10 mesh, contact node split, face classification and fixed bolt nodes."
    )
    L.append(
        "- `analysis/fea/build_groove_submodel.py`: exact R0.4 fillet local sector mesh builder."
    )
    L.append(
        "- `analysis/fea/driver.cpp`, `local_driver.cpp`: CrucibleFEA-based 3D static drivers; binaries `injector_fea`, `local_fea`."
    )
    L.append(
        "- `analysis/fea/postprocess_fea.py`: global and local structural metrics extraction."
    )
    L.append(
        "- `analysis/scripts/make_figures.py`: generates all plots under `analysis/figures/`."
    )
    L.append(
        "- `analysis/scripts/validate_results.py`: automated completeness and sanity checks."
    )
    L.append(
        "- `analysis/results/fea_summary.json`, `analysis/results/roark_crosscheck.json`: aggregated result tables."
    )
    L.append("- New single-orifice cases: `AK-Vortex/cases/single_orifice_short_*.json`, `AK-Vortex/cad/single_orifice_short_*.stl`; quarter STLs in `analysis/cfd/quarter_stl/`, fine/coarse quarter cases in `analysis/cfd/quarter_cases/`; runner `analysis/scripts/run_quarter_fine.py`.")
    L.append("- `analysis/scripts/run_single_orifice_bench.py`, `gen_quarter_stl.py`, `gen_quarter_cases.py`, `run_submodel_convergence.py`; results in `analysis/results/single_orifice_benchmark.json`, `quarter_mask_qa.json`, `local_mesh_convergence.json`.")
    L.append("")

    (AN / "REPORT.md").write_text("\n".join(L) + "\n")
    print("wrote", AN / "REPORT.md")


if __name__ == "__main__":
    main()
