# CFD and FEA Analysis Report: Liquid Rocket Injector Plate and Manifold (Rev B3)

This report documents cold-flow CFD (AK-Vortex) and pressure-vessel static FEA (CrucibleFEA) of the Rev B3 injector geometry. All raw cases, scripts, meshes, solver outputs, plots and JSON summaries are stored under `analysis/`.

## 1. Scope, Geometry and Load Cases

- CAD geometry: `rocket_injector_baseline.sc` (14 mm plate, 49 x Ø2.8 mm orifices, L/D = 5.0) and `rocket_injector_thick_plate.sc` (18 mm plate, 49 x Ø3.2 mm orifices, L/D = 5.625).
- CFD variants: baffled and unbaffled fluid domains, baseline and thick plate, with cold water at rho = 998 kg/m³, mu = 1.002e-3 Pa s, isothermal, single phase, no cavitation.
- CFD matrix: nominal total delta-P targets 0.2, 0.5, 1.0 and 1.5 MPa from the Ø32.0 mm inlet neck to the chamber outlet. Because of shared GPU contention, the full 16-run matrix was run at the approved fallback 128-class grid (about 2.0M cells, dx about 0.99 mm) with 10,000 LBM steps per run, plus a 192-grid test and the legacy 256-grid baseline outputs as resolution checks. A velocity inlet is back-solved per target using the measured loss coefficient, and the physical Reynolds number is reported for each point.
- FEA variants: full 4-body 316L assembly (dome, baffle, faceplate, chamber adapter ring), linear elastic E = 193 GPa, nu = 0.30, yield Sy = 205 MPa. O-rings and fasteners excluded.
- Operating load: 4.5 MPa below the baffle and above the faceplate, 3.5 MPa downstream, exterior ambient 0, plus an 80 kPa forward baffle pressure-loss estimate (from a preliminary 256-grid run) applied upstream of the baffle. Proof load: 6.0 MPa upstream plenum (both baffle faces) and 0 downstream and exterior.
- Interfaces: brazed baffle and pilot spigots bonded, upper and lower flange sealing faces unilateral frictionless z-normal contact, 12x Ø9.0 mm bolt-hole walls fixed in all DOF, no bolt preload.
- FEA mesh: global T10 assembly mesh with R0.4 gland fillets defeatured in the global model, plus a fine 15-degree sector local submodel with exact R0.4 fillets driven by global displacements.

## 2. Numerical Method and Important Solver Notes

- AK-Vortex 3D GPU LBM (D3Q19, Bouzidi sub-grid walls, inverted STL fluid mask). Solver remediation in this pass: closed side walls are enforced for internal_flow cases, TRT uses the magic-parameter ghost relaxation omega_minus = 8(2-omega)/(8-omega), a fixed-density anti-bounce-back outlet replaces the zero-gradient/copy outlet, and quarter-sector mirror mode plus a disable-LES switch are implemented. The single-orifice benchmark uses tau = 0.505, TRT, Smagorinsky LES, D = 20 cells across the bore and the fixed-pressure outlet.
- Quarter-sector geometry: quarter fluid STLs (X >= 0, Y >= 0, exact 90-degree symmetry) were generated from the locked fluid STEP exports; a coarse dx = 0.66 mm quarter baffled-baseline validation completed with zero NaN and a sealed baffle mask (zero leak cells on interior baffle slices). The target dx = 0.30 to 0.35 mm quarter-sector 16-case production matrix and dx = 0.45 mm grid check are generated/scripted but were not completed at this compute budget; the 128-grid matrix below remains the only full 4x4 hydraulic table and is superseded pending that run.
- The 3D LBM at high Reynolds number in this solver is effectively Reynolds-number independent after tau clamping, so Cd vs Re is expected to be nearly flat. That is a solver property, not a physical conclusion about water injector orifices.
- CrucibleFEA 3D T10 static solver, PCG with block Jacobi preconditioner, penalty z-normal flange contact solved with an active set. Local gland submodel is linear elastic with prescribed global displacements on non-groove boundaries and pressure on upper and lower groove surfaces.
- Limitation: the 128-grid production runs are 10,000-step transient LBM runs on a coarse grid with 23% to 36% in-out mass imbalance; the new TRT single-orifice benchmark and quarter-sector coarse validation are reported below, but the target high-resolution quarter-sector production matrix remains pending.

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
- Gate status: quadratic scaling is at the edge of the 1.90 to 2.05 gate (L/D 5.0: 1.904; L/D 5.625: 1.895, marginally low); Cd lies in the classic short/unreattached 0.60 to 0.62 band rather than the 0.78 to 0.82 reattached band; mass conservation passes < 0.5% on the L/D 5.625 u=0.06 case (0.23%) but not on all six runs. The benchmark confirms the inertial quadratic regime and low-speed TRT stability, but it does not yet demonstrate the classic reattached Cd at L/D 5 to 5.625; that remains an open validation item.

