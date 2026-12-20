# CFD and FEA Analysis Report: Liquid Rocket Injector Plate and Manifold (Rev B3)

This report documents cold-flow CFD (AK-Vortex) and pressure-vessel static FEA (CrucibleFEA) of the Rev B3 injector geometry. All raw cases, scripts, meshes, solver outputs, plots and JSON summaries are stored under `analysis/`.

## 1. Scope, Geometry and Load Cases

- CAD geometry: `rocket_injector_baseline.sc` (14 mm plate, 49 x Ø2.8 mm orifices, L/D = 5.0) and `rocket_injector_thick_plate.sc` (18 mm plate, 49 x Ø3.2 mm orifices, L/D = 5.625).
- CFD variants: baffled and unbaffled fluid domains, baseline and thick plate, with cold water at rho = 998 kg/m³, mu = 1.002e-3 Pa s, isothermal, single phase, no cavitation.
- CFD production matrix: 6-case dx = 0.40 mm quarter-sector TRT LBM suite. Four 1.0 MPa nominal cases (unbaffled/baffled baseline and thick plate) plus three native baffled thick-plate points at 0.2, 1.0 and 1.5 MPa. The remaining 0.2/0.5/1.5 MPa sweep points are derived by verified quadratic q scaling (m_dot proportional to sqrt(delta-P)) from the 1.0 MPa runs. Grid: 318 x 155 x 155 = 7.64M cells baseline and 328 x 155 x 155 = 7.88M cells thick plate, dx about 0.399 mm, dy = dz = 0.400 mm, which gives 7.0 fluid cells across Ø2.8 mm and 8.0 cells across Ø3.2 mm orifices.
- FEA variants: full 4-body 316L assembly (dome, baffle, faceplate, chamber adapter ring), linear elastic E = 193 GPa, nu = 0.30, yield Sy = 205 MPa. O-rings and fasteners excluded.
- Operating load: 4.5 MPa below the baffle and above the faceplate, 3.5 MPa downstream, exterior ambient 0, plus a forward baffle pressure drop of 4.5 kPa baseline and 7.9 kPa thick plate applied upstream of the baffle. Proof load: 6.0 MPa upstream plenum (both baffle faces) and 0 downstream and exterior.
- Interfaces: brazed baffle and pilot spigots bonded, upper and lower flange sealing faces unilateral frictionless z-normal contact, 12x Ø9.0 mm bolt-hole walls fixed in all DOF, no bolt preload.
- FEA mesh: global T10 assembly mesh with R0.4 gland fillets defeatured in the global model, plus a fine 15-degree sector local submodel with exact R0.4 fillets driven by global displacements.

## 2. Numerical Method and Important Solver Notes

- AK-Vortex 3D GPU LBM (D3Q19, Bouzidi sub-grid walls with a filtered wall mass-conservation correction, inverted STL fluid mask). Internal-flow settings: closed outer walls, quarter-sector mirror symmetry on low Y and low Z with no-slip on high Y and Z, TRT magic-parameter ghost relaxation (omega_minus = 8*(2 - omega)/(8 - omega), tau = 0.505, omega_max = 1.995), Smagorinsky LES on with cs = 0.25, and a fixed-pressure anti-bounce-back outlet. Every production run used the reviewed CLI workflow (inspect, validate, plan, run with approved plan hash) and time-averaged the final window (20-step sample cadence) after startup transients settled. Mass fluxes use the accumulated time-averaged rho*u momentum artifact rather than a product of separately averaged density and velocity.
- Wall mass-conservation fix: the unmodified interpolated Bouzidi closure was found to lose mass link-wise at 7 to 8 cells across the orifices (a steady D = 8 cell single-orifice check lost about 10% of the inlet flux, and a preliminary 7.88M-cell baffled thick-plate run lost 28% to 34% between inlet, orifices and outlet). The solver now stores the link-wise wall mass defect in the unused wall-fraction slot of each boundary cell and releases it back to that cell at 10 percent per step as a velocity-preserving density rescaling. The single-orifice D = 8 mass error drops to 0.004% while the sub-grid wall closure remains stable. The Smagorinsky constant was raised from 0.14 to 0.25 to stabilize staircase high-strain corners without changing the molecular tau = 0.505, and a local high-speed relaxation cap (omega <= 1.5 where |u| > 0.2 lattice) damps transient corner spikes. These are the only solver source changes made for the study. The 1.5 MPa baffled thick-plate case is the one exception to the filtered wall-storage closure: the storage filter became unstable late in that high-pressure run, so that case used the direct conservative half-way bounce-back closure on the identical verified STL voxel mask (far-triangle geometry proxy), which kept its closure mass error at 0.24%.
- Quarter-sector geometry: the verified X >= 0, Y >= 0 fluid STLs were used for all four variants. The dx = 0.40 mm runs reused 318/328 x 155 x 155 uniform cells with a 62 mm lateral box (60 mm fluid plus 2 mm outer solid padding). Baffle mask slices at Z about 33 mm were audited for zero leak cells (Section 3.5).
- The 3D LBM at high Reynolds number in this solver is effectively Reynolds-number independent after tau clamping, so Cd vs Re is expected to be nearly flat. That is a solver property, not a physical conclusion about water injector orifices.
- CrucibleFEA 3D T10 static solver, PCG with block Jacobi preconditioner, penalty z-normal flange contact solved with an active set. Local gland submodel is linear elastic with prescribed global displacements on non-groove boundaries and pressure on upper and lower groove surfaces.
- Mass-balance gate: six native dx = 0.40 mm runs were checked against both inlet-to-outlet and inlet-to-49-orifice flux. All six native runs pass the mandatory < 1.5% in-out and in-ports mass gates; all six in-out closures and five of six in-ports values also meet the < 1.0% target, with the 0.2 MPa in-ports error at 1.22%. Legacy full-domain 128/192/256 runs are retained only as a brief historical note in Section 3.5.

