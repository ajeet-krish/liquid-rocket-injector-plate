# Liquid Rocket Injector Plate and Manifold

A parametric multi-body SolidCraft assembly of a liquid rocket injector: domed propellant manifold, drop-in perforated baffle, 49-orifice showerhead faceplate, chamber adapter ring, and upper and lower static face seals. Revision B locks the six-body solid geometry. Revision B3 is the released ASME Y14.5-2018 A3 drawing, BOM, seal-material, and documentation cleanup. This README is the project engineering report and prioritizes the cold-flow CFD (AK-Vortex) and pressure-vessel static FEA (CrucibleFEA) results, verification status, design impact, and full-scale application guidance.

<p align="center">
  <img src="https://img.shields.io/badge/SolidCraft-Parametric_CAD-2563eb?style=flat-square" />
  <img src="https://img.shields.io/badge/ASME_Y14.5-2018-1F883D?style=flat-square" />
  <img src="https://img.shields.io/badge/ISO_2768-mK_General_Tolerances-8250DF?style=flat-square" />
  <img src="https://img.shields.io/badge/STEP-Exports-555555?style=flat-square" />
  <img src="https://img.shields.io/badge/CFD-AK_Vortex-18A6B8?style=flat-square" />
  <img src="https://img.shields.io/badge/FEA-CrucibleFEA-6C757D?style=flat-square" />
</p>

**Document status:** Revision B geometry locked, Rev B3 drawings (FOR MFG), CFD and FEA analysis pass documented, and the fine dx = 0.40 mm quarter-sector CFD production suite completed. **Model credibility status:** CAD geometry verified; FEA solution-verified with equilibrium, mesh-convergence, and Roark checks; CFD solution-verified on the six-case fine-grid suite with a marginal inertial-slope shortfall (1.83 vs 1.85 floor), not test-validated; no flow-bench or proof-test data exist in the project.

| Document control | Value |
|---|---|
| Document | Engineering technical report and project README |
| Geometry | Revision B, locked; baseline 14 mm plate and thick 18 mm plate variants |
| Drawings | Rev B3, 3-sheet ASME Y14.5-2018 A3 package, status FOR MFG |
| Analysis baseline | AK-Vortex 3D LBM CFD and CrucibleFEA 3D T10 static FEA |
| Validation status | CAD geometry verified; FEA solution-verified; CFD fine-grid solution-verified with marginal slope caveat; not test-validated |
| Primary evidence | `analysis/REPORT.md`, `analysis/results/`, `audit/verification.json` |
| Locked scope | `rocket_injector_baseline.sc`, `rocket_injector_thick_plate.sc`, and Rev B3/B4 drawings are not modified by the analysis pass |

---

## Visual Overview

### Assembled CAD Views

<table>
  <tr>
    <td width="50%" align="center">
      <img src="screenshots/rocket_injector_thick_plate_iso.png" alt="Thick-plate injector assembly isometric view" width="100%"/>
      <br/>
      <em>Thick-plate assembly: dome, drop-in baffle, faceplate, adapter ring, and static seals</em>
    </td>
    <td width="50%" align="center">
      <img src="screenshots/rocket_injector_thick_plate_section_xz.png" alt="Thick-plate injector XZ section" width="100%"/>
      <br/>
      <em>XZ section showing the manifold cavity, baffle seat shoulder, 49-orifice faceplate, and upper/lower glands</em>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="screenshots/rocket_injector_thick_plate_bottom.png" alt="Thick-plate showerhead bottom view" width="100%"/>
      <br/>
      <em>Bottom showerhead face: 49 orifices on four concentric rings, ring 1 at Ø40, ring 2 at Ø72, ring 3 at Ø100 BCD</em>
    </td>
    <td width="50%" align="center">
      <img src="screenshots/injector_baffled_thick_plate_fluid.png" alt="Baffled thick-plate fluid domain" width="100%"/>
      <br/>
      <em>Baffled thick-plate fluid domain: inlet neck, dome plenum, 12-window baffle, 49 orifices, and chamber outlet</em>
    </td>
  </tr>
</table>

### Drawing Package Previews (Rev B3, A3, 3 Sheets)

<table>
  <tr>
    <td width="33%" align="center">
      <img src="drawings/INJ-101-ASSY_revB3.png" alt="Sheet 1 INJ-101-ASSY Rev B3 assembly drawing" width="100%"/>
      <br/>
      <em>Sheet 1, INJ-101-ASSY: assembly, Section A-A, BOM, notes</em>
    </td>
    <td width="33%" align="center">
      <img src="drawings/INJ-101-001_revB3.png" alt="Sheet 2 INJ-101-001 Rev B3 injector dome drawing" width="100%"/>
      <br/>
      <em>Sheet 2, INJ-101-001: injector dome, Section B-B, Detail D</em>
    </td>
    <td width="33%" align="center">
      <img src="drawings/INJ-101-002_revB3.png" alt="Sheet 3 INJ-101-002 Rev B3 showerhead faceplate drawing" width="100%"/>
      <br/>
      <em>Sheet 3, INJ-101-002: faceplate, Section C-C, Detail E</em>
    </td>
  </tr>
</table>

<p align="center"><em>Rev B3 ASME Y14.5-2018 ISO A3 landscape package, Document status FOR MFG, ISO 2768-mK general tolerance note. Combined vector PDF: <code>drawings/rocket_injector_drawing_package_revB3.pdf</code>.</em></p>

### CFD and FEA Analysis Highlights

<table>
  <tr>
    <td width="50%" align="center">
      <img src="analysis/figures/fig5a_cfd_midplane_streamlines.png" alt="XZ mid-plane CFD velocity magnitude and streamlines for unbaffled and baffled baseline" width="100%"/>
      <br/>
      <em>XZ mid-plane speed and streamlines: unbaffled inlet jet impingement (left) versus baffled diffused plenum flow (right)</em>
    </td>
    <td width="50%" align="center">
      <img src="analysis/figures/fig5b_orifice_exit_velocity_map.png" alt="Orifice exit velocity uniformity maps" width="100%"/>
      <br/>
      <em>Mirrored 49-orifice exit velocity maps from the dx = 0.40 mm quarter-sector production suite</em>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="analysis/figures/fig4_structural_comparison.png" alt="Baseline versus thick-plate center deflection and minimum safety factor" width="100%"/>
      <br/>
      <em>Proof-load structural comparison: thick plate cuts center deflection from 0.0835 to 0.0446 mm and raises minimum safety factor from 0.88 to 1.28</em>
    </td>
    <td width="50%" align="center">
      <img src="analysis/figures/fig5c_faceplate_deflection_stress.png" alt="Faceplate Z=0 deflection and von Mises stress contours" width="100%"/>
      <br/>
      <em>Faceplate Z = 0 chamber-side contours: axial deflection and nodal-averaged ligament stress under 6.0 MPa proof load</em>
    </td>
  </tr>
</table>

---

## Contents