### 3.1 Hydraulic Summary Table (128-grid matrix, coarse-grid fallback; superseded pending quarter fine matrix)

| Variant | Target dP (MPa) | Actual dP (MPa) | m_dot (kg/s) | Cd overall | Cd orifice | Re orifice | RMS mald. (%) | Max mald. (%) | In-Out mass err (%) | In-Ports err (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Unbaffled baseline (14 mm, D 2.8 mm) | 0.2 | 0.5024 | 0.4702 | 0.0492 | 0.0493 | 4736 | 18.41 | 34.43 | 28.05 | 8.74 |
| Unbaffled baseline (14 mm, D 2.8 mm) | 0.5 | 0.7970 | 0.7397 | 0.0615 | 0.0616 | 7486 | 18.36 | 34.39 | 29.11 | 9.26 |
| Unbaffled baseline (14 mm, D 2.8 mm) | 1.0 | 1.2870 | 1.1758 | 0.0769 | 0.0771 | 12006 | 18.22 | 34.28 | 31.00 | 10.25 |
| Unbaffled baseline (14 mm, D 2.8 mm) | 1.5 | 1.3911 | 1.2662 | 0.0796 | 0.0798 | 12956 | 18.18 | 34.25 | 31.44 | 10.48 |
| Baffled baseline (14 mm, D 2.8 mm) | 0.2 | 0.5149 | 0.4668 | 0.0483 | 0.0484 | 4843 | 18.41 | 34.42 | 31.93 | 12.01 |
| Baffled baseline (14 mm, D 2.8 mm) | 0.5 | 0.8168 | 0.7343 | 0.0603 | 0.0605 | 7655 | 18.35 | 34.37 | 33.01 | 12.56 |
| Baffled baseline (14 mm, D 2.8 mm) | 1.0 | 1.3534 | 1.1956 | 0.0762 | 0.0765 | 12589 | 18.19 | 34.25 | 35.20 | 13.69 |
| Baffled baseline (14 mm, D 2.8 mm) | 1.5 | 1.4260 | 1.2564 | 0.0781 | 0.0783 | 13248 | 18.17 | 34.23 | 35.51 | 13.85 |
| Unbaffled thick plate (18 mm, D 3.2 mm) | 0.2 | 0.4942 | 0.8234 | 0.0665 | 0.0668 | 6999 | 11.88 | 30.24 | 22.80 | 4.88 |
| Unbaffled thick plate (18 mm, D 3.2 mm) | 0.5 | 0.7859 | 1.2970 | 0.0831 | 0.0834 | 11082 | 11.84 | 30.14 | 23.67 | 5.43 |
| Unbaffled thick plate (18 mm, D 3.2 mm) | 1.0 | 1.2531 | 2.0307 | 0.1030 | 0.1035 | 17508 | 11.76 | 29.86 | 25.11 | 6.39 |
| Unbaffled thick plate (18 mm, D 3.2 mm) | 1.5 | 1.3736 | 2.2146 | 0.1073 | 0.1078 | 19138 | 11.73 | 29.77 | 25.49 | 6.64 |
| Baffled thick plate (18 mm, D 3.2 mm) | 0.2 | 0.5075 | 0.8179 | 0.0652 | 0.0656 | 7163 | 11.89 | 30.28 | 26.53 | 8.05 |
| Baffled thick plate (18 mm, D 3.2 mm) | 0.5 | 0.8070 | 1.2883 | 0.0815 | 0.0819 | 11340 | 11.86 | 30.18 | 27.41 | 8.61 |
| Baffled thick plate (18 mm, D 3.2 mm) | 1.0 | 1.3231 | 2.0707 | 0.1022 | 0.1028 | 18402 | 11.78 | 29.89 | 29.00 | 9.66 |
| Baffled thick plate (18 mm, D 3.2 mm) | 1.5 | 1.4106 | 2.1994 | 0.1052 | 0.1058 | 19579 | 11.76 | 29.83 | 29.28 | 9.85 |

### 3.2 Ring-Averaged Uniformity and Orifice Flow (nominal 1.0 MPa)

| Variant | Center (%) | Ring 1 r=20 (%) | Ring 2 r=36 (%) | Ring 3 r=50 (%) | RMS (%) | Max (%) | Max/Min |
|---|---:|---:|---:|---:|---:|---:|---:|
| Unbaffled baseline (14 mm, D 2.8 mm) | 92.83 | 91.50 | 87.73 | 111.31 | 18.22 | 34.28 | 1.891 |
| Baffled baseline (14 mm, D 2.8 mm) | 92.74 | 91.49 | 87.77 | 111.30 | 18.19 | 34.25 | 1.890 |
| Unbaffled thick plate (18 mm, D 3.2 mm) | 93.24 | 97.79 | 110.07 | 94.31 | 11.76 | 29.86 | 1.441 |
| Baffled thick plate (18 mm, D 3.2 mm) | 92.78 | 97.70 | 110.10 | 94.33 | 11.78 | 29.89 | 1.441 |

### 3.3 Component Pressure-Loss Breakdown (nominal 1.0 MPa)

| Variant | Inlet + dome (%) | Baffle (%) | 49 orifices (%) |
|---|---:|---:|---:|
| Unbaffled baseline (14 mm, D 2.8 mm) | 0.45 | 0.00 | 99.55 |
| Baffled baseline (14 mm, D 2.8 mm) | 0.45 | 0.18 | 99.37 |
| Unbaffled thick plate (18 mm, D 3.2 mm) | 0.85 | 0.00 | 99.15 |
| Baffled thick plate (18 mm, D 3.2 mm) | 0.81 | 0.34 | 98.85 |

### 3.4 Mass Balance and Solver Residuals

| Variant | Target dP (MPa) | Steps | In-Out mass err (%) | In-Ports err (%) | Residual / notes |
|---|---:|---:|---:|---:|---|
| Unbaffled baseline (14 mm, D 2.8 mm) | 0.2 | 10000 | 28.05 | 8.74 | residual=0.001, max_speed=0.0141, diverged=False |
| Unbaffled baseline (14 mm, D 2.8 mm) | 0.5 | 10000 | 29.11 | 9.26 | residual=0.001, max_speed=0.0222, diverged=False |
| Unbaffled baseline (14 mm, D 2.8 mm) | 1.0 | 10000 | 31.00 | 10.25 | residual=0.002, max_speed=0.0356, diverged=False |
| Unbaffled baseline (14 mm, D 2.8 mm) | 1.5 | 10000 | 31.44 | 10.48 | residual=0.002, max_speed=0.0384, diverged=False |
| Baffled baseline (14 mm, D 2.8 mm) | 0.2 | 10000 | 31.93 | 12.01 | residual=0.000, max_speed=0.0144, diverged=False |
| Baffled baseline (14 mm, D 2.8 mm) | 0.5 | 10000 | 33.01 | 12.56 | residual=0.000, max_speed=0.0227, diverged=False |
| Baffled baseline (14 mm, D 2.8 mm) | 1.0 | 10000 | 35.20 | 13.69 | residual=0.000, max_speed=0.0373, diverged=False |
| Baffled baseline (14 mm, D 2.8 mm) | 1.5 | 10000 | 35.51 | 13.85 | residual=0.000, max_speed=0.0393, diverged=False |
| Unbaffled thick plate (18 mm, D 3.2 mm) | 0.2 | 10000 | 22.80 | 4.88 | residual=0.001, max_speed=0.0214, diverged=False |
| Unbaffled thick plate (18 mm, D 3.2 mm) | 0.5 | 10000 | 23.67 | 5.43 | residual=0.002, max_speed=0.0340, diverged=False |
| Unbaffled thick plate (18 mm, D 3.2 mm) | 1.0 | 10000 | 25.11 | 6.39 | residual=0.001, max_speed=0.0537, diverged=False |
| Unbaffled thick plate (18 mm, D 3.2 mm) | 1.5 | 10000 | 25.49 | 6.64 | residual=0.001, max_speed=0.0587, diverged=False |
| Baffled thick plate (18 mm, D 3.2 mm) | 0.2 | 10000 | 26.53 | 8.05 | residual=0.000, max_speed=0.0220, diverged=False |
| Baffled thick plate (18 mm, D 3.2 mm) | 0.5 | 10000 | 27.41 | 8.61 | residual=0.000, max_speed=0.0348, diverged=False |
| Baffled thick plate (18 mm, D 3.2 mm) | 1.0 | 10000 | 29.00 | 9.66 | residual=0.000, max_speed=0.0565, diverged=False |
| Baffled thick plate (18 mm, D 3.2 mm) | 1.5 | 10000 | 29.28 | 9.85 | residual=0.000, max_speed=0.0601, diverged=False |

### 3.5 Resolution Sensitivity

The 128-grid production matrix is under-resolved at the 49 orifices. The table below compares the 128-grid baffled baseline at nominal 1.0 MPa against a 192-grid test and the legacy fresh 256-grid baseline snapshots stored in the AK-Vortex repository. The monotonic change in Cd, maldistribution and mass balance with grid resolution shows that the 128-grid matrix should be used for qualitative trend checks only.

| Case | Grid | Steps | Actual dP (MPa) | m_dot (kg/s) | Cd overall | RMS mald. (%) | Max mald. (%) | In-Out mass err (%) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 128 baffled baseline (nominal 1.0 MPa) | 128x124x124 | 10000 | 1.3534 | 1.1956 | 0.0762 | 18.19 | 34.25 | 35.20 |
| 192 baffled baseline (u_lat 0.02325) | 192x186x186 | 10000 | 1.3639 | 2.9345 | 0.1864 | 10.75 | 21.97 | 2.08 |
| 256 legacy baffled baseline (u_lat 0.02) | 256x248x248 | 5000 | 0.7399 | 3.7093 | 0.3199 | 2.97 | 5.63 | 9.61 |
| 256 legacy unbaffled baseline (u_lat 0.02) | 256x248x248 | 5000 | 0.8054 | 3.5303 | 0.2918 | 2.57 | 4.82 | 7.84 |

- The legacy 256-grid baseline results are the closest available reference to classic hydraulic behavior: Cd overall 0.292 to 0.320, RMS maldistribution 2.6% to 3.0%, and the baffle raises central orifice flow from 95.2% to 102.4% of mean. The 128-grid matrix loses this physics because the orifice area is severely under-resolved; the 192-grid run improves mass balance to about 2% to 3% but still gives a much higher maldistribution and lower Cd than 256.

### 3.6 CFD Interpretation and Sanity Checks

- Baffle effect at nominal 1.0 MPa (baseline): RMS maldistribution 18.22% unbaffled vs 18.19% baffled; maximum maldistribution 34.28% vs 34.25%; mass flow 1.1758 vs 1.1956 kg/s; overall Cd 0.0769 vs 0.0762.
- Center orifice flow shifts from 92.83% of mean unbaffled to 92.74% baffled.
- The 128-grid baffle pressure-loss share is only 0.18% of total delta-P, which is an under-resolved result; the operating FEA runs used a preliminary 80 kPa baffle delta-P estimate from an earlier 256-grid run instead.
- L/D and diameter effect (baffled baseline vs thick plate, nominal 1.0 MPa): m_dot 1.1956 vs 2.0707 kg/s; overall Cd 0.0762 vs 0.1022; orifice-only Cd 0.0765 vs 0.1028; Re 12589 vs 18402. Note D changes from 2.8 to 3.2 mm as well as L/D from 5.0 to 5.625, so the comparison combines both effects.
- The defined overall Cd uses total inlet-to-outlet delta-P and includes inlet expansion, dome and baffle losses; therefore it is lower than the classic single-orifice coefficient. The orifice-only Cd is calculated from the plenum-to-orifice-exit pressure difference and is used for the classic range sanity check.
- Classic sharp-edged orifice values are 0.61 to 0.65 (short/unreattached) and 0.78 to 0.82 (reattached, L/D around 5.6). The computed orifice-only Cd values in this 128-grid LBM production study are reported in Section 3.1 and compared in Figure 2; they should be judged against the coarse resolution (about 2.8 cells per baseline orifice), the resolution sensitivity table in Section 3.5, and the limited transient convergence.
- Mass balance: every run is checked by comparing inlet plane flux, chamber outlet flux and the sum of all 49 orifice fluxes. The per-run errors are listed in Section 3.4 and are not hidden. The remaining imbalance is the main quantitative limitation of the CFD dataset.

## 4. FEA Results

### 4.1 Global Structural Metrics

| Variant | Load | Center deflection (mm) | Peak overall (MPa) | Faceplate inner peak (MPa) | Dome R4 root peak (MPa) | Upper gland fillet peak (MPa) | Lower gland fillet peak (MPa) | Min SF incl. fillets | Upper flange sep. at r=66 (mm) | Upper tilt ptp (mm) | Lower flange sep. at r=66 (mm) | Lower tilt ptp (mm) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline | Operating | 0.0141 | 59.5 | 27.8 | 59.5 | 45.7 | 32.0 | 3.44 | 0.00486 | 0.00020 | -0.00000 | 0.00000 |
| Baseline | Proof | 0.0835 | 139.7 | 139.7 | 76.2 | 231.8 | 219.9 | 0.88 | 0.01350 | 0.00062 | 0.00008 | 0.00006 |
| Thick Plate | Operating | 0.0076 | 60.3 | 17.1 | 60.3 | 33.7 | 19.3 | 3.40 | 0.00433 | 0.00019 | -0.00000 | 0.00000 |
| Thick Plate | Proof | 0.0446 | 102.1 | 76.8 | 77.6 | 159.9 | 139.7 | 1.28 | 0.01032 | 0.00040 | -0.00001 | 0.00000 |

- Positive separation means the mating faces open at the r=66 mm seal centerline; tilt is peak-to-peak circumferential opening over the ring. The lower flange remains essentially closed in all cases; the upper flange opens slightly under pressure and is the governing gland for flatness.
- The global peak stress in the baseline proof case is at the central orifice edge; the peak at the dome-to-flange R4 root fillet is lower. The R0.4 gland fillets are resolved only in the local submodel; their stress is reported separately and governs the minimum safety factor.
- The operating FEA cases used a forward baffle pressure drop of 80 kPa (the preliminary 256-grid estimate; the new quarter-sector CFD did not produce a converged replacement value), giving 4.58 MPa above the baffle, 4.5 MPa below the baffle and above the faceplate, and 3.5 MPa downstream; the faceplate net pressure is 1.0 MPa.

### 4.1b Reaction Equilibrium and Local Fillet Mesh Convergence

| Variant | Load | Fz applied (N) | Fz reaction (N) | Equilibrium error (%) |
|---|---|---:|---:|---:|
| Baseline | Operating | 33893.5 | -33893.5 | 0.0000 |
| Baseline | Proof | -12916.2 | 12916.2 | 0.0000 |
| Thick Plate | Operating | 33984.1 | -33984.1 | 0.0000 |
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

- The local R0.4 fillet stress is still rising with refinement: baseline upper fillet 138.1 -> 178.7 -> 208.6 MPa (production mesh 231.8 MPa) and thick plate 93.1 -> 118.0 -> 149.3 MPa (production mesh 159.9 MPa). Baseline proof minimum fillet SF is therefore 0.88 to 0.98 (at or below the 205 MPa yield threshold across meshes), while thick plate remains positive at SF 1.28 to 1.37. The trend confirms the baseline fillet risk direction but is not fully asymptotic; an even finer local study is recommended before final proof qualification.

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

- The 128-grid matrix gives essentially identical maldistribution for baffled and unbaffled (18.22% vs 18.19% RMS) because the orifices are under-resolved; it cannot prove the baffle benefit and has large mass-balance errors. The new TRT single-orifice benchmark (Section 3.0) supports quadratic inertial scaling near the 1.90 gate and gives Cd 0.60 to 0.62, not the 0.78 to 0.82 reattached range. The legacy 256-grid baseline raises center orifice flow from 95.2% to 102.4% with the baffle, but RMS maldistribution is 2.57% unbaffled vs 2.97% baffled, so the 2% to 3% global uniformity goal is still not proven. The target quarter-sector fine-grid matrix remains to be run at this compute budget.
- The thick plate (L/D = 5.625, D = 3.2 mm) reduces faceplate center deflection from 0.0835 mm to 0.0446 mm under proof load and reduces the global proof peak stress from 139.7 MPa to 102.1 MPa.
- Under proof pressure, the R0.4 gland fillets are the governing structural feature: baseline minimum safety factor 0.88 (fillet peak 231.8 MPa; SF 0.88 to 0.98 across convergence meshes) is at or below yield, while the thick plate improves to 1.28 (fillet peak 159.9 MPa). If the R0.4 fillet is not rounded or is manufactured sharp, the baseline gland should be reviewed before proof testing.
- Flange flatness at the Ø132 mm gland is excellent: upper flange opening at r=66 mm is 0.0135 mm baseline and 0.0103 mm thick under proof, with circumferential tilt below 0.001 mm peak-to-peak.
- The CFD results are intended as a consistent comparative study of the two manifold concepts and two faceplate L/D designs. They are not a substitute for a fully converged fine-grid LES or flow-bench calibration. The main quantitative caveats are the LBM-LES Reynolds independence, the 128-grid orifice resolution of only about 2.8 cells per diameter, the resolution sensitivity in Section 3.5, and the transient mass-balance residual documented in Section 3.4.

## 7. File Map and Reproducibility

- `analysis/scripts/gen_cfd_cases.py`: AK-Vortex case generator.
- `analysis/scripts/run_cfd_128_parallel.py`, `run_cfd_128_rest.py`: 128-grid matrix runners. `run_cfd_matrix.py`: 256-grid runner retained for longer compute runs.
- `analysis/scripts/postprocess_cfd.py`: snapshot postprocessor for mass flow, Cd, maldistribution, loss breakdown and mass balance.
- `analysis/fea/build_global_mesh.py`: Gmsh 4-body global T10 mesh, contact node split, face classification and fixed bolt nodes.
- `analysis/fea/build_groove_submodel.py`: exact R0.4 fillet local sector mesh builder.
- `analysis/fea/driver.cpp`, `local_driver.cpp`: CrucibleFEA-based 3D static drivers; binaries `injector_fea`, `local_fea`.
- `analysis/fea/postprocess_fea.py`: global and local structural metrics extraction.
- `analysis/scripts/make_figures.py`: generates all plots under `analysis/figures/`.
- `analysis/scripts/validate_results.py`: automated completeness and sanity checks.
- `analysis/results/fea_summary.json`, `analysis/results/roark_crosscheck.json`: aggregated result tables.
- New single-orifice cases: `AK-Vortex/cases/single_orifice_short_*.json`, `AK-Vortex/cad/single_orifice_short_*.stl`; quarter STLs in `analysis/cfd/quarter_stl/`, fine/coarse quarter cases in `analysis/cfd/quarter_cases/`; runner `analysis/scripts/run_quarter_fine.py`.
- `analysis/scripts/run_single_orifice_bench.py`, `gen_quarter_stl.py`, `gen_quarter_cases.py`, `run_submodel_convergence.py`; results in `analysis/results/single_orifice_benchmark.json`, `quarter_mask_qa.json`, `local_mesh_convergence.json`.