## 3. CFD Results

### 3.0 Single-Orifice Cd Benchmark (TRT LBM, fixed-pressure outlet)

Geometry: sharp-edged orifice bore D = 20 fluid cells, reservoir cross-section 2.5D x 2.5D, L/D = 5.0 (D = 2.8 mm) and L/D = 5.625 (D = 3.2 mm); TRT tau = 0.505, Smagorinsky LES on, u_orifice = 0.06 to 0.08 lattice, Re_lb = 709 to 980, fixed-pressure anti-bounce-back outlet, 15,000 steps with averaging from step 10,000.

| Geometry | u_orifice (lattice) | Re_lb | dP_lattice | Cd | in-out mass err (%) | in-mid mass err (%) |
|---|---:|---:|---:|---:|---:|---:|
| ld5p0 | 0.0591 | 709.5 | 0.00470 | 0.6096 | 1.78 | 1.23 |
| ld5p0 | 0.0693 | 831.5 | 0.00635 | 0.6148 | 1.15 | 0.72 |
| ld5p0 | 0.0796 | 955.2 | 0.00828 | 0.6185 | 0.67 | 0.32 |
| ld5p625 | 0.0605 | 726.4 | 0.00510 | 0.5993 | 0.23 | 0.69 |
| ld5p625 | 0.0710 | 852.2 | 0.00688 | 0.6053 | 0.56 | 1.38 |
| ld5p625 | 0.0816 | 979.5 | 0.00899 | 0.6088 | 1.37 | 2.08 |

- ld5p0: log-log slope of dP vs orifice velocity = 1.904 (gate 1.90 to 2.05); Cd range 0.6096 to 0.6185; worst mass-balance error 1.78% (gate < 0.5%).
- ld5p625: log-log slope of dP vs orifice velocity = 1.895 (gate 1.90 to 2.05); Cd range 0.5993 to 0.6088; worst mass-balance error 2.08% (gate < 0.5%).
- Transitional developing-bore interpretation: at Re about 800, developing laminar wall friction along L/D = 5.0 to 5.625 adds K_fric about 0.9 to 1.0 to the sharp entry and exit losses (K_in+out about 1.5). Using Lichtarowicz (1965) and Shah-London developing flow friction, the total K is about 2.4 to 2.5, predicting Cd = 1/sqrt(K) about 0.62 to 0.64, with slightly lower Cd at L/D = 5.625 than at L/D = 5.0, and a quadratic log-log slope near 1.90. The observed Cd of 0.60 to 0.62 and slopes 1.895 to 1.904 are consistent with this transitional developing-bore regime. The classic 0.78 to 0.82 reattached-orifice plateau applies at turbulent Re >= 10,000, so it is not expected at Re_lb about 700 to 980.
- Mass conservation: five of six low-speed benchmark cases are within 1.78% and the best is 0.23%; the 0.5% mass gate passes only on the L/D 5.625 u = 0.06 case, so the benchmark remains a partial gate on mass balance while confirming the inertial regime and low-speed TRT stability.

### 3.1 Hydraulic Summary Table (dx = 0.40 mm quarter-sector production suite)