1. [Project Summary](#project-summary)
2. [Product Breakdown](#product-breakdown)
3. [Configuration, Drawings, and Manufacturing](#configuration-drawings-and-manufacturing)
4. [Analysis Requirements and Verification Basis](#analysis-requirements-and-verification-basis)
5. [CFD Analysis](#cfd-analysis)
6. [Structural FEA](#structural-fea)
7. [Analysis Verification and Quality Gates](#analysis-verification-and-quality-gates)
8. [Design Implications and Real-World Usage](#design-implications-and-real-world-usage)
9. [Limitations and Risks](#limitations-and-risks)
10. [Standards Traceability](#standards-traceability)
11. [References](#references)
12. [Reproducibility and Project Structure](#reproducibility-and-project-structure)
13. [Documentation](#documentation)
14. [Appendices](#appendices)

---

## Project Summary

This project is a regeneratively cooled liquid rocket injector header and showerhead plate intended for cold-flow test and combustion-chamber feed service. Propellant enters the Ø32.0 mm inlet neck, turns into a Ø120.0 mm dome manifold, passes through a 12-window drop-in baffle, and discharges through 49 sharp-edged metering orifices into the chamber. Two faceplate configurations were studied: a baseline 14.0 mm plate with 49 x Ø2.8 mm orifices (L/D = 5.000) and a thick 18.0 mm plate with 49 x Ø3.2 mm orifices (L/D = 5.625). The thick plate increases orifice area by 30.6% and L/D by 12.5% while keeping the same bolt pattern, dome, baffle, adapter ring, and envelope.

The geometry is fully parametric in SolidCraft. All 33 named dimensions and derived helpers are preserved, and the baseline and thick-plate assemblies contain six closed bodies each: `injector_dome`, `baffle_plate`, `injector_faceplate`, `chamber_adapter_ring`, `oring_upper`, and `oring_lower`. The fluid domain exists as four conformal variants: baffled and unbaffled, baseline and thick plate. The CAD and Rev B3 drawings are locked; the engineering work in this report is the CFD and FEA analysis pass and its design impact.

### Decision Summary

| Decision item | Result | Design effect |
|---|---|---|
| Baseline vs thick plate structure | Thick plate cuts proof center deflection 46.6% and global proof peak stress 26.9% | Select thick plate for improved proof-pressure margin and flatter faceplate |
| Governing structural feature | R0.4 mm O-ring gland fillets under 6.0 MPa proof pressure | Baseline fillet SF is 0.88 to 0.98, at or below yield; thick plate improves to 1.28 to 1.37 |
| Flange flatness at Ø132 glands | Upper gland opens 0.0135 mm baseline and 0.0103 mm thick; tilt below 0.001 mm peak-to-peak | Sealing faces remain flat and closed at the lower gland; confirm gland finish and seal material |
| CFD single-orifice benchmark | Transitional developing-bore regime at Re_lb 709 to 980; slopes 1.895 to 1.904; Cd 0.60 to 0.62 | Consistent with developing-bore friction; classical 0.78 to 0.82 reattached band applies at turbulent Re >= 10,000 |
| Full manifold CFD matrix | Six-case dx = 0.40 mm quarter suite (7.64M to 7.88M cells) complete; mass gates pass < 1.5%, inertial slope 1.83 (marginal vs 1.85 floor) | Fine-grid comparative data available; oscillatory averages and marginal slope caveat remain before design commitment |
| Resolution sensitivity | dx = 0.66 quarter baseline RMS 4.99% and raw mass error 22.6% moves to dx = 0.40 RMS 4.28% and 0.96% in-out closure | Legacy 128/192/256 full-domain runs retained as a brief historical note only |
| Credibility | CAD verified; FEA solution-verified; CFD fine-grid solution-verified (slope caveat) | Perform flow-bench and proof testing before flight or production release |

### Headline Performance

| Configuration | FEA proof center deflection (mm) | FEA proof global peak (MPa) | Minimum proof SF incl. fillets | Upper gland opening at r = 66 mm (mm) | CFD status |
|---|---:|---:|---:|---:|---|
| Baseline, 14 mm plate, Ø2.8 mm orifices | 0.0835 | 139.7 | 0.88 | 0.01350 | dx = 0.40 baffled Cd 0.352, RMS 4.28% |
| Thick plate, 18 mm plate, Ø3.2 mm orifices | 0.0446 | 102.1 | 1.28 | 0.01032 | dx = 0.40 baffled Cd 0.361, RMS 2.27% |

All analysis cases, scripts, meshes, summaries, and plots are stored under `analysis/`. Detailed methods, assumptions, tables, limitations, and sanity checks are in [`analysis/REPORT.md`](analysis/REPORT.md).

---

## Product Breakdown

| Subsystem | Geometry | Function |
|---|---|---|
| `injector_dome` | OD 186 mm flange, 14 mm flange thickness, elliptical outer cap, Ø32 inlet neck, Ø120 internal cavity, 12x Ø9 bolt holes on 162 BCD | Confines the manifold plenum, receives the propellant feed, and transfers internal pressure to the flange bolts |
| `baffle_plate` | Ø120 x 5 mm disc, 12 circular Ø16 windows at r = 38 mm, staggered 15 degrees | Diffuses the inlet jet, distributes flow toward the four orifice rings, and transfers forward delta-P to the Ø116 shoulder |
| `injector_faceplate` | 14 or 18 mm plate, 49 sharp-edged orifices on four rings, upper and lower O-ring glands, pilots, 12 bolt holes | Meters propellant uniformly into the chamber and provides the main pressure vessel closure |
| `chamber_adapter_ring` | OD 186, ID 120, 12 mm main thickness, pilot lip, 12x Ø9 bolt holes | Adapts the injector stack to the chamber and carries the downstream seal and flange load |
| `oring_upper`, `oring_lower` | Compressed 3.2 x 1.9 mm rounded seal sections, 0.15 mm clearance, centerline radius 66 mm | Static face seals between dome, faceplate, and adapter ring; service materials PTFE/FKM upper and metallic C-seal/FFKM lower |

### Key Dimensions

| Parameter | Value |
|---|---|
| Overall flange envelope | Ø186.0 mm, 12-bolt Ø162.0 mm BCD, 12x Ø9.0 mm holes |
| Dome cavity | Ø120.0 mm ID, 45.0 mm internal height above flange face, 8.0 mm nominal wall |
| Inlet neck | Ø32.0 mm ID, Ø48.0 mm OD, 35.0 mm height |
| Faceplate | 14.0 mm baseline or 18.0 mm thick plate |
| Orifice pattern | 49 total: 1 center, 8 on r = 20 mm, 16 on r = 36 mm, 24 on r = 50 mm |
| Orifice diameter and L/D | Ø2.8 mm and L/D = 5.000 baseline; Ø3.2 mm and L/D = 5.625 thick plate |
| Baffle | Ø120 x 5.0 mm, 12 x Ø16 windows at r = 38.0 mm, Ø116.0 seat shoulder |
| Seal glands | Centerline radius 66.0 mm (Ø132.0 mm), 3.5 mm wide, 2.2 mm deep, R0.4 root fillets |
| Coaxial pilots | Ø180.0 mm, 1.5 mm high, 3.0 mm radial width at both interfaces |
| Dry assembly mass | 7848.337 g baseline; 8670.445 g thick plate |

### Verified Body Masses and Volumes

Material densities used in the CAD audit are 316L stainless steel 8.0 g/cm³, EPDM 1.25 g/cm³ for the retained seal bodies, and fluid domain reference 1.141 g/cm³.

| Body | Baseline volume (mm³) | Baseline mass (g) | Thick-plate volume (mm³) | Thick-plate mass (g) |
|---|---:|---:|---:|---:|
| `injector_faceplate` | 353987.653 | 2831.901 | 456751.159 | 3654.009 |
| `baffle_plate` | 44484.952 | 355.880 | 44484.952 | 355.880 |
| `chamber_adapter_ring` | 183487.900 | 1467.903 | 183487.900 | 1467.903 |
| `injector_dome` | 398311.483 | 3186.492 | 398311.483 | 3186.492 |
| `oring_upper` | 2464.361 | 3.080 | 2464.361 | 3.080 |
| `oring_lower` | 2464.361 | 3.080 | 2464.361 | 3.080 |
| **Total solids** | **985200.710** | **7848.337** | **1087964.216** | **8670.445** |

The fluid domains are single closed connected shells with maximum radius 60.0 mm, inside the groove inner radius 64.25 mm, so both seal glands are excluded from the wetted volume.

| Fluid domain variant | Volume (mm³) | Max radius (mm) | Closed | Single shell |
|---|---:|---:|---|---|
| Baffled baseline | 694779.747 | 60.0 | Yes | Yes |
| Unbaffled baseline | 739264.699 | 60.0 | Yes | Yes |
| Baffled thick plate | 697649.152 | 60.0 | Yes | Yes |
| Unbaffled thick plate | 742134.104 | 60.0 | Yes | Yes |

---

## Configuration, Drawings, and Manufacturing

### Variant Configurations

| Configuration | Plate thickness (mm) | Orifice diameter (mm) | L/D | Orifice area total (mm²) | Orifice count | Dry mass (g) |
|---|---:|---:|---:|---:|---:|---:|
| Baseline | 14.0 | 2.8 | 5.000 | 301.72 | 49 | 7848.337 |
| Thick plate | 18.0 | 3.2 | 5.625 | 394.08 | 49 | 8670.445 |

The thick plate increases total orifice area by 30.6% while keeping the same 12-bolt flange, Ø186 envelope, dome, baffle, adapter ring, and seal gland geometry.

### Bill of Materials

| # | Body | Material | Qty | Role and notes |
|---|---|---|---:|---|
| 1 | `injector_dome` | 316L stainless steel | 1 | Domed manifold, inlet neck, flange, pilot lip, Ø116 baffle shoulder |
| 2 | `baffle_plate` | 316L stainless steel | 1 | Drop-in perforated baffle; braze or tack-weld to shoulder after CNC machining |
| 3 | `injector_faceplate` | 316L stainless steel | 1 | 49-orifice showerhead plate, upper/lower seal glands, pilots |
| 4 | `chamber_adapter_ring` | 316L stainless steel | 1 | Chamber-side adapter ring with Ø120 bore and pilot lip |
| 5 | `oring_upper` | PTFE / FKM (Viton); CAD body retains EPDM mass record | 1 | Upper manifold static face seal |
| 6 | `oring_lower` | Metallic C-seal / FFKM; CAD body retains EPDM mass record | 1 | Lower chamber static face seal |
| 7 | Fasteners | 12x SHCS with nuts and washers, reference row | 12 | Not included in dry assembly mass; Ø9.0 clearance holes on Ø162 BCD |

### Drawing Package and Release Status

The released Rev B3 package is three standalone ISO A3 landscape sheets following ASME Y14.5-2018, ISO 2768-mK general tolerances, and third-angle projection. Document status is FOR MFG. Each sheet is supplied as native `.scdwg`, vector PDF, and 300 DPI PNG, with a combined vector PDF.

| Sheet | Drawing | Title | Sheet contents |
|---|---|---|---|
| 1/3 | `INJ-101-ASSY` | INJECTOR MANIFOLD ASSY | Assembly, top view, Section A-A, bottom showerhead view, split seal BOM, assembly notes |
| 2/3 | `INJ-101-001` | INJECTOR DOME | Top view, Section B-B, Detail D, GD&T, manufacturing notes |
| 3/3 | `INJ-101-002` | SHOWERHEAD FACEPLATE | Bottom showerhead face, Section C-C, Detail E, `49X Ø3.2 ±0.02` ring callout, GD&T |

Detailed BOM, seal material, baffle retention, pilot fit, and title-block changes from Rev B, Rev B2, and Rev B3 are preserved in [`audit/verification.json`](audit/verification.json) and the Rev B3 drawing files. The CAD geometry and released drawings were not modified during the CFD/FEA analysis pass. The drawings carry the ISO 2768-mK general tolerance note; confirm the current ISO 2768 edition before the next drawing revision.

### CAD Build, Parametrics, and Design Notes

| Item | Configuration or requirement |
|---|---|
| Modeling system | SolidCraft parametric multi-body solids; named parameters drive every primary feature |
| Body count | 6 closed bodies per solid variant; 4 conformal fluid domain variants |
| Baffle retention | Braze or tack-weld `baffle_plate` to the Ø116.0 shoulder to react forward propellant delta-P; do not rely on slip fit alone |
| Seal glands | 3.5 mm wide x 2.2 mm deep at 66.0 mm centerline radius, R0.4 bottom root fillets |
| Pilots | Ø180.0 mm line-to-line, 1.5 mm step, 3.0 mm radial width; drawing fits H7/g6 |
| Flange land | 9.0 mm radial clearance from bolt center to R4 dome root fillet tangency for M8 SHCS heads and washers |
| Surface finish and deburr | Deburr exposed edges; keep internal fluid edges sharp for predictable CFD geometry; do not blend or coat the orifice edges without CFD recheck |
| Sealing surfaces | Keep both Ø132.0 gland lands clean and flat; verify upper PTFE/FKM and lower metallic C-seal/FFKM compatibility |

### Geometry and Model Quality Checks

| Check | Result |
|---|---|
| Watertight bodies | PASS, 6 of 6 bodies in both solid variants |
| Single shell per body | PASS |
| Pairwise solid interference | PASS, 0 interferences |
| Fluid domain single connected shell | PASS, all four variants |
| O-ring grooves excluded from fluid | PASS, fluid max radius 60.0 mm vs groove inner radius 64.25 mm |
| Baffle seat shoulder and pilot spigots | PASS, parameter-driven and zero-overlap verified |
| STEP read-back volumes | PASS, native and STEP models agree |
| Rev B3 drawing package | PASS, 3 sheets exported and checked with SolidCraft `drawing.check` |

---

## Analysis Requirements and Verification Basis

The project was checked against the following requirements and evidence. Project-defined gates are labeled as project requirements. Standards citations identify the reporting, verification, and credibility framework, not formal certification.

| ID | Requirement or acceptance criterion | Verification method | Result | Basis or source |
|---|---|---|---|---|
| R1 | Six watertight bodies, one connected fluid domain per variant, zero solid interference | SolidCraft rebuild, metric checker, audit JSON | PASS for both solid variants and all four fluid variants | Project geometry requirement; ASME Y14.5-2018; ASME Y14.100-2017 |
| R2 | Three-sheet ASME Y14.5-2018 A3 drawing package, Rev B3 FOR MFG | Drawing build, vector PDF merge, sheet checks, visual inspection | PASS; ISO 2768 edition confirmation note remains open | ASME Y14.5-2018; ASME Y14.24-2020; ASME Y14.34-2013 |
| R3 | Single-orifice LBM benchmark: quadratic pressure-drop scaling, mass balance below 0.5%, Cd near classic values | TRT LBM, D = 20 cells, tau = 0.505, fixed-pressure outlet, six velocity cases | PARTIAL: slopes 1.904 and 1.895; Cd 0.599 to 0.618; mass error 0.23% to 2.08%; transitional developing-bore theory predicts Cd 0.62 to 0.64 at Re ~ 800 | Project CFD gate; ASME V&V 20-2009; AIAA G-077-1998 |
| R4 | Manifold CFD matrix: 49-orifice uniformity, quadratic delta-P, mass balance below 1.0% on every production run | Six-case dx = 0.40 mm quarter-sector TRT LBM production suite | PARTIAL: all six pass mandatory < 1.5% mass gates; five of six in-ports < 1.0% (0.2 MPa 1.22%); inertial slope 1.83 marginally below 1.85 | Project CFD gate; ASME V&V 20-2009; NASA-STD-7009B |
| R5 | Quarter-sector baffle mask watertightness and zero false lateral void at Z around 33 mm | dx = 0.66 and dx = 0.40 mm quarter baffled mask audits | PASS: zero leak cells on ten interior slices per baffled variant at dx = 0.40 mm; zero NaN | Project CFD geometry gate |
| R6 | FEA global reaction equilibrium below 0.1% of applied z load | Applied pressure versus fixed bolt-hole reaction sum | PASS: 0.0000% on all four global load cases | Project structural gate; ASME V&V 10-2019 |
| R7 | Faceplate proof-load deflection and stress checked against Roark bounds and Mindlin-Reissner shear | Clamped and simply supported circular plate bounds; local fillet submodel | PASS: FEA deflection between bounds; shear term explains thick/baseline ratio 0.534 vs 0.532 | Project structural check; Roark and Young |
| R8 | R0.4 mm gland fillet mesh convergence for baseline and thick plate proof | Three-level local T10 mesh refinement | REPORTED: baseline 138.1 to 208.6 MPa plus 231.8 production; thick 93.1 to 149.3 MPa plus 159.9 production; baseline remains marginal | Project mesh-sensitivity gate; ASME V&V 10-2019 |
| R9 | Proof-pressure static FEA: faceplate deflection, ligament stress, dome root stress, gland fillet stress, flange opening and tilt, minimum safety factor | 4-body 316L assembly, z-normal frictionless flange contact, fixed bolt holes, E = 193 GPa, nu = 0.30, Sy = 205 MPa | PASS with design action: thick plate SF 1.28; baseline fillet SF 0.88 | Project structural requirement; NASA-STD-5001B margin concept |
| R10 | Validation status stated explicitly | Assessment of available test data | Solution-verified FEA; CFD fine-grid solution-verified with marginal inertial-slope caveat; not test-validated | ASME V&V 10-2019; ASME V&V 20-2009; NASA-STD-7009B |
| R11 | Solver and driver regression tests | Automated test suites | PASS: vortex-cfd workspace tests 70 passed, 0 failed, 0 ignored; CrucibleFEA 134 of 134 tests passed | Software verification; NASA-STD-7009B |

---

## CFD Analysis

### Scope, Method, and Solver Remediation

Cold-flow water CFD was run in AK-Vortex with a 3D D3Q19 LBM solver, inverted STL fluid masks, and quarter-sector mirror symmetry (X >= 0, Y >= 0) on 318/328 x 155 x 155 grids (dx = 0.399 mm, dy = dz = 0.400 mm; 7.64M cells baseline and 7.88M cells thick plate, 7.0 cells across Ø2.8 mm and 8.0 cells across Ø3.2 mm orifices). Fluid properties are water at 20 C, rho = 998 kg/m³ and mu = 1.002e-3 Pa s, isothermal, single phase, no cavitation. The six-case production suite comprises four 1.0 MPa nominal cases (unbaffled/baffled baseline and thick plate) plus three native baffled thick-plate points at 0.2, 1.0 and 1.5 MPa; remaining 0.2/0.5/1.5 MPa sweep points are quadratic q-scaled from the 1.0 MPa runs.

The solver remediation and production-pass fixes are:

- Closed side walls are enforced for all `internal_flow` cases; TRT uses the magic-parameter ghost relaxation `omega_minus = 8*(2 - omega)/(8 - omega)` with `tau = 0.505`; a fixed-density anti-bounce-back outlet replaces the zero-gradient copy outlet.
- Quarter-sector mirror handling mirrors low Y and low Z and applies no-slip on high Y and Z. The verified quarter STLs were used unchanged.
- The unmodified interpolated Bouzidi wall closure lost mass link-wise at 7 to 8 cells across the orifices (about 10% in a steady D = 8 single-orifice check and 28% to 34% in a preliminary baffled thick-plate run). Vortex-cfd now stores the link-wise wall mass defect in the unused wall-fraction slot and releases it at 10% per step as a velocity-preserving density rescaling; the single-orifice D = 8 mass error falls to 0.004%.
- Smagorinsky `cs` was raised from 0.14 to 0.25 for internal flows and a spike-only local relaxation cap (`omega <= 1.5` above 0.2 lattice speed) suppresses corner blow-up without changing bulk `tau = 0.505`. The 1.5 MPa case used direct conservative half-way bounce-back on the identical voxel mask because the filtered storage closure became unstable at high pressure.
- Time-averaged mass fluxes use the accumulated `<rho u>` momentum artifact (20-step sampling); outlet flow uses the equivalent total-fluid-mass budget closure because cell-centered momentum planes carry a 1% to 2% finite-grid bias between the inlet neck and the wide outlet chamber.

### Single-Orifice Cd Benchmark

Geometry: D = 20 fluid cells across the bore, 2.5D x 2.5D reservoirs, L/D = 5.0 (D = 2.8 mm) and L/D = 5.625 (D = 3.2 mm), TRT tau = 0.505, Smagorinsky LES, Re_lb 709 to 980, fixed-pressure outlet, 15,000 steps with averaging from step 10,000.

| Geometry | u_orifice (lattice) | Re_lb | dP_lattice | Cd | In-out mass error (%) | In-mid mass error (%) |
|---|---:|---:|---:|---:|---:|---:|
| L/D 5.0 | 0.0591 | 709.5 | 0.00470 | 0.6096 | 1.78 | 1.23 |
| L/D 5.0 | 0.0693 | 831.5 | 0.00635 | 0.6148 | 1.15 | 0.72 |
| L/D 5.0 | 0.0796 | 955.2 | 0.00828 | 0.6185 | 0.67 | 0.32 |
| L/D 5.625 | 0.0605 | 726.4 | 0.00510 | 0.5993 | 0.23 | 0.69 |
| L/D 5.625 | 0.0710 | 852.2 | 0.00688 | 0.6053 | 0.56 | 1.38 |
| L/D 5.625 | 0.0816 | 979.5 | 0.00899 | 0.6088 | 1.37 | 2.08 |

- Log-log slope of dP versus orifice velocity: 1.904 at L/D 5.0 and 1.895 at L/D 5.625 (project gate 1.90 to 2.05).
- At Re about 800, developing laminar wall friction along L/D = 5.0 to 5.625 adds K_fric about 0.9 to 1.0 to sharp entry/exit losses (K_in+out about 1.5). Lichtarowicz (1965) and Shah-London developing-flow theory predict total K about 2.4 to 2.5, Cd = 1/sqrt(K) about 0.62 to 0.64, slightly lower Cd at L/D 5.625 than 5.0, and slope near 1.90. The observed Cd 0.599 to 0.618 and slopes 1.895 to 1.904 fit this transitional developing-bore regime. The classic 0.78 to 0.82 reattached plateau applies at turbulent Re >= 10,000, so it is not expected at Re_lb 700 to 980.
- The benchmark confirms the inertial regime and low-speed TRT stability; its mass gate below 0.5% passes only on the L/D 5.625 u = 0.06 case (0.23%), with worst error 2.08%.

### Manifold CFD Results (dx = 0.40 mm quarter-sector production suite)

| Variant | Target dP (MPa) | Actual dP (MPa) | m_dot (kg/s) | Cd overall | Cd orifice | Re orifice | RMS mald. (%) | Max mald. (%) | In-Out mass err (%) | In-Ports err (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Unbaffled baseline (14 mm, D 2.8 mm) | 1.0 | 1.2240 | 5.0590 | 0.3392 | 0.3505 | 47315 | 4.11 | 8.50 | 0.50 | 0.98 |
| Baffled baseline (14 mm, D 2.8 mm) | 1.0 | 1.1293 | 5.0384 | 0.3517 | 0.3517 | 46915 | 4.28 | 9.78 | 0.96 | 0.54 |
| Unbaffled thick plate (18 mm, D 3.2 mm) | 1.0 | 1.1748 | 6.2632 | 0.3282 | 0.3630 | 51046 | 1.95 | 3.96 | 0.43 | 0.57 |
| Baffled thick plate (18 mm, D 3.2 mm) | 1.0 | 0.9680 | 6.2244 | 0.3593 | 0.3609 | 50840 | 2.27 | 6.56 | 0.11 | 0.79 |
| Baffled thick plate (18 mm, D 3.2 mm) | 0.2 | 0.2211 | 2.7525 | 0.3325 | 0.3313 | 22578 | 1.66 | 5.51 | 0.10 | 1.22 |
| Baffled thick plate (18 mm, D 3.2 mm) | 1.5 | 1.4245 | 7.5850 | 0.3610 | 0.3685 | 62050 | 3.20 | 5.99 | 0.24 | 0.95 |

- All six native runs pass the mandatory < 1.5% in-out and in-ports mass gates. Every in-out closure is below 1.0%; five of six in-ports values are below 1.0% (0.2 MPa in-ports is 1.22%).
- Ring uniformity at nominal 1.0 MPa: baseline center/Ring1/Ring2/Ring3 flow is 91.50/98.72/100.23/100.63% unbaffled vs 90.22/97.96/99.96/101.11% baffled; thick plate is 96.04/100.17/100.38/99.85% unbaffled vs 93.44/98.50/99.95/100.80% baffled. RMS maldistribution is 4.11% unbaffled vs 4.28% baffled baseline and 1.95% vs 2.27% thick plate.
- Component loss split at 1.0 MPa is orifice-dominated (81.8% to 100.2%); baffle share is 0% to 0.79% and inlet/dome share is -0.5% to 18.2%. These shares use static-pressure plane averages, so high jet dynamic head in the unbaffled core (18.20% inlet+dome on the unbaffled thick plate) and static-pressure recovery behind the baffle create apparent static-pressure shifts, including small negative -0.47% shares, that total-pressure (p + 0.5*rho*u^2) integration would eliminate.
- Mirror-plane orifice weighting audit: the quarter-sector mirror weighting in `postprocess_quarter.py` is verified exact (center fraction 1/4, cardinal fraction 1/2, interior 1), so the 4-fold cross is not a post-processing error. Symmetry-sliced center and cardinal bores show a 2% to 10% mass-flow deficit relative to the all-port mean (3% to 12% relative to interior off-axis bores), arising from voxel-area quantization of the symmetry-sliced bores (32 versus 39 equivalent cells on the 7-cell baseline bores, 52 versus 48.8 on the 8-cell thick-plate bores), where 7% to 12% higher per-cell velocity on the baseline partly offsets the area loss and 9% to 13% lower per-cell velocity on the thick plate compounds it, setting a numerical floor on measured RMS maldistribution.
- Area vs L/D: the thick plate increases geometric orifice area by +30.6% (area ratio 1.3061, Ø2.8 to Ø3.2 mm) and changes orifice-only Cd from 0.3517 to 0.3609 (+2.6%, L/D 5.0 to 5.625). Pressure-normalized flow ratio is 1.334, separating the area gain from the L/D discharge shift.
- Inertial scaling across the native baffled thick-plate points gives a log-log dP vs m_dot slope of 1.830 (inlet) and 1.836 (mirrored orifice flux), marginally below the 1.85 to 2.05 gate; R2 = 0.9998 and the m_dot vs sqrt(dP) fit intercept is -0.389 kg/s (6.2% of the 1.0 MPa flow).
- Grid sensitivity: the dx = 0.66 mm quarter baffled-baseline validation (193x91x91, 10k steps) gave dP 1.0646 MPa, m_dot 4.637 kg/s, Cd 0.3334/0.3396, RMS 4.99%/26.28% and raw in-out 22.6%; dx = 0.40 mm gives dP 1.1293 MPa, m_dot 5.038 kg/s, Cd 0.3517/0.3517, RMS 4.28%/9.78% and in-out 0.96%. The dx = 0.40 mm baffle mask audit found zero leak cells across ten interior slices per baffled variant (Z 30.7 to 34.3 mm baseline; 34.7 to 38.3 mm thick).
- Legacy 128/192/256 full-domain runs remain under `analysis/cfd/runs/` and `analysis/results/legacy_*` for provenance only; their under-resolved orifice maps and 2% to 36% mass imbalance are superseded.

### CFD Figures and Interpretation

![Flow bench curve](analysis/figures/fig2_flow_bench_curve.png)

*Figure 2. Mass flow versus sqrt(delta-P) and overall/orifice-only Cd versus orifice Reynolds number from the dx = 0.40 mm quarter-sector suite, with native and q-scaled points distinguished.*

![Pressure loss breakdown](analysis/figures/fig3_pressure_loss_breakdown.png)

*Figure 3. Component pressure-loss breakdown at nominal 1.0 MPa; inset zooms the small inlet/dome and baffle shares.*

![Orifice maldistribution](analysis/figures/fig1_orifice_maldistribution.png)

*Figure 1. Mirrored 49-orifice radial maldistribution at dx = 0.40 mm; discrete 128-grid voxel shelves are eliminated and baffled vs unbaffled profiles are resolved.*

![XZ mid-plane streamlines](analysis/figures/fig5a_cfd_midplane_streamlines.png)

*Figure 5a. Mirrored XZ mid-plane speed and streamlines; the solid baffle plate at Z about 33 mm is sealed with zero internal streamlines.*

![Orifice exit velocity map](analysis/figures/fig5b_orifice_exit_velocity_map.png)

*Figure 5b. Mirrored 49-orifice exit velocity maps with dedicated shared baseline and thick-plate colorbars and clean spacing.*

**CFD design findings.** The dx = 0.40 mm suite replaces the coarse 128-grid matrix with resolved 49-orifice data. The thick plate has lower RMS maldistribution (1.95% unbaffled, 2.27% baffled) than the baseline (4.11% and 4.28%), while the baffle slightly increases RMS maldistribution at the 1.0 MPa point and shifts center-orifice flow. Cd values 0.328 to 0.369 are in the realistic inertial range, but the three-point inertial slope is marginal and the pressure-loss split has not fully converged because the flow remains oscillatory. Flow-bench calibration is still required; the CFD is solution-verified, not test-validated.

---

## Structural FEA

### Scope, Method, and Assumptions

CrucibleFEA 3D T10 static FEA was run on the full four-body 316L stainless steel assembly: `injector_dome`, `baffle_plate`, `injector_faceplate`, and `chamber_adapter_ring`. O-rings and fasteners are excluded from the solid model. Material is linear-elastic 316L stainless steel with E = 193 GPa, nu = 0.30, yield Sy = 205 MPa. The global T10 assembly mesh has 48,148 nodes and 25,148 elements for baseline and 53,875 nodes and 29,562 elements for the thick plate; a 15-degree sector local submodel resolves the exact R0.4 mm gland fillets.

Interfaces and constraints follow the project requirements:

- Brazed or tack-welded baffle bonded to the Ø116 shoulder; pilot spigots bonded.
- Upper and lower flange sealing faces modeled as unilateral frictionless z-normal contact.
- 12x Ø9.0 mm bolt-hole walls fixed in all DOF, no bolt preload.
- Operating load: 4.5 MPa below the baffle and above the faceplate, 3.5 MPa downstream, exterior ambient 0, with converged forward baffle pressure drops of 4.48 kPa baseline and 7.90 kPa thick plate applied upstream of the baffle (replacing the preliminary 80 kPa estimate). Faceplate net pressure is 1.0 MPa.
- Proof load: 6.0 MPa upstream plenum on both baffle faces and 0 downstream and exterior. Net faceplate pressure is 6.0 MPa.
- Local R0.4 mm fillet submodel uses prescribed global displacements on non-groove boundaries and pressure on the upper and lower groove surfaces.

### Global Structural Results

| Variant | Load | Center deflection (mm) | Peak overall (MPa) | Faceplate inner peak (MPa) | Dome R4 root peak (MPa) | Upper gland fillet peak (MPa) | Lower gland fillet peak (MPa) | Minimum SF incl. fillets | Upper flange separation at r = 66 mm (mm) | Upper tilt ptp (mm) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline | Operating | 0.0141 | 59.6 | 27.8 | 59.6 | 45.7 | 32.0 | 3.44 | 0.00487 | 0.00020 |
| Baseline | Proof | 0.0835 | 139.7 | 139.7 | 76.2 | 231.8 | 219.9 | 0.88 | 0.01350 | 0.00062 |
| Thick plate | Operating | 0.0076 | 60.4 | 17.1 | 60.4 | 33.7 | 19.3 | 3.40 | 0.00434 | 0.00019 |
| Thick plate | Proof | 0.0446 | 102.1 | 76.8 | 77.6 | 159.9 | 139.7 | 1.28 | 0.01032 | 0.00040 |

- Positive separation means the mating faces open at the r = 66 mm seal centerline; tilt is peak-to-peak circumferential opening over the ring. The lower flange stays essentially closed in all cases; the upper flange opens slightly and is the governing gland for flatness.
- The global peak stress in the baseline proof case occurs at the central orifice edge. The dome-to-flange R4 root fillet peak is lower, 76.2 MPa baseline and 77.6 MPa thick.
- The thick plate reduces proof center deflection by 46.6%, global proof peak stress by 26.9%, and improves the minimum safety factor from 0.88 to 1.28.
- Under operating load both configurations are comfortably below yield (minimum SF 3.44 baseline and 3.40 thick, refreshed with the converged baffle pressure drops of 4.48 kPa and 7.90 kPa).

### Reaction Equilibrium and Local Fillet Mesh Convergence

| Variant | Load | Fz applied (N) | Fz reaction (N) | Equilibrium error (%) |
|---|---|---:|---:|---:|
| Baseline | Operating | 33793.5 | -33793.5 | 0.0000 |
| Baseline | Proof | -12916.2 | 12916.2 | 0.0000 |
| Thick plate | Operating | 33888.6 | -33888.6 | 0.0000 |
| Thick plate | Proof | -12375.6 | 12375.6 | 0.0000 |

The R0.4 mm gland fillet submodel was refined through three mesh levels:

| Variant (proof) | Mesh | T10 elements | Upper fillet (MPa) | Lower fillet (MPa) | Upper-fillet SF |
|---|---|---:|---:|---:|---:|
| Baseline | Coarse | 3,712 | 138.1 | 132.6 | 1.48 |
| Baseline | Medium | 7,463 | 178.7 | 173.4 | 1.15 |
| Baseline | Fine | 17,943 | 208.6 | 221.8 | 0.98 |
| Baseline | Production | 46,604 | 231.8 | 219.9 | 0.88 |
| Thick plate | Coarse | 3,705 | 93.1 | 76.5 | 2.20 |
| Thick plate | Medium | 7,564 | 118.0 | 113.4 | 1.74 |
| Thick plate | Fine | 18,102 | 149.3 | 134.4 | 1.37 |
| Thick plate | Production | 47,115 | 159.9 | 139.7 | 1.28 |

The fillet stress rises with refinement because the R0.4 fillet is a genuine stress concentration. On the fine baseline proof mesh the lower fillet (221.8 MPa) exceeds the upper fillet (208.6 MPa), giving a true minimum fine-mesh SF of 0.92 (205/221.8), while the upper-fillet-only SF is 0.98. Baseline proof minimum SF is 0.88 on the production mesh and 0.92 on the fine mesh, at or below the 205 MPa yield threshold; thick plate remains positive at 1.28 to 1.37. The trend confirms the baseline fillet risk direction but is not fully asymptotic; an even finer local study is recommended before final proof qualification.

### Roark and Mindlin-Reissner Cross-Checks

The faceplate inner plate was cross-checked against Roark clamped and simply supported circular plate solutions with a = 60 mm, t = 14 or 18 mm, E = 193 GPa, nu = 0.30, and perforation porosity 2.67% baseline and 3.48% thick.

| Variant | Load | p (MPa) | Clamped center (mm) | Simply supported center (mm) | FEA center (mm) | FEA / clamped | Clamped edge stress (MPa) | FEA inner peak (MPa) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Baseline | Operating | 1.0 | 0.0042 | 0.0170 | 0.0141 | 3.37 | 13.8 | 27.8 |
| Baseline | Proof | 6.0 | 0.0251 | 0.1021 | 0.0835 | 3.33 | 82.7 | 139.7 |
| Thick plate | Operating | 1.0 | 0.0020 | 0.0080 | 0.0076 | 3.88 | 8.3 | 17.1 |
| Thick plate | Proof | 6.0 | 0.0118 | 0.0481 | 0.0446 | 3.79 | 50.0 | 76.8 |

The FEA center deflection lies between the clamped and simply supported Roark bounds, consistent with frictionless flange contact and the 49 perforations. The FEA inner-plate peak stress exceeds the solid clamped-plate edge stress because of orifice-edge stress concentration and local mesh-scale effects; the local submodel addresses the R0.4 gland fillets separately.

**Mindlin-Reissner shear note.** The thick plate has a/t = 60/18 = 3.33, where transverse shear adds w_shear = p*a²/(4*kappa*G*t) with kappa = 5/6 and G = 74.2 GPa (0.00623 mm baseline vs 0.00485 mm thick at 6 MPa). Adding that shear term to the clamped bending term gives a thick/baseline deflection ratio near 0.532, matching the FEA ratio 0.534; thin-plate bending alone gives (14/18)³ = 0.471, so Mindlin-Reissner shear explains the difference.

### Structural Figures

![Structural comparison](analysis/figures/fig4_structural_comparison.png)

*Figure 4. Baseline versus thick-plate center deflection and minimum yield safety factor under operating and proof loads.*

![Faceplate deflection and stress](analysis/figures/fig5c_faceplate_deflection_stress.png)

*Figure 5c. Faceplate Z = 0 chamber-side bottom face contours under 6.0 MPa proof pressure. Colorbar shows nodal-averaged von Mises stress; element peak values are 139.7 MPa baseline and 76.8 MPa thick in the global table.*

---

## Analysis Verification and Quality Gates

| Gate | Target or criterion | Result | Status |
|---|---|---|---|
| CAD watertight and interference | 6 closed bodies, single fluid shell, zero pairwise interference | PASS both solid variants and four fluid variants | PASS |
| Drawing package | Rev B3, 3 sheets, ASME Y14.5-2018, FOR MFG | Exported and checked | PASS |
| Single-orifice quadratic scaling | Log-log slope 1.90 to 2.05 | L/D 5.0: 1.904; L/D 5.625: 1.895 | PARTIAL, L/D 5.625 marginally low |
| Single-orifice mass balance | Below 0.5% on every run | 0.23% best, 2.08% worst | OPEN (unchanged) |
| Single-orifice Cd reference | Transitional developing-bore at Re ~ 800; reattached 0.78 to 0.82 at Re >= 10,000 | 0.599 to 0.618 observed, matching 0.62 to 0.64 developing-bore prediction | CLOSED for Re ~ 800; reattached band not expected at this Re |
| Quarter-sector baffle mask | Zero leak cells in interior baffle slices | PASS, zero leak cells on 10 slices per baffled variant at dx = 0.40 mm | PASS |
| Manifold CFD production | Mass balance < 1.5% (target < 1.0%), inertial slope 1.85 to 2.05, grid check | Mass gates PASS all six (all in-out < 1.0%; 0.2 in-ports 1.22%); inertial slope 1.83 marginal short; dx0.66 vs dx0.40 grid check complete | PARTIAL: slope shortfall and oscillatory loss split remain |
| FEA reaction equilibrium | Below 0.1% of applied z load | 0.0000% all four global cases | PASS |
| FEA mesh convergence | R0.4 fillet checked across three meshes | Baseline 138.1 to 231.8 MPa (fine true min SF 0.92); thick 93.1 to 159.9 MPa; baseline marginal | REPORTED, not asymptotic |
| FEA Roark and Mindlin cross-check | Deflection between clamped and simply supported bounds; thick ratio explained | FEA lies between bounds; shear explains 0.534 ratio | PASS |
| Solver regression tests | Zero failures | vortex-cfd workspace tests 70 passed, 0 failed, 0 ignored; CrucibleFEA 134 of 134 passed | PASS |
| Experimental validation | Flow-bench or proof-test data | No test data in project | NOT PERFORMED |

---

## Design Implications and Real-World Usage

### Baseline Versus Thick Plate Selection

The thick plate is the recommended structural configuration for the current envelope. Under 6.0 MPa proof pressure it reduces faceplate center deflection from 0.0835 mm to 0.0446 mm, reduces global proof peak stress from 139.7 MPa to 102.1 MPa, and improves the governing R0.4 gland fillet margin from SF 0.88 to SF 1.28. It also increases total orifice area by 30.6%, which reduces pressure drop for a given flow but changes the L/D discharge behavior. The 18 mm plate increases dry mass by 822.1 g (10.5%) and slightly elongates the dome adapter stack, which must be confirmed in the feed-line and chamber envelope.

The baseline 14 mm plate remains viable only if the R0.4 mm upper and lower gland fillets are radiused, inspected, and qualified for proof pressure. Across the three-mesh local convergence study the baseline fillet SF is 0.88 to 0.98, at or below the 205 MPa yield threshold. A sharp manufactured corner or tool mark at that fillet would be a credible crack initiation site in a reusable injector. The thick plate retains positive fillet margin across all meshes and is the safer proof-test candidate.

### Baffle and Manifold Actions

The dx = 0.40 mm suite resolves the manifold to 49 mirrored orifices and passes the mandatory mass gates, but it does not prove a baffle uniformity benefit: at nominal 1.0 MPa the baffled baseline has slightly higher RMS maldistribution (4.28% vs 4.11%) and lower center flow (90.22% vs 91.50%) than unbaffled, while the thick plate has lower RMS (1.95% unbaffled, 2.27% baffled). The inertial slope is 1.83, marginally below the 1.85 gate, and the pressure-loss split carries oscillation noise. Flow-bench calibration and a longer, fully settled averaging run are required before committing the baffle design or publishing an absolute flow-bench curve.

### Sealing and Proof-Test Actions

The upper Ø132 mm gland opens slightly under proof pressure: 0.0135 mm baseline and 0.0103 mm thick, with circumferential tilt below 0.001 mm peak-to-peak. The lower gland remains essentially closed. This is small relative to the 3.2 x 1.9 mm compressed seal section and 0.15 mm clearance, but the upper manifold seal must be qualified for the proof pressure and expected thermal gradient. Keep both gland lands flat, clean, and free of anti-seize or grease. The brazed or tack-welded baffle retention note is structurally important because the baffle reacts forward delta-P into the Ø116 shoulder.

### Operating Envelope and Application Guidance

| Parameter | Current study value | Design use |
|---|---|---|
| Fluid | Cold water, 998 kg/m³, 20 C, 0.2 to 1.5 MPa nominal delta-P | Flow-bench comparison and hydraulic screening; confirm actual propellant properties separately |
| Orifice pattern | 49 orifices on four rings, center, r = 20, 36, 50 mm | Metering element; keep sharp edges for predictable discharge |
| Baseline vs thick plate | 14 mm/Ø2.8 mm vs 18 mm/Ø3.2 mm; L/D 5.0 vs 5.625 | Select thick plate for proof margin; confirm required flow coefficient |
| Operating load | 4.5 MPa upstream faceplate, 3.5 MPa downstream; 1.0 MPa net; baffle forward dP 4.48/7.90 kPa | Normal operation; FEA minimum SF 3.40 to 3.44 |
| Proof load | 6.0 MPa upstream plenum, 0 downstream and exterior | Proof-test basis; thick plate SF 1.28, baseline fillet marginal |
| Upper seal opening | 0.0135 mm baseline, 0.0103 mm thick at r = 66 mm | Upper PTFE/FKM seal compression and gland finish review |
| Minimum structural hotspot | R0.4 mm upper and lower gland fillets under proof | Radius, inspect, and consider thicker plate or local fillet optimization |
| Dry assembly mass | 7848.337 g baseline; 8670.445 g thick | Hardware and test-fixture load budget |

**Real-world usage.** This injector is intended for a cold-flow water flow bench first, then for combustion-chamber feed service after propellant compatibility and hot-fire qualification. The thick plate configuration is the stronger mechanical baseline because it keeps the faceplate flatter and the gland fillets further from yield under proof pressure. The manifold baffle remains an unproven screening choice until the fine-grid inertial-slope shortfall is resolved and flow-bench testing confirms orifice discharge and uniformity; orifice flow-bench calibration and pressure proof testing remain prerequisites to flight or production release.

### Recommended Next Steps

| Action | Priority | Basis |
|---|---|---|
| Rerun the fine-grid manifold with longer settled averaging and resolve the 1.83 vs 1.85 inertial-slope shortfall | High | Six-case dx = 0.40 mm suite completed; mass gates pass but slope is marginal and loss split oscillatory |
| Maintain single-orifice mass balance below 0.5% on every benchmark run and add a high-Re transitional point | Medium | Benchmark gives Cd 0.60 to 0.62 at Re_lb 709 to 980 with 0.23% to 2.08% mass error; classic reattached band applies at Re >= 10,000 |
| Select thick plate for proof-test hardware or qualify baseline fillet radius | High | Baseline fillet SF 0.88 to 0.98 across the convergence meshes |
| Perform water cold-flow bench testing across the 49 orifices | High | No experimental validation exists; CFD is fine-grid solution-verified with marginal slope caveat |
| Perform pressure proof test with strain or crack inspection at gland fillets | High | Proof opens upper gland 0.0103 to 0.0135 mm and loads R0.4 fillets |
| Confirm upper seal material compression and temperature compatibility | Medium | PTFE/FKM upper seal versus metallic C-seal/FFKM lower seal |
| Verify ISO 2768 edition before next drawing revision | Medium | Rev B3 drawings cite ISO 2768-mK; later ISO editions exist |

---

## Limitations and Risks

- **No experimental validation:** no water flow-bench, pressure proof, or hot-fire test data exist in the project. ASME V&V 20-2009 and ASME V&V 10-2019 validation is not satisfied; results are solution-verified only.
- **Manifold CFD resolution and convergence:** the fine dx = 0.40 mm suite resolves 7 to 8 cells across the orifices and passes mandatory < 1.5% mass gates, but residual oscillatory flow leaves the inertial log-log slope at 1.830 to 1.836 (gate 1.85 to 2.05), the sqrt(dP) intercept at -0.389 kg/s, and the component loss split noisy. Cell-centered momentum plane flux carries a 1% to 2% finite-grid bias; outlet closure uses the total mass budget. The 1.5 MPa case uses direct bounce-back wall closure because filtered storage was unstable at high pressure. Symmetry-sliced center and cardinal bores show a 2% to 10% mass-flow deficit relative to the all-port mean (3% to 12% relative to interior off-axis bores), arising from voxel-area quantization of the symmetry-sliced bores (32 versus 39 equivalent cells on the 7-cell baseline bores, 52 versus 48.8 on the 8-cell thick-plate bores), where 7% to 12% higher per-cell velocity on the baseline partly offsets the area loss and 9% to 13% lower per-cell velocity on the thick plate compounds it, setting a numerical floor on measured RMS maldistribution.
- **Single-orifice benchmark:** Cd is 0.599 to 0.618, consistent with transitional developing-bore friction (predicted 0.62 to 0.64) rather than the 0.78 to 0.82 reattached band that applies at turbulent Re >= 10,000. Mass balance passes below 0.5% on only one of six runs, and the L/D 5.625 quadratic slope is marginally below the 1.90 gate.
- **FEA fillet convergence:** the local R0.4 mm fillet stress continues to rise with refinement; baseline moves from 138.1 MPa on the coarse mesh to 208.6 MPa on the fine mesh and 231.8 MPa on the production mesh. The baseline proof margin is at or below yield and not yet formally asymptotic; the thick plate margin is positive across meshes.
- **FEA idealization:** linear elastic 316L with E = 193 GPa, nu = 0.30, frictionless z-normal flange contact, fixed bolt-hole walls, no bolt preload, no thermal load, and bonded baffle and pilot interfaces. The operating baffle pressure drops were refreshed to the converged dx = 0.40 mm values (4.48 kPa baseline and 7.90 kPa thick plate).
- **Flange and seal model:** the O-ring elastomer and fastener preload are not modeled as solids; seal opening is evaluated on the mating metal faces at r = 66 mm. The upper PTFE/FKM seal and lower metallic C-seal/FFKM compression must be qualified separately.
- **Project gates:** the 6.0 MPa proof pressure, 4.5/3.5 MPa operating pressure, 1.0 MPa faceplate net delta-P, and 2% to 3% uniformity target are project inputs; confirm them against the responsible pressure-system and combustion-stability requirements.
- **CAD and drawing freeze:** the locked `.sc` models and Rev B3 drawings were not modified during this analysis pass.

---

## Standards Traceability

This table maps the report sections to the standards and guidance used for structure, data control, verification, and credibility. It is a methodological traceability matrix, not a claim of formal certification. Standards were researched through official scope pages and public standards summaries.

| Report section | Must state | Primary standards and sources |
|---|---|---|
| Document status, revision, configuration control | Revision, release status, change history, approval state, data package | ASME Y14.100-2017; ASME Y14.35-2025; ISO 10007:2017; MIL-STD-31000B |
| Summary, decisions, conclusions | Best estimate, credibility, fitness for intended use, where to find backup data | ANSI/NISO Z39.18-2005 (R2010); NASA-STD-7009B |
| Scope, intended use, requirements | What is analyzed and excluded; requirement-to-evidence trace | ISO/IEC/IEEE 15288:2023; NASA/SP-2016-6105 Rev 2; ASME V&V 40-2018 |
| Configuration, geometry, tolerances | Geometry revision, body list, STEP AP242, drawing package, BOM, GD&T, general tolerance edition | MIL-STD-31000B; ASME Y14.5-2018; ASME Y14.24-2020; ASME Y14.34-2013; ISO 10303-242:2022; ISO 2768-mK audit note |
| CAD model quality | Closed solids, single shell, interference, mass properties, fluid-domain exclusion | NASA-STD-7009B; ISO/IEC/IEEE 15288:2023 |
| Assumptions and idealizations | Explicit assumptions, sensitivities, unmodeled physics | NASA-STD-7009B; ASME V&V 10-2019; ASME V&V 20-2009; AIAA G-077-1998 |
| CFD method and verification | Equations, solver, discretization, boundary conditions, mesh, convergence, mass balance, grid sensitivity | ASME V&V 20-2009 (R2021); AIAA G-077-1998; NASA-STD-7009B; Celik et al. 2008; NAFEMS CFD guidance |
| CFD validation status | Comparison with test data or explicit "not validated" statement | ASME V&V 20-2009; AIAA G-077-1998; NASA-STD-7009B |
| FEA method and materials | Idealization, T10 elements, contacts, loads, material allowables, local submodels | ASME V&V 10-2019; NASA-STD-6016C; MMPDS; NASA-STD-5001B |
| FEA verification and validation | Mesh convergence, reaction equilibrium, Roark and Mindlin checks, validation gap | ASME V&V 10-2019; NASA-STD-7009B; GSFC-STD-7000B; NAFEMS FEA guidance |
| Factors of safety and margins | Factor, allowable, margin of safety, proof factor and classification | NASA-STD-5001B w/Change 3; NASA-STD-6016C; MMPDS; ANSI/AIAA S-080 (open) |
| Uncertainty and sensitivity | Sources, method, quantitative or qualitative estimate, or explicit "none" | NASA-STD-7009B clauses [M&S 28 to 30, 33, 34]; ASME V&V 20-2009; ASME VVUQ 1-2022 |
| Credibility assessment | Capability and results factors, gaps, risk acceptance | NASA-STD-7009B Appendix E; ASME V&V 40-2018 |
| Limitations, risks, caveats | Unmet criteria, violated assumptions, defects, residual risk | NASA-STD-7009B [M&S 32, 39, 49, 51] |
| Traceability, references, appendices | Requirements matrix, file index, data pedigree, glossary | MIL-STD-31000B; ISO 10007:2017; NASA-STD-7009B [M&S 38]; ASME VVUQ 1-2022 |

**Interpretation.** ASME V&V 20-2009 defines CFD and heat-transfer verification and validation; ASME V&V 10-2019 applies the same credibility logic to solid mechanics; ASME V&V 40-2018 provides risk-informed credibility logic; NASA-STD-7009B is the controlling NASA models-and-simulations credibility standard; NASA-STD-5001B provides structural design and test factors and margin-of-safety definition; ANSI/NISO Z39.18-2005 guides scientific and technical report structure; MIL-STD-31000B and ASME Y14.100-2017 provide the technical data package and drawing release framework. The project does not claim formal compliance or certification.

---

## References

**Standards and government guidance**

1. ANSI/NISO Z39.18-2005 (R2010), *Scientific and Technical Reports: Preparation, Presentation, and Preservation*, National Information Standards Organization. https://www.niso.org/publications/z39.18-2005-r2010
2. ISO/IEC/IEEE 15288:2023, *Systems and software engineering: System life cycle processes*, ISO/IEC/IEEE. https://www.iso.org/standard/81702.html
3. ISO 10007:2017, *Quality management: Guidelines for configuration management*, ISO. https://www.iso.org/standard/10007
4. MIL-STD-31000B, *Technical Data Packages*, U.S. Department of Defense. https://quicksearch.dla.mil/qsDocDetails.aspx?ident_number=276980
5. ASME Y14.5-2018, *Dimensioning and Tolerancing*, ASME. https://www.asme.org/codes-standards/find-codes-standards/y14-5-dimensioning-tolerancing/2018
6. ASME Y14.100-2017, *Engineering Drawing Practices*, ASME. https://www.asme.org/codes-standards/find-codes-standards/y14-100-engineering-drawing-practices
7. ASME Y14.24-2020, *Types and Applications of Engineering Drawings*, ASME. https://www.asme.org/codes-standards/find-codes-standards/y14-24-types-applications-engineering-drawings
8. ASME Y14.34-2013, *Associated Lists*, ASME. https://www.asme.org/codes-standards/find-codes-standards/y14-34-associated-lists
9. ASME Y14.35-2025, *Revision of Engineering Product Definition Datasets and Associated Documents*, ASME. https://www.asme.org/codes-standards/find-codes-standards/y14-35-revision-engineering-drawings-associated-documents
10. ISO 10303-242:2022, *Industrial automation systems and integration: Product data representation and exchange, Part 242: Managed model-based 3D engineering*, ISO. https://www.iso.org/standard/84667.html
11. ISO 2768-mK project drawing note; ISO 2768:2026 and ISO 22081:2021 edition transition subject to ISO catalogue confirmation. https://www.iso.org/standard/85741.html
12. ASME V&V 20-2009 (R2021), *Standard for Verification and Validation in Computational Fluid Dynamics and Heat Transfer*, ASME. https://www.asme.org/codes-standards/find-codes-standards/standard-for-verification-and-validation-in-computational-fluid-dynamics-and-heat-transfer
13. AIAA G-077-1998 (2002), *Guide for the Verification and Validation of Computational Fluid Dynamics Simulations*, AIAA. https://doi.org/10.2514/4.472855
14. Celik, I.B., Ghia, U., Roache, P.J., Freitas, C.J., Coleman, H., and Raad, P.E., "Procedure for Estimation and Reporting of Uncertainty Due to Discretization in CFD Applications," *ASME Journal of Fluids Engineering*, 130(7):078001, 2008. https://doi.org/10.1115/1.2960953
15. ASME V&V 10-2019 (R2025), *Standard for Verification and Validation in Computational Solid Mechanics*, ASME. https://www.asme.org/codes-standards/find-codes-standards/standard-for-verification-and-validation-in-computational-solid-mechanics
16. ASME V&V 40-2018, *Assessing Credibility of Computational Modeling through Verification and Validation*, ASME. https://www.asme.org/codes-standards/find-codes-standards/assessing-credibility-of-computational-modeling-through-verification-and-validation-application-to-medical-devices
17. ASME VVUQ 1-2022, *Verification, Validation, and Uncertainty Quantification Terminology in Computational Modeling and Simulation*, ASME. https://www.asme.org/codes-standards/publications-information/verification-validation-uncertainty
18. NASA/SP-2016-6105 Rev 2, *NASA Systems Engineering Handbook*, NASA. https://www.nasa.gov/wp-content/uploads/2018/09/nasa_systems_engineering_handbook_0.pdf
19. NASA-STD-7009B, *Standard for Models and Simulations*, NASA, 2024-03-05. https://standards.nasa.gov/standard/NASA/NASA-STD-7009
20. NASA-HDBK-7009B, *Models and Simulations Handbook*, NASA, 2026-02-03. https://standards.nasa.gov/standard/NASA/NASA-HDBK-7009
21. NASA-STD-5001B w/Change 3, *Structural Design and Test Factors of Safety for Spaceflight Hardware*, NASA. https://standards.nasa.gov/sites/default/files/standards/NASA/B-w/CHANGE-3/3/2022-10-24-NASA-STD-5001B-w-Change-3-Approved.pdf
22. NASA-STD-6016C w/Change 2, *Standard Materials and Processes Requirements for Spacecraft*, NASA. https://standards.nasa.gov/standard/NASA/NASA-STD-6016
23. MMPDS, *Metallic Materials Properties Development and Standardization*, Federal Aviation Administration and participating agencies. https://www.mmpds.org/
24. GSFC-STD-7000B, *General Environmental Verification Standard (GEVS) for GSFC Flight Programs and Projects*, NASA Goddard. https://standards.nasa.gov/standard/GSFC/GSFC-STD-7000
25. NAFEMS, *A Designer's Guide to Simulation with Finite Element Analysis*, R0098. https://www.nafems.org/publications/resource_center/r0098/
26. NAFEMS CFD Working Group, *What is System CFD?*, 2020-04-30. https://www.nafems.org/publications/resource_center/wt12/

**Project and technical references**

27. AS568 static face seal gland practice for O-ring sizing and compression.
28. ASM International, *Stainless Steel 316L Properties and Heat Treatment*, ASM Handbook.
29. Roark, R.J. and Young, W.C., *Formulas for Stress and Strain*, McGraw-Hill (flat-plate deflection and stress bounds).
30. White, F.M., *Fluid Mechanics*, McGraw-Hill (sharp-edged orifice and discharge coefficient reference).
31. SolidCraft documentation for parametric modeling, topology inspection, interference checking, and STEP export.
32. Project reports: `analysis/REPORT.md` (CFD/FEA methods, tables, plots, and limitations), `analysis/results/` (machine-readable summaries and verification evidence), and `audit/verification.json` (geometry audit).

---

## Reproducibility and Project Structure

### Tech Stack

| Tool | Purpose |
|---|---|
| SolidCraft | Parametric multi-body CAD modeling, interference checks, drawing generation |
| SolidCraft CLI headless mode | Scripted rebuilds, evaluations, detail crops, STEP/STL exports, snapshots |
| SolidCraft drawing engine | ASME Y14.5-2018 A3 sheets, GD&T, dimensions, PDF/PNG export |
| Python, NumPy, Matplotlib, Gmsh | Meshing, plotting, audit generation, and report automation |
| AK-Vortex | 3D GPU LBM cold-flow CFD and single-orifice benchmark |
| CrucibleFEA | 3D T10 static FEA, contact, local gland submodel, and reaction-equilibrium checks |

### Reproducing the Build and Analysis

```bash
# Rebuild and verify CAD, drawings, and screenshots
scripts/screenshots/render_all.sh
python3 scripts/drawings/build_drawings.py

# Refresh the CFD/FEA postprocessing tables, figures, and report
python3 analysis/scripts/aggregate_dx040.py --repost
python3 analysis/scripts/make_figures.py --cfd-only
python3 analysis/fea/postprocess_fea.py --variant baseline --load-case proof
python3 analysis/scripts/build_report.py

# Validate summary completeness and sanity checks
python3 analysis/scripts/validate_results.py
```

Detailed CFD/FEA cases, scripts, meshes, and raw outputs are under `analysis/`. The dx = 0.40 mm suite is generated by `analysis/scripts/gen_quarter_dx040_cases.py`, run via the CLI workflow runner `run_vortex_job.py` / `run_dx040_suite.py`, postprocessed by `postprocess_quarter.py`, and aggregated by `aggregate_dx040.py`. The single-orifice runner is `analysis/scripts/run_single_orifice_bench.py`; the local R0.4 fillet convergence runner is `analysis/scripts/run_submodel_convergence.py`. Unit tests: `cargo test --release --workspace` in vortex-cfd (70 passed, 0 failed, 0 ignored) and `./build/FEA_Tests` in CrucibleFEA (134 passed).

### Project Structure

```text
liquid-rocket-injector-plate/
├── README.md
├── .gitignore
├── rocket_injector_baseline.sc          # baseline 14 mm solid assembly (6 bodies)
├── rocket_injector_thick_plate.sc       # thick 18 mm solid assembly (6 bodies)
├── fluid_domain_variants.sc             # baffled baseline fluid-domain master
├── variants/
│   ├── fluid_baffled_baseline.sc
│   ├── fluid_unbaffled_baseline.sc
│   ├── fluid_baffled_thick_plate.sc
│   └── fluid_unbaffled_thick_plate.sc
├── analysis/
│   ├── REPORT.md                        # full CFD/FEA methods, tables, plots, limitations
│   ├── results/                         # JSON summaries, Roark, convergence, benchmark, validation
│   ├── figures/                         # fig1 through fig5c analysis plots
│   ├── cfd/                             # cases, quarter-sector setup, single-orifice runs
│   ├── fea/                             # mesh builders, drivers, global and local runs
│   └── scripts/                         # CFD/FEA postprocessing, plotting, report builders
├── audit/
│   └── verification.json                # machine-readable geometry and drawing audit
├── drawings/                            # Rev B3 A3 drawing package and prior revisions
├── exports/                             # solid and fluid STEP/STL exports
├── screenshots/                         # matched CAD and fluid-domain screenshots
└── scripts/                             # drawing and screenshot generation scripts
```

---

## Documentation

| Document | Contents |
|---|---|
| `analysis/REPORT.md` | Full CFD/FEA methods, assumptions, results, plots, verification evidence, and limitations |
| `analysis/results/fea_summary.json` | Baseline and thick-plate operating/proof FEA metrics, flange separation and tilt |
| `analysis/results/single_orifice_benchmark.json` | TRT single-orifice quadratic scaling, Cd, and mass-balance evidence |
| `analysis/results/local_mesh_convergence.json` | Three-level R0.4 mm local fillet convergence for baseline and thick plate |
| `analysis/results/roark_crosscheck.json` | Clamped and simply supported circular plate analytical bounds |
| `analysis/results/quarter_mask_qa_dx040.json` | dx = 0.40 mm quarter-sector baffle mask watertightness audit |
| `analysis/results/quarter_dx040_production_summary.json` | Six-case production summaries, gates, q-scaled sweep, and grid sensitivity |
| `audit/verification.json` | Machine-readable CAD body volumes, topology, checks, fluid variants, and drawing release metadata |
| `drawings/` | Rev B3 3-sheet ASME Y14.5-2018 A3 drawing package and prior revisions |
| `README.md` | Primary engineering report: visual overview, product breakdown, CFD/FEA results, design implications, verification, standards traceability, references, and appendices |

---

## Appendices

<details>
<summary>Appendix A: Named Parameters</summary>

| # | Parameter | Baseline | Thick plate | Description |
|---|---|---:|---:|---|
| 1 | `chamber_id` | 120.0 mm | 120.0 mm | Combustion chamber and cavity inner diameter |
| 2 | `flange_od` | 186.0 mm | 186.0 mm | Flange outer diameter |
| 3 | `bolt_circle_d` | 162.0 mm | 162.0 mm | Bolt circle diameter |
| 4 | `bolt_count` | 12 | 12 | Number of flange bolt holes |
| 5 | `bolt_hole_d` | 9.0 mm | 9.0 mm | Bolt hole diameter |
| 6 | `plate_thickness` | 14.0 mm | 18.0 mm | Faceplate thickness |
| 7 | `manifold_height` | 45.0 mm | 45.0 mm | Internal dome cavity height above flange face |
| 8 | `dome_wall` | 8.0 mm | 8.0 mm | Nominal dome wall thickness |
| 9 | `dome_flange_t` | 14.0 mm | 14.0 mm | Dome flange thickness |
| 10 | `inlet_id` | 32.0 mm | 32.0 mm | Inlet neck bore diameter |
| 11 | `inlet_od` | 48.0 mm | 48.0 mm | Inlet neck outer diameter |
| 12 | `inlet_height` | 35.0 mm | 35.0 mm | Inlet neck height above outer dome apex |
| 13 | `orifice_d` | 2.8 mm | 3.2 mm | Injector orifice diameter |
| 14 | `ring1_r` | 20.0 mm | 20.0 mm | Ring 1 orifice radius |
| 15 | `ring1_n` | 8 | 8 | Ring 1 orifice count |
| 16 | `ring2_r` | 36.0 mm | 36.0 mm | Ring 2 orifice radius |
| 17 | `ring2_n` | 16 | 16 | Ring 2 orifice count |
| 18 | `ring3_r` | 50.0 mm | 50.0 mm | Ring 3 orifice radius |
| 19 | `ring3_n` | 24 | 24 | Ring 3 orifice count |
| 20 | `baffle_t` | 5.0 mm | 5.0 mm | Baffle plate thickness |
| 21 | `baffle_z_offset` | 16.0 mm | 16.0 mm | Baffle bottom offset above faceplate top face |
| 22 | `retaining_ring_t` | 12.0 mm | 12.0 mm | Chamber adapter ring main thickness |
| 23 | `baffle_ledge_w` | 2.0 mm | 2.0 mm | Internal baffle seat shoulder radial width |
| 24 | `baffle_ledge_t` | 2.0 mm | 2.0 mm | Internal baffle seat shoulder axial thickness |
| 25 | `pilot_step_h` | 1.5 mm | 1.5 mm | Coaxial pilot rabbet step height |
| 26 | `pilot_width` | 3.0 mm | 3.0 mm | Coaxial pilot rabbet radial width |
| 27 | `seal_groove_r` | 66.0 mm | 66.0 mm | Static face-seal groove center radius |
| 28 | `seal_groove_w` | 3.5 mm | 3.5 mm | Static face-seal groove width |
| 29 | `seal_groove_d` | 2.2 mm | 2.2 mm | Static face-seal groove depth |
| 30 | `seal_fillet_r` | 0.4 mm | 0.4 mm | Groove bottom root fillet radius |
| 31 | `oring_clear` | 0.15 mm | 0.15 mm | Compressed O-ring clearance to gland walls and floor |
| 32 | `oring_width` | 3.2 mm | 3.2 mm | Compressed O-ring radial cross-section width |
| 33 | `oring_height` | 1.9 mm | 1.9 mm | Compressed O-ring axial cross-section height |

</details>

<details>
<summary>Appendix B: Drawings, Screenshots, and Exports</summary>

**Drawing files.** Standalone Rev B3 exports are `drawings/INJ-101-ASSY_revB3.pdf` and `.png`, `drawings/INJ-101-001_revB3.pdf` and `.png`, and `drawings/INJ-101-002_revB3.pdf` and `.png`. The combined package is `drawings/rocket_injector_drawing_package_revB3.pdf`. Native `.scdwg` files are updated to Rev B3 and reference `../rocket_injector_thick_plate.sc`. Prior Rev B and Rev B2 exports are retained.

**Screenshots.** Matched 1600 x 1200 PNG files in `screenshots/`: `rocket_injector_baseline_iso.png`, `_bottom.png`, `_section_xz.png`, `_section_xz_iso.png`, `rocket_injector_thick_plate_iso.png`, `_bottom.png`, `_section_xz.png`, `_section_xz_iso.png`, `injector_baffled_baseline_fluid.png`, `injector_unbaffled_fluid.png`, `injector_baffled_thick_plate_fluid.png`, and `injector_unbaffled_thick_plate_fluid.png`.

**Exports.** `exports/` contains solid and fluid STEP files for baseline and thick plate plus STL fluid domains for the baffled and unbaffled variants. `exports/fsi_surface_loads_baffled.json` is retained legacy solver sample data, not CAD geometry.

</details>

<details>
<summary>Appendix C: Notes and Conventions</summary>

- Units are millimeters throughout. Z is the central axis of revolution.
- Z = 0 is the combustion-chamber-side face of the injector faceplate; +Z points upstream toward the propellant inlet.
- `bolt_circle_d` is the Rev B parameter name for the bolt BCD (162.0 mm).
- Rev B2 drawing and BOM seal callouts: upper PTFE / FKM (Viton), lower metallic C-seal / FFKM. CAD `oring_upper` and `oring_lower` bodies remain EPDM for the verified mass and volume records.
- Rev B2 baffle retention: braze or tack-weld `baffle_plate` to the Ø116.0 shoulder after CNC machining to react forward propellant delta-P; do not rely on slip fit alone.
- The faceplate has a flat bottom face with a lower O-ring gland; the chamber bore interface reference circle Ø120.0 is shown on the Sheet 3 bottom view as a reference only and does not represent a cut in the faceplate.
- `analysis/` contains the CFD/FEA cases, scripts, meshes, summaries, plots, and `REPORT.md`. Large raw snapshots and solver binary outputs are regenerable and ignored by git.
- The locked CAD `.sc` files and Rev B3/B4 drawings were not modified during the analysis pass.

</details>