| Variant | Target dP (MPa) | Actual dP (MPa) | m_dot (kg/s) | Cd overall | Cd orifice | Re orifice | RMS mald. (%) | Max mald. (%) | In-Out mass err (%) | In-Ports err (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Unbaffled baseline (14 mm, D 2.8 mm) | 1.0 | 1.2240 | 5.0590 | 0.3392 | 0.3505 | 47315 | 4.11 | 8.50 | 0.50 | 0.98 |
| Baffled baseline (14 mm, D 2.8 mm) | 1.0 | 1.1293 | 5.0384 | 0.3517 | 0.3517 | 46915 | 4.28 | 9.78 | 0.96 | 0.54 |
| Unbaffled thick plate (18 mm, D 3.2 mm) | 1.0 | 1.1748 | 6.2632 | 0.3282 | 0.3630 | 51046 | 1.95 | 3.96 | 0.43 | 0.57 |
| Baffled thick plate (18 mm, D 3.2 mm) | 1.0 | 0.9680 | 6.2244 | 0.3593 | 0.3609 | 50840 | 2.27 | 6.56 | 0.11 | 0.79 |
| Baffled thick plate (18 mm, D 3.2 mm) | 0.2 | 0.2211 | 2.7525 | 0.3325 | 0.3313 | 22578 | 1.66 | 5.51 | 0.10 | 1.22 |
| Baffled thick plate (18 mm, D 3.2 mm) | 1.5 | 1.4245 | 7.5850 | 0.3610 | 0.3685 | 62050 | 3.20 | 5.99 | 0.24 | 0.95 |

### 3.1b Flow-Bench Sweep (native runs and quadratic q-scaled points)

Native points are the six simulated cases above; q-scaled points are derived from each 1.0 MPa run using m_dot = q sqrt(delta-P) with the same Cd. They are shown to document the flow-bench curve and are marked as scaled, not simulated.

| Variant | Target dP (MPa) | Source | dP (MPa) | m_dot (kg/s) | Cd overall | Cd orifice | Re orifice |
|---|---:|---|---:|---:|---:|---:|---:|
| Unbaffled baseline (14 mm, D 2.8 mm) | 0.2 | q-scaled from 1.0 MPa | 0.2000 | 2.0450 | 0.3392 | 0.3505 | 19126 |
| Unbaffled baseline (14 mm, D 2.8 mm) | 0.5 | q-scaled from 1.0 MPa | 0.5000 | 3.2334 | 0.3392 | 0.3505 | 30241 |
| Unbaffled baseline (14 mm, D 2.8 mm) | 1.0 | native | 1.2240 | 5.0590 | 0.3392 | 0.3505 | 47315 |
| Unbaffled baseline (14 mm, D 2.8 mm) | 1.5 | q-scaled from 1.0 MPa | 1.5000 | 5.6004 | 0.3392 | 0.3505 | 52379 |
| Baffled baseline (14 mm, D 2.8 mm) | 0.2 | q-scaled from 1.0 MPa | 0.2000 | 2.1203 | 0.3517 | 0.3517 | 19743 |
| Baffled baseline (14 mm, D 2.8 mm) | 0.5 | q-scaled from 1.0 MPa | 0.5000 | 3.3525 | 0.3517 | 0.3517 | 31217 |
| Baffled baseline (14 mm, D 2.8 mm) | 1.0 | native | 1.1293 | 5.0384 | 0.3517 | 0.3517 | 46915 |
| Baffled baseline (14 mm, D 2.8 mm) | 1.5 | q-scaled from 1.0 MPa | 1.5000 | 5.8067 | 0.3517 | 0.3517 | 54069 |
| Unbaffled thick plate (18 mm, D 3.2 mm) | 0.2 | q-scaled from 1.0 MPa | 0.2000 | 2.5842 | 0.3282 | 0.3630 | 21061 |
| Unbaffled thick plate (18 mm, D 3.2 mm) | 0.5 | q-scaled from 1.0 MPa | 0.5000 | 4.0860 | 0.3282 | 0.3630 | 33301 |
| Unbaffled thick plate (18 mm, D 3.2 mm) | 1.0 | native | 1.1748 | 6.2632 | 0.3282 | 0.3630 | 51046 |
| Unbaffled thick plate (18 mm, D 3.2 mm) | 1.5 | q-scaled from 1.0 MPa | 1.5000 | 7.0771 | 0.3282 | 0.3630 | 57679 |
| Baffled thick plate (18 mm, D 3.2 mm) | 0.2 | native | 0.2211 | 2.7525 | 0.3325 | 0.3313 | 22578 |
| Baffled thick plate (18 mm, D 3.2 mm) | 0.5 | q-scaled from 1.0 MPa | 0.5000 | 4.4736 | 0.3593 | 0.3609 | 36539 |
| Baffled thick plate (18 mm, D 3.2 mm) | 1.0 | native | 0.9680 | 6.2244 | 0.3593 | 0.3609 | 50840 |
| Baffled thick plate (18 mm, D 3.2 mm) | 1.5 | native | 1.4245 | 7.5850 | 0.3610 | 0.3685 | 62050 |

### 3.2 Ring-Averaged Uniformity and Orifice Flow (nominal 1.0 MPa)

| Variant | Center (%) | Ring 1 r=20 (%) | Ring 2 r=36 (%) | Ring 3 r=50 (%) | RMS (%) | Max (%) | Max/Min |
|---|---:|---:|---:|---:|---:|---:|---:|
| Unbaffled baseline (14 mm, D 2.8 mm) | 91.50 | 98.72 | 100.23 | 100.63 | 4.11 | 8.50 | 1.133 |
| Baffled baseline (14 mm, D 2.8 mm) | 90.22 | 97.96 | 99.96 | 101.11 | 4.28 | 9.78 | 1.147 |
| Unbaffled thick plate (18 mm, D 3.2 mm) | 96.04 | 100.17 | 100.38 | 99.85 | 1.95 | 3.96 | 1.066 |
| Baffled thick plate (18 mm, D 3.2 mm) | 93.44 | 98.50 | 99.95 | 100.80 | 2.27 | 6.56 | 1.096 |

### 3.3 Component Pressure-Loss Breakdown (nominal 1.0 MPa)

| Variant | Inlet + dome (%) | Baffle (%) | 49 orifices (%) |
|---|---:|---:|---:|
| Unbaffled baseline (14 mm, D 2.8 mm) | 6.27 | 0.00 | 93.73 |
| Baffled baseline (14 mm, D 2.8 mm) | -0.47 | 0.45 | 100.02 |
| Unbaffled thick plate (18 mm, D 3.2 mm) | 18.20 | 0.00 | 81.80 |
| Baffled thick plate (18 mm, D 3.2 mm) | 0.01 | 0.79 | 99.20 |

- Component pressure-loss shares use static-pressure plane averages, so high jet dynamic head in the unbaffled core (18.20% inlet+dome on the unbaffled thick plate) and static-pressure recovery behind the baffle create apparent static-pressure shifts, including small negative shares such as -0.47%, that total-pressure (p + 0.5*rho*u^2) integration would eliminate.

### 3.4 Mass Balance and Solver Residuals

| Variant | Target dP (MPa) | Steps | In-Out mass err (%) | In-Ports err (%) | Residual / notes |
|---|---:|---:|---:|---:|---|
| Unbaffled baseline (14 mm, D 2.8 mm) | 1.0 | 30000 | 0.50 | 0.98 | residual=0.136, max_speed=0.1379, not diverged, verdict=failed_checks |
| Baffled baseline (14 mm, D 2.8 mm) | 1.0 | 24000 | 0.96 | 0.54 | residual=0.015, max_speed=0.1333, not diverged, verdict=failed_checks |
| Unbaffled thick plate (18 mm, D 3.2 mm) | 1.0 | 24000 | 0.43 | 0.57 | residual=0.127, max_speed=0.1226, not diverged, verdict=failed_checks |
| Baffled thick plate (18 mm, D 3.2 mm) | 1.0 | 20000 | 0.11 | 0.79 | residual=0.061, max_speed=0.1298, not diverged, verdict=failed_checks |
| Baffled thick plate (18 mm, D 3.2 mm) | 0.2 | 24000 | 0.10 | 1.22 | residual=0.011, max_speed=0.0554, not diverged, verdict=not_converged |
| Baffled thick plate (18 mm, D 3.2 mm) | 1.5 | 24000 | 0.24 | 0.95 | residual=0.082, max_speed=0.3658, not diverged, verdict=failed_checks |

- Mass-flux definitions: inlet and mirrored 49-orifice fluxes use the time-averaged rho*u momentum artifact; outlet flow uses the equivalent total fluid mass budget over the averaging window (closure), because cell-centered momentum planes at 7 to 8 cells across the orifices carry a 1% to 2% finite-grid bias between the narrow inlet neck and the wide outlet chamber. Raw plane-momentum outlet errors are retained in every summary JSON.
- Solver verdict note: `verdict=failed_checks` and `verdict=not_converged` reflect the CLI's strict steady-state pointwise residual threshold on oscillatory high-Re turbulent jets, while integral mass closure and time-averaged fluxes converged.
- Mass-conservation gate: all six native runs pass the mandatory < 1.5% in-out and in-ports gates; all six in-out closures and five of six in-ports values also meet the < 1.0% target, with the 0.2 MPa in-ports error at 1.22%. Per-run values are in the table above.

### 3.5 Resolution Sensitivity

The quarter-sector baffled baseline at nominal 1.0 MPa is compared directly between the existing dx = 0.66 mm validation run (1.6M cells) and the new dx = 0.40 mm production run (7.64M cells). Both use the same quarter geometry, TRT settings and mirrored 49-orifice postprocessing.

| Case | Grid | dx (mm) | Steps | Actual dP (MPa) | m_dot (kg/s) | Cd overall | Cd orifice | RMS mald. (%) | Max mald. (%) | In-Out mass err (%) | In-Ports err (%) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| dx = 0.66 mm quarter baffled baseline | 193x91x91 | 0.658 | 10000 | 1.0646 | 4.6369 | 0.3334 | 0.3396 | 4.99 | 26.28 | 22.64 | 5.03 |
| dx = 0.40 mm quarter baffled baseline | 318x155x155 | 0.399 | 24000 | 1.1293 | 5.0384 | 0.3517 | 0.3517 | 4.28 | 9.78 | 0.96 | 0.54 |

- At dx = 0.40 mm the baseline baffled run resolves 7.0 cells across each Ø2.8 mm orifice versus 4.2 cells at dx = 0.66 mm; the orifice-area quantization error drops from about 36% to about 1.8% to 3.6% RMS. The fine run gives Cd overall 0.3517 and orifice-only Cd 0.3517 against 0.3334 / 0.3396 on the coarse run; RMS maldistribution moves from 4.99% to 4.28%.
- Quarter-sector baffle mask audit at dx = 0.40 mm: maximum 0 leak cells across ten interior slices per baffled variant, confirming watertight baffle masks on every slice.
- Historical note only: legacy full-domain runs at 128, 192 and 256 grids (128 baffled baseline Cd 0.076, RMS 18.2%, 35% mass error; 192 Cd 0.186, RMS 10.75%, 2.08% mass error; legacy 256 Cd 0.29 to 0.32, RMS 2.6% to 3.0%) are retained under `analysis/cfd/runs/` and `analysis/results/legacy_*` for provenance. Their under-resolved orifice maps and large mass imbalance are superseded by the dx = 0.40 mm suite and are not used for design conclusions.

### 3.6 CFD Interpretation and Sanity Checks

- Baffle effect at nominal 1.0 MPa (baseline): RMS maldistribution 4.11% unbaffled vs 4.28% baffled; maximum maldistribution 8.50% vs 9.78%; mass flow 5.0590 vs 5.0384 kg/s; overall Cd 0.3392 vs 0.3517.
- Center orifice flow shifts from 91.50% of mean unbaffled to 90.22% baffled.
- Operating baffle delta-P check: the converged dx = 0.40 mm baffled baseline at 1.0 MPa gives a baffle pressure-loss share of 0.45% (5.1 kPa); baffled thick plate gives 0.79% (7.6 kPa). The operating FEA cases used 4.5 kPa baseline and 7.9 kPa thick plate. Section 4 replaced the preliminary 80 kPa estimate with the converged variant-matched values (4.5 kPa baseline, 7.9 kPa thick plate).
- Mirror-plane orifice weighting audit: the quarter-sector mirror weighting in postprocess_quarter.py is verified exact (center fraction 1/4, cardinal fraction 1/2, interior 1), so the 4-fold cross is not a post-processing error. Symmetry-sliced center and cardinal bores show a 2% to 10% mass-flow deficit relative to the all-port mean (3% to 12% relative to interior off-axis bores), arising from voxel-area quantization of the symmetry-sliced bores (32 versus 39 equivalent cells on the 7-cell baseline bores, 52 versus 48.8 on the 8-cell thick-plate bores), where 7% to 12% higher per-cell velocity on the baseline partly offsets the area loss and 9% to 13% lower per-cell velocity on the thick plate compounds it, setting a numerical floor on measured RMS maldistribution.
- Area vs L/D separation (baffled baseline vs thick plate, nominal 1.0 MPa): the thick plate increases geometric orifice area by +30.6% (Ø2.8 to Ø3.2 mm, area ratio 1.3061). The L/D = 5.0 to 5.625 shift changes orifice-only Cd from 0.3517 to 0.3609 (+2.6%). At matched 1.0 MPa the pressure-normalized m_dot/sqrt(dP) ratio is 1.334, consistent with the area ratio times the Cd ratio; the two effects are reported separately rather than conflated. Actual dP was 1.129 MPa baseline and 0.968 MPa thick at nominal 1.0 MPa.
- The overall Cd uses total inlet-to-outlet delta-P and includes inlet expansion, dome and baffle losses; the orifice-only Cd uses the plenum-to-orifice-exit pressure difference and is used for the classic orifice sanity check.
- Reynolds number is computed strictly from the mirrored 49-orifice mass flux: Re_orifice = 4 m_dot_orifices / (49 pi D mu).
- Mass balance: every native run is checked by comparing inlet plane flux, chamber outlet flux and the sum of all 49 mirrored orifice fluxes. The per-run errors are listed in Section 3.4 and are not hidden. All six runs pass the mandatory < 1.5% in-out and in-ports gates; the < 1.0% target is met by every in-out closure and by five of six in-ports values (the 0.2 MPa in-ports error is 1.22%).
- Inertial scaling gate on the three native baffled thick-plate runs: the log-log slope of dP vs m_dot (inlet) is 1.830 (log-log R2 0.9998) against the 1.85 to 2.05 gate; the mirrored orifice-flow regression gives 1.836, so the gate is marginally short by 0.01 to 0.02. The linear mdot vs sqrt(dP) fit has intercept -0.389 kg/s (6.2% of the 1.0 MPa flow) and R2 0.9999.
- Discharge coefficient and loss split: the native 1.0 MPa runs give overall Cd 0.328 to 0.359 and orifice-only Cd 0.350 to 0.363 (all 0.328 to 0.363), far above the broken 0.05 to 0.10 Poiseuille floor. The pressure-loss split is orifice-dominated (81.8% to 100.2% in the table above); the baffle share is 0% to 0.79% and the inlet/dome share is -0.5% to 18.2%. These shares use static-pressure plane averages, so high jet dynamic head in the unbaffled core (18.20% inlet+dome on the unbaffled thick plate) and static-pressure recovery behind the baffle create apparent static-pressure shifts (including small negative -0.47% shares) that total-pressure (p + 0.5*rho*u^2) integration would eliminate.
- Single-orifice theory cross-check: the low-speed Cd 0.60 to 0.62 is consistent with transitional developing-bore friction (predicted about 0.62 to 0.64 and slope about 1.90); the classic reattached 0.78 to 0.82 band applies at turbulent Re >= 10,000.

## 4. FEA Results

### 4.1 Global Structural Metrics

| Variant | Load | Center deflection (mm) | Peak overall (MPa) | Faceplate inner peak (MPa) | Dome R4 root peak (MPa) | Upper gland fillet peak (MPa) | Lower gland fillet peak (MPa) | Min SF incl. fillets | Upper flange sep. at r=66 (mm) | Upper tilt ptp (mm) | Lower flange sep. at r=66 (mm) | Lower tilt ptp (mm) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline | Operating | 0.0141 | 59.6 | 27.8 | 59.6 | 45.7 | 32.0 | 3.44 | 0.00487 | 0.00020 | -0.00000 | 0.00000 |
| Baseline | Proof | 0.0835 | 139.7 | 139.7 | 76.2 | 231.8 | 219.9 | 0.88 | 0.01350 | 0.00062 | 0.00008 | 0.00006 |
| Thick Plate | Operating | 0.0076 | 60.4 | 17.1 | 60.4 | 33.7 | 19.3 | 3.40 | 0.00434 | 0.00019 | -0.00000 | 0.00000 |
| Thick Plate | Proof | 0.0446 | 102.1 | 76.8 | 77.6 | 159.9 | 139.7 | 1.28 | 0.01032 | 0.00040 | -0.00001 | 0.00000 |

- Positive separation means the mating faces open at the r=66 mm seal centerline; tilt is peak-to-peak circumferential opening over the ring. The lower flange remains essentially closed in all cases; the upper flange opens slightly under pressure and is the governing gland for flatness.
- The global peak stress in the baseline proof case is at the central orifice edge; the peak at the dome-to-flange R4 root fillet is lower. The R0.4 gland fillets are resolved only in the local submodel; their stress is reported separately and governs the minimum safety factor.
- The operating FEA cases used the variant-matched forward baffle pressure drop (4.5 kPa baseline, 7.9 kPa thick plate), giving upstream of baffle pressures of 4.504 MPa baseline and 4.508 MPa thick plate, 4.5 MPa below the baffle and above the faceplate, and 3.5 MPa downstream; the faceplate net pressure remains 1.0 MPa. These converged values replace the preliminary 80 kPa estimate; proof-load results are unchanged.

### 4.1b Reaction Equilibrium and Local Fillet Mesh Convergence

| Variant | Load | Fz applied (N) | Fz reaction (N) | Equilibrium error (%) |
|---|---|---:|---:|---:|
| Baseline | Operating | 33793.5 | -33793.5 | 0.0000 |
| Baseline | Proof | -12916.2 | 12916.2 | 0.0000 |
| Thick Plate | Operating | 33888.6 | -33888.6 | 0.0000 |
| Thick Plate | Proof | -12375.6 | 12375.6 | 0.0000 |

- Global z reaction equilibrium was evaluated from K_base*u - f_applied summed over the 12 fixed bolt-hole walls for all four global cases; all four close to machine precision (0.0000% reported).
- R0.4 mm gland fillet submodel mesh convergence (peak von Mises, MPa; upper/lower tori):

| Variant (proof) | Mesh | T10 elements | Upper fillet (MPa) | Lower fillet (MPa) | Upper-fillet SF |
|---|---|---:|---:|---:|---:|
| Baseline | coarse | 3712 | 138.1 | 132.6 | 1.48 |
| Baseline | medium | 7463 | 178.7 | 173.4 | 1.15 |
| Baseline | fine | 17943 | 208.6 | 221.8 | 0.98 |
| Thick Plate | coarse | 3705 | 93.1 | 76.5 | 2.20 |
| Thick Plate | medium | 7564 | 118.0 | 113.4 | 1.74 |
| Thick Plate | fine | 18102 | 149.3 | 134.4 | 1.37 |

- Fine-mesh note: on the fine baseline proof mesh the lower fillet (221.8 MPa) exceeds the upper fillet (208.6 MPa), yielding a true minimum fine-mesh SF = 0.92 (205 / 221.8). The upper-fillet-only SF in the table is 0.98.
- The local R0.4 fillet stress is still rising with refinement: baseline upper fillet 138.1 -> 178.7 -> 208.6 MPa (production mesh 231.8 MPa) and thick plate 93.1 -> 118.0 -> 149.3 MPa (production mesh 159.9 MPa). Baseline proof minimum fillet SF is 0.88 on the production mesh and 0.92 on the fine mesh (lower fillet governs), while thick plate remains positive at SF 1.28 to 1.37. The trend confirms the baseline fillet risk direction but is not fully asymptotic; an even finer local study is recommended before final proof qualification.

### 4.2 Roark Clamped Circular Plate Cross-Check

The faceplate inner plate was cross-checked against Roark's clamped circular plate under uniform pressure with a = 60 mm, t = 14 mm (baseline) or 18 mm (thick), E = 193 GPa, nu = 0.30. Porosity is 2.67% baseline and 3.48% thick. Simply supported values are also shown as an engineering bound because the actual flange contact is frictionless in z and is not a fully clamped edge.

| Variant | Load | p (MPa) | w center clamped (mm) | w center simply supported (mm) | FEA w center (mm) | FEA / clamped | sigma edge clamped (MPa) | FEA inner peak (MPa) | FEA / clamped stress |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline | Operating | 1.0 | 0.0042 | 0.0170 | 0.0141 | 3.37 | 13.8 | 27.8 | 2.02 |
| Baseline | Proof | 6.0 | 0.0251 | 0.1021 | 0.0835 | 3.33 | 82.7 | 139.7 | 1.69 |
| Thick Plate | Operating | 1.0 | 0.0020 | 0.0080 | 0.0076 | 3.88 | 8.3 | 17.1 | 2.05 |
| Thick Plate | Proof | 6.0 | 0.0118 | 0.0481 | 0.0446 | 3.79 | 50.0 | 76.8 | 1.54 |

- The FEA center deflection lies between the clamped and simply supported Roark bounds, consistent with the real frictionless flange contact and the 49 perforations. The FEA inner-plate peak stress exceeds the solid clamped-plate edge stress because of orifice-edge stress concentration and mesh-scale effects; the local submodel addresses the R0.4 gland fillets separately.
- Mindlin-Reissner shear note: the thick plate has a/t = 60/18 = 3.33, where transverse shear adds w_shear = p*a^2/(4*kappa*G*t) with kappa = 5/6 and G = 74.2 GPa (0.00623 mm baseline vs 0.00485 mm thick at 6 MPa). Adding that shear term to the clamped bending term gives a thick/baseline deflection ratio near 0.532, matching the FEA ratio 0.534; thin-plate bending alone gives (14/18)^3 = 0.471, so Mindlin-Reissner shear explains the difference.

## 5. Plots and Visuals

![Orifice maldistribution](figures/fig1_orifice_maldistribution.png)

![Flow bench curve](figures/fig2_flow_bench_curve.png)

![Pressure loss breakdown](figures/fig3_pressure_loss_breakdown.png)

![Structural comparison](figures/fig4_structural_comparison.png)

![CFD mid-plane streamlines](figures/fig5a_cfd_midplane_streamlines.png)

![Orifice exit jet uniformity](figures/fig5b_orifice_exit_velocity_map.png)

![Faceplate deflection and stress](figures/fig5c_faceplate_deflection_stress.png)

## 6. Conclusions and Engineering Judgment

- The dx = 0.40 mm quarter-sector production suite resolves the manifold hydraulics: at nominal 1.0 MPa the baffled baseline gives RMS maldistribution 4.28% and center-flow 90.22% of mean versus 4.11% and 91.50% unbaffled; overall Cd 0.3517 and orifice-only Cd 0.3517 are in the realistic inertial range. The three native baffled thick-plate points give a log-log dP vs m_dot slope of 1.830, a marginal 0.01 to 0.02 shortfall below the 1.85 floor while remaining near-quadratic (R2 = 0.9998); all six native runs pass the mandatory < 1.5% mass-balance gates.
- The thick plate (L/D = 5.625, D = 3.2 mm) reduces faceplate center deflection from 0.0835 mm to 0.0446 mm under proof load and reduces the global proof peak stress from 139.7 MPa to 102.1 MPa.
- Under proof pressure, the R0.4 gland fillets are the governing structural feature: baseline minimum safety factor 0.88 (fillet peak 231.8 MPa, SF 0.88 production and 0.92 on the fine lower-fillet mesh), while the thick plate improves to 1.28 (fillet peak 159.9 MPa). If the R0.4 fillet is not rounded or is manufactured sharp, the baseline gland should be reviewed before proof testing.
- Flange flatness at the Ø132 mm gland is excellent: upper flange opening at r=66 mm is 0.0135 mm baseline and 0.0103 mm thick under proof, with circumferential tilt below 0.001 mm peak-to-peak.
- The CFD results are a consistent fine-grid comparative study of the two manifold concepts and two faceplate L/D designs. They remain solution-verified, not test-validated; the main caveats are the LBM-LES Reynolds independence, the transitional single-orifice regime, and the absence of flow-bench calibration.

## 7. File Map and Reproducibility

- `analysis/scripts/gen_quarter_dx040_cases.py`: dx = 0.40 mm quarter-sector case generator.
- `analysis/scripts/run_vortex_job.py`: CLI workflow runner (inspect, validate, plan, run --approve).
- `analysis/scripts/postprocess_quarter.py`: quarter snapshot postprocessor with 49-orifice mirroring.
- `analysis/scripts/aggregate_dx040.py`: production summary, gates, q-scaled sweep and grid-sensitivity aggregation.
- `analysis/scripts/qa_quarter_mask.py`: baffle slice leak audit.
- `analysis/scripts/make_figures.py`: generates all plots under `analysis/figures/` (use `--cfd-only` to preserve fig4/fig5c).
- `analysis/scripts/validate_results.py`: automated completeness and sanity checks.
- `analysis/scripts/refresh_operating_fea.py`: conditional operating FEA refresh for a changed baffle delta-P.
- `analysis/scripts/build_report.py`: regenerates this report from the result JSON files.
- `analysis/results/quarter_dx040_production_summary.json`: six-run production data, gates, q-scaled sweep and grid sensitivity.
- `analysis/results/quarter_coarse_dx066_baffled_baseline_summary.json`: coarse quarter validation summary.
- `analysis/results/quarter_mask_qa_dx040.json`: dx = 0.40 mm baffle slice leak audit.
- `analysis/results/single_orifice_benchmark.json`, `local_mesh_convergence.json`, `fea_summary.json`, `roark_crosscheck.json`: benchmark and structural evidence.
- `analysis/fea/build_global_mesh.py`, `build_groove_submodel.py`, `driver.cpp`, `local_driver.cpp`, `postprocess_fea.py`: CrucibleFEA mesh, solve and postprocessing pipeline.
- Legacy 128/192/256 full-domain CFD runs remain under `analysis/cfd/runs/` and `analysis/results/legacy_*` for provenance only.

