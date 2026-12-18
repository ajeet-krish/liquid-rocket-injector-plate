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

**Document status:** Revision B/CAD geometry locked, Rev B3 drawings (FOR MFG), CFD and FEA analysis pass documented. **Model credibility status:** CAD geometry verified; FEA solution-verified with equilibrium, mesh-convergence, and Roark checks; CFD partially verified with an inertial single-orifice benchmark and coarse-grid manifold study, but the high-resolution quarter-sector production matrix remains pending. Not test-validated: no flow-bench or proof-test data exist in the project.

| Document control | Value |
|---|---|
| Document | Engineering technical report and project README |
| Geometry | Revision B, locked; baseline 14 mm plate and thick 18 mm plate variants |
| Drawings | Rev B3, 3-sheet ASME Y14.5-2018 A3 package, status FOR MFG |
| Analysis baseline | AK-Vortex 3D LBM CFD and CrucibleFEA 3D T10 static FEA |
| Validation status | CAD geometry verified; FEA solution-verified; CFD partially verified, not test-validated |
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
      <em>XZ mid-plane speed and streamlines: unbaffled inlet jet impingement (top) versus baffled diffused plenum flow (bottom)</em>
    </td>
    <td width="50%" align="center">
      <img src="analysis/figures/fig5b_orifice_exit_velocity_map.png" alt="Orifice exit velocity uniformity maps" width="100%"/>
      <br/>
      <em>49-orifice exit velocity map: coarse 128-grid result used for qualitative comparison only, pending the fine quarter-sector production matrix</em>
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
| CFD single-orifice benchmark | Quadratic inertial scaling confirmed near the 1.90 gate; Cd 0.60 to 0.62 | Low-speed TRT LBM is stable and inertial; classic reattached Cd 0.78 to 0.82 not yet shown |
| Full manifold CFD matrix | 128-grid production matrix under-resolved; 23% to 36% mass imbalance; high-resolution quarter-sector run pending | Do not use the 128-grid matrix to claim the 2% to 3% uniformity goal; complete the quarter-sector matrix |
| Legacy 256-grid baseline reference | Baffle raises center port flow from 95.2% to 102.4% of mean; RMS maldistribution 2.57% unbaffled vs 2.97% baffled | Baffle shifts central jet impingement but does not yet demonstrate global uniformity below 2% to 3% |
| Credibility | CAD verified; FEA solution-verified; CFD partially verified | Perform flow-bench and proof testing before flight or production release |

### Headline Performance

| Configuration | FEA proof center deflection (mm) | FEA proof global peak (MPa) | Minimum proof SF incl. fillets | Upper gland opening at r = 66 mm (mm) | CFD status |
|---|---:|---:|---:|---:|---|
| Baseline, 14 mm plate, Ø2.8 mm orifices | 0.0835 | 139.7 | 0.88 | 0.01350 | 256-grid legacy Cd 0.292 to 0.320; RMS 2.57% to 2.97% |
| Thick plate, 18 mm plate, Ø3.2 mm orifices | 0.0446 | 102.1 | 1.28 | 0.01032 | 192-grid test Cd 0.186; fine quarter matrix pending |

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
| R3 | Single-orifice LBM benchmark: quadratic pressure-drop scaling, mass balance below 0.5%, Cd near classic values | TRT LBM, D = 20 cells, tau = 0.505, fixed-pressure outlet, six velocity cases | PARTIAL: slopes 1.904 and 1.895; Cd 0.599 to 0.618; mass error 0.23% to 2.08% | Project CFD gate; ASME V&V 20-2009; AIAA G-077-1998 |
| R4 | Manifold CFD matrix: 49-orifice uniformity, quadratic delta-P, mass balance below 1.0% on every production run | Quarter-sector TRT LBM production matrix | OPEN: 128-grid fallback matrix has 23% to 36% mass imbalance; fine quarter-sector run pending | Project CFD gate; ASME V&V 20-2009; NASA-STD-7009B |
| R5 | Quarter-sector baffle mask watertightness and zero false lateral void at Z around 33 mm | Coarse dx = 0.66 mm quarter baffled-baseline mask audit | PASS: zero leak cells on interior baffle slices; zero NaN | Project CFD geometry gate |
| R6 | FEA global reaction equilibrium below 0.1% of applied z load | Applied pressure versus fixed bolt-hole reaction sum | PASS: 0.0000% on all four global load cases | Project structural gate; ASME V&V 10-2019 |
| R7 | Faceplate proof-load deflection and stress checked against Roark bounds and Mindlin-Reissner shear | Clamped and simply supported circular plate bounds; local fillet submodel | PASS: FEA deflection between bounds; shear term explains thick/baseline ratio 0.534 vs 0.532 | Project structural check; Roark and Young |
| R8 | R0.4 mm gland fillet mesh convergence for baseline and thick plate proof | Three-level local T10 mesh refinement | REPORTED: baseline 138.1 to 208.6 MPa plus 231.8 production; thick 93.1 to 149.3 MPa plus 159.9 production; baseline remains marginal | Project mesh-sensitivity gate; ASME V&V 10-2019 |
| R9 | Proof-pressure static FEA: faceplate deflection, ligament stress, dome root stress, gland fillet stress, flange opening and tilt, minimum safety factor | 4-body 316L assembly, z-normal frictionless flange contact, fixed bolt holes, E = 193 GPa, nu = 0.30, Sy = 205 MPa | PASS with design action: thick plate SF 1.28; baseline fillet SF 0.88 | Project structural requirement; NASA-STD-5001B margin concept |
| R10 | Validation status stated explicitly | Assessment of available test data | Solution-verified FEA; CFD partially verified; not test-validated; no experimental dataset exists | ASME V&V 10-2019; ASME V&V 20-2009; NASA-STD-7009B |
| R11 | Solver and driver regression tests | Automated test suites | PASS: AK-Vortex workspace tests passed, 0 failed; CrucibleFEA 84 of 84 tests passed | Software verification; NASA-STD-7009B |

---

## CFD Analysis

### Scope, Method, and Solver Remediation

Cold-flow water CFD was run in AK-Vortex with a 3D D3Q19 LBM solver, Bouzidi sub-grid walls, and an inverted STL fluid mask. Fluid properties are water at 20 C, rho = 998 kg/m³ and mu = 1.002e-3 Pa s, isothermal, single phase, no cavitation. The nominal total delta-P sweep is 0.2, 0.5, 1.0, and 1.5 MPa from the Ø32.0 mm inlet neck to the chamber outlet, across the four manifold variants (baffled and unbaffled, baseline and thick plate).

The analysis pass included the following solver remediation:

- Closed side walls are enforced for all `internal_flow` cases. The earlier `open_sides` default leaked mass through lateral boundaries.
- TRT uses the magic-parameter ghost relaxation `omega_minus = 8*(2 - omega)/(8 - omega)`.
- A fixed-density anti-bounce-back outlet replaces the zero-gradient copy outlet.
- Quarter-sector mirror boundary handling is implemented: mirror on low y and low z, no-slip on high y and z, with 90-degree symmetry in the geometry.
- A `disable_les` switch is available for fixed-viscosity runs; the reported single-orifice benchmark uses tau = 0.505 with Smagorinsky LES.

### Single-Orifice Cd Benchmark

A standalone sharp-edged orifice benchmark was run before interpreting the 49-orifice manifold. Geometry uses D = 20 fluid cells across the bore, 2.5D x 2.5D upstream and downstream reservoirs, L/D = 5.0 (D = 2.8 mm) and L/D = 5.625 (D = 3.2 mm), TRT tau = 0.505, orifice lattice velocity 0.06 to 0.08, Re_lb 709 to 980, fixed-pressure outlet, 15,000 steps with averaging from step 10,000.

| Geometry | u_orifice (lattice) | Re_lb | dP_lattice | Cd | In-out mass error (%) | In-mid mass error (%) |
|---|---:|---:|---:|---:|---:|---:|
| L/D 5.0 | 0.0591 | 709.5 | 0.00470 | 0.6096 | 1.78 | 1.23 |
| L/D 5.0 | 0.0693 | 831.5 | 0.00635 | 0.6148 | 1.15 | 0.72 |
| L/D 5.0 | 0.0796 | 955.2 | 0.00828 | 0.6185 | 0.67 | 0.32 |
| L/D 5.625 | 0.0605 | 726.4 | 0.00510 | 0.5993 | 0.23 | 0.69 |
| L/D 5.625 | 0.0710 | 852.2 | 0.00688 | 0.6053 | 0.56 | 1.38 |
| L/D 5.625 | 0.0816 | 979.5 | 0.00899 | 0.6088 | 1.37 | 2.08 |

- Log-log slope of pressure drop versus orifice velocity: 1.904 at L/D 5.0 and 1.895 at L/D 5.625. The project gate is 1.90 to 2.05; the first passes and the second is marginally below.
- Cd range: 0.6096 to 0.6185 at L/D 5.0 and 0.5993 to 0.6088 at L/D 5.625. These sit near the classic short/unreattached band of 0.61 to 0.65, not the reattached thick-orifice band of 0.78 to 0.82.
- Mass balance gate below 0.5% passes on the L/D 5.625 u = 0.06 case (0.23%) but not on all six runs. The worst error is 2.08%.
- The benchmark confirms the quadratic inertial regime and low-speed TRT stability, but it does not yet demonstrate classic reattached Cd at L/D 5 to 5.625. That remains an open CFD validation item.

### Manifold CFD Status and Resolution Sensitivity

The full 16-case manifold matrix at 0.2, 0.5, 1.0, and 1.5 MPa nominal targets was executed at a 128-class grid with 10,000 LBM steps because the high-resolution quarter-sector matrix could not be completed within the available shared GPU budget. The 128-grid result is under-resolved at the orifices and is retained for qualitative comparison only:

| Case | Grid | Steps | Actual dP (MPa) | Mass flow (kg/s) | Cd overall | RMS maldist. (%) | Max maldist. (%) | In-out mass err. (%) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 128 baffled baseline, nominal 1.0 MPa | 128 x 124 x 124 | 10,000 | 1.3534 | 1.1956 | 0.0762 | 18.19 | 34.25 | 35.20 |
| 192 baffled baseline, u_lat = 0.02325 | 192 x 186 x 186 | 10,000 | 1.3639 | 2.9345 | 0.1864 | 10.75 | 21.97 | 2.08 |
| 256 legacy baffled baseline, u_lat = 0.02 | 256 x 248 x 248 | 5,000 | 0.7399 | 3.7093 | 0.3199 | 2.97 | 5.63 | 9.61 |
| 256 legacy unbaffled baseline, u_lat = 0.02 | 256 x 248 x 248 | 5,000 | 0.8054 | 3.5303 | 0.2918 | 2.57 | 4.82 | 7.84 |

- The 128-grid matrix has 22% to 36% inlet-to-outlet imbalance and 11.7% to 18.4% RMS maldistribution. It cannot resolve the 49-orifice area quantization and must not be used to prove the baffle benefit or the 2% to 3% uniformity goal.
- The 192-grid test improves mass balance to 2.08% and Cd to 0.1864, but its RMS maldistribution is still 10.75%. Grid refinement materially changes the answer; the coarse grid is not a validated hydraulic basis.
- The legacy 256-grid baseline is the closest available reference: Cd overall 0.292 to 0.320, RMS maldistribution 2.57% unbaffled and 2.97% baffled, and the baffle raises center orifice flow from 95.2% to 102.4% of mean. Even this result does not show global uniformity below 2% to 3%.
- Quarter-sector geometry (X >= 0, Y >= 0) was generated from the locked fluid STEP exports for all four variants. A coarse dx = 0.66 mm quarter baffled-baseline validation completed with zero NaN and a sealed baffle mask: zero leak cells on the interior baffle slices, with fluid only inside the three quarter-sector Ø16 windows at r = 38 mm. The target dx = 0.30 to 0.35 mm 16-case matrix and dx = 0.45 mm grid check are scripted in `analysis/scripts/run_quarter_fine.py`, but are not complete.

### CFD Figures and Interpretation

![Flow bench curve](analysis/figures/fig2_flow_bench_curve.png)

*Figure 2. Mass flow versus sqrt(delta-P) and overall/orifice-only Cd versus orifice Reynolds number from the coarse-grid matrix. The coarse-grid trend is reported for method traceability; complete the quarter-sector matrix before using absolute values for injector sizing.*

![Pressure loss breakdown](analysis/figures/fig3_pressure_loss_breakdown.png)

*Figure 3. Component pressure-loss breakdown at nominal 1.0 MPa. The coarse 128 grid assigns almost all loss to the orifices because the orifice bore is under-resolved; the legacy 256-grid baffle share is about 5% of total delta-P.*

![Orifice maldistribution](analysis/figures/fig1_orifice_maldistribution.png)

*Figure 1. Radial maldistribution profile across the four orifice rings. The 128-grid curves are under-resolved; legacy 256-grid baseline results show the baffle shifts center port flow from 95.2% to 102.4% of mean.*

![Orifice exit velocity map](analysis/figures/fig5b_orifice_exit_velocity_map.png)

*Figure 5b. Orifice exit velocity map with shared baseline color scale. The 128-grid result is qualitative pending the quarter-sector production matrix.*

**CFD design findings.** The TRT single-orifice benchmark confirms that the solver enters a quadratic inertial regime and stabilizes with fixed-pressure outlet boundaries. The full manifold hydraulic conclusion remains open: the coarse 128-grid matrix cannot prove baffle disambiguation, and the 256-grid legacy baseline shows a central-jet shift without proving uniform flow across all 49 orifices. The most important engineering requirement before hardware commit is the fine quarter-sector production run plus flow-bench comparison against the sharp-edged orifice Cd.

---

## Structural FEA

### Scope, Method, and Assumptions

CrucibleFEA 3D T10 static FEA was run on the full four-body 316L stainless steel assembly: `injector_dome`, `baffle_plate`, `injector_faceplate`, and `chamber_adapter_ring`. O-rings and fasteners are excluded from the solid model. Material is linear-elastic 316L stainless steel with E = 193 GPa, nu = 0.30, yield Sy = 205 MPa. The global T10 assembly mesh has 48,148 nodes and 25,148 elements for baseline and 53,875 nodes and 29,562 elements for the thick plate; a 15-degree sector local submodel resolves the exact R0.4 mm gland fillets.

Interfaces and constraints follow the project requirements:

- Brazed or tack-welded baffle bonded to the Ø116 shoulder; pilot spigots bonded.
- Upper and lower flange sealing faces modeled as unilateral frictionless z-normal contact.
- 12x Ø9.0 mm bolt-hole walls fixed in all DOF, no bolt preload.
- Operating load: 4.5 MPa below the baffle and above the faceplate, 3.5 MPa downstream, exterior ambient 0, with an 80 kPa forward baffle pressure-loss estimate applied upstream of the baffle. Faceplate net pressure is 1.0 MPa.
- Proof load: 6.0 MPa upstream plenum on both baffle faces and 0 downstream and exterior. Net faceplate pressure is 6.0 MPa.
- Local R0.4 mm fillet submodel uses prescribed global displacements on non-groove boundaries and pressure on the upper and lower groove surfaces.

### Global Structural Results

| Variant | Load | Center deflection (mm) | Peak overall (MPa) | Faceplate inner peak (MPa) | Dome R4 root peak (MPa) | Upper gland fillet peak (MPa) | Lower gland fillet peak (MPa) | Minimum SF incl. fillets | Upper flange separation at r = 66 mm (mm) | Upper tilt ptp (mm) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline | Operating | 0.0141 | 59.5 | 27.8 | 59.5 | 45.7 | 32.0 | 3.44 | 0.00486 | 0.00020 |
| Baseline | Proof | 0.0835 | 139.7 | 139.7 | 76.2 | 231.8 | 219.9 | 0.88 | 0.01350 | 0.00062 |
| Thick plate | Operating | 0.0076 | 60.3 | 17.1 | 60.3 | 33.7 | 19.3 | 3.40 | 0.00433 | 0.00019 |
| Thick plate | Proof | 0.0446 | 102.1 | 76.8 | 77.6 | 159.9 | 139.7 | 1.28 | 0.01032 | 0.00040 |

- Positive separation means the mating faces open at the r = 66 mm seal centerline; tilt is peak-to-peak circumferential opening over the ring. The lower flange stays essentially closed in all cases; the upper flange opens slightly and is the governing gland for flatness.
- The global peak stress in the baseline proof case occurs at the central orifice edge. The dome-to-flange R4 root fillet peak is lower, 76.2 MPa baseline and 77.6 MPa thick.
- The thick plate reduces proof center deflection by 46.6%, global proof peak stress by 26.9%, and improves the minimum safety factor from 0.88 to 1.28.
- Under operating load both configurations are comfortably below yield (minimum SF 3.44 baseline and 3.40 thick).

### Reaction Equilibrium and Local Fillet Mesh Convergence

| Variant | Load | Fz applied (N) | Fz reaction (N) | Equilibrium error (%) |
|---|---|---:|---:|---:|
| Baseline | Operating | 33893.5 | -33893.5 | 0.0000 |
| Baseline | Proof | -12916.2 | 12916.2 | 0.0000 |
| Thick plate | Operating | 33984.1 | -33984.1 | 0.0000 |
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

The fillet stress rises with refinement because the R0.4 fillet is a genuine stress concentration. Baseline proof minimum SF is 0.88 to 0.98 across meshes, at or below the 205 MPa yield threshold; thick plate remains positive at 1.28 to 1.37. The trend confirms the baseline fillet risk direction but is not fully asymptotic; an even finer local study is recommended before final proof qualification.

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
| Single-orifice mass balance | Below 0.5% on every run | 0.23% best, 2.08% worst | OPEN |
| Single-orifice Cd reference | 0.61 to 0.65 short; 0.78 to 0.82 reattached | 0.599 to 0.618 observed | OPEN for reattached band |
| Quarter-sector baffle mask | Zero leak cells in interior baffle slices | PASS, zero leak cells and zero NaN on coarse validation | PASS for mask geometry |
| Manifold CFD production | Mass balance below 1.0%, converged window, quadratic scaling, grid check | 128-grid fallback 23% to 36% mass imbalance; fine matrix pending | OPEN |
| FEA reaction equilibrium | Below 0.1% of applied z load | 0.0000% all four global cases | PASS |
| FEA mesh convergence | R0.4 fillet checked across three meshes | Baseline 138.1 to 231.8 MPa; thick 93.1 to 159.9 MPa; baseline marginal | REPORTED, not asymptotic |
| FEA Roark and Mindlin cross-check | Deflection between clamped and simply supported bounds; thick ratio explained | FEA lies between bounds; shear explains 0.534 ratio | PASS |
| Solver regression tests | Zero failures | AK-Vortex workspace tests passed; CrucibleFEA 84 of 84 passed | PASS |
| Experimental validation | Flow-bench or proof-test data | No test data in project | NOT PERFORMED |

---

## Design Implications and Real-World Usage

### Baseline Versus Thick Plate Selection

The thick plate is the recommended structural configuration for the current envelope. Under 6.0 MPa proof pressure it reduces faceplate center deflection from 0.0835 mm to 0.0446 mm, reduces global proof peak stress from 139.7 MPa to 102.1 MPa, and improves the governing R0.4 gland fillet margin from SF 0.88 to SF 1.28. It also increases total orifice area by 30.6%, which reduces pressure drop for a given flow but changes the L/D discharge behavior. The 18 mm plate increases dry mass by 822.1 g (10.5%) and slightly elongates the dome adapter stack, which must be confirmed in the feed-line and chamber envelope.

The baseline 14 mm plate remains viable only if the R0.4 mm upper and lower gland fillets are radiused, inspected, and qualified for proof pressure. Across the three-mesh local convergence study the baseline fillet SF is 0.88 to 0.98, at or below the 205 MPa yield threshold. A sharp manufactured corner or tool mark at that fillet would be a credible crack initiation site in a reusable injector. The thick plate retains positive fillet margin across all meshes and is the safer proof-test candidate.

### Baffle and Manifold Actions

The manifold CFD work is not yet complete enough to declare the baffle benefit proven. The legacy 256-grid baseline shows the intended mechanism: the baffle raises center orifice flow from 95.2% to 102.4% of mean, moving flow away from the central jet impingement zone. However, the RMS maldistribution is 2.57% unbaffled versus 2.97% baffled in that coarse result, so the global 2% to 3% uniformity goal is not satisfied. The 128-grid matrix is under-resolved and cannot be used as design evidence. The fine quarter-sector matrix at dx = 0.30 to 0.35 mm, with mass balance below 1.0% and grid check at dx = 0.45 mm, is required before committing the baffle design or publishing a flow-bench curve.

### Sealing and Proof-Test Actions

The upper Ø132 mm gland opens slightly under proof pressure: 0.0135 mm baseline and 0.0103 mm thick, with circumferential tilt below 0.001 mm peak-to-peak. The lower gland remains essentially closed. This is small relative to the 3.2 x 1.9 mm compressed seal section and 0.15 mm clearance, but the upper manifold seal must be qualified for the proof pressure and expected thermal gradient. Keep both gland lands flat, clean, and free of anti-seize or grease. The brazed or tack-welded baffle retention note is structurally important because the baffle reacts forward delta-P into the Ø116 shoulder.

### Operating Envelope and Application Guidance

| Parameter | Current study value | Design use |
|---|---|---|
| Fluid | Cold water, 998 kg/m³, 20 C, 0.2 to 1.5 MPa nominal delta-P | Flow-bench comparison and hydraulic screening; confirm actual propellant properties separately |
| Orifice pattern | 49 orifices on four rings, center, r = 20, 36, 50 mm | Metering element; keep sharp edges for predictable discharge |
| Baseline vs thick plate | 14 mm/Ø2.8 mm vs 18 mm/Ø3.2 mm; L/D 5.0 vs 5.625 | Select thick plate for proof margin; confirm required flow coefficient |
| Operating load | 4.5 MPa upstream faceplate, 3.5 MPa downstream; 1.0 MPa net | Normal operation; FEA minimum SF 3.40 to 3.44 |
| Proof load | 6.0 MPa upstream plenum, 0 downstream and exterior | Proof-test basis; thick plate SF 1.28, baseline fillet marginal |
| Upper seal opening | 0.0135 mm baseline, 0.0103 mm thick at r = 66 mm | Upper PTFE/FKM seal compression and gland finish review |
| Minimum structural hotspot | R0.4 mm upper and lower gland fillets under proof | Radius, inspect, and consider thicker plate or local fillet optimization |
| Dry assembly mass | 7848.337 g baseline; 8670.445 g thick | Hardware and test-fixture load budget |

**Real-world usage.** This injector is intended for a cold-flow water flow bench first, then for combustion-chamber feed service after propellant compatibility and hot-fire qualification. The thick plate configuration is the stronger mechanical baseline because it keeps the faceplate flatter and the gland fillets further from yield under proof pressure. The manifold baffle is the logical way to break up the central inlet jet, but the current CFD is a screening study; the fine quarter-sector LBM matrix, orifice flow-bench calibration, and pressure proof test are prerequisites to flight or production release.

### Recommended Next Steps

| Action | Priority | Basis |
|---|---|---|
| Complete the fine quarter-sector 16-case CFD matrix and dx = 0.45 mm grid check | High | Current production CFD is 128-grid under-resolved with 23% to 36% mass imbalance |
| Resolve single-orifice reattached Cd and maintain mass balance below 0.5% on every benchmark run | High | Current benchmark gives Cd 0.60 to 0.62 and 0.23% to 2.08% mass error; reattached band 0.78 to 0.82 not shown |
| Select thick plate for proof-test hardware or qualify baseline fillet radius | High | Baseline fillet SF 0.88 to 0.98 across the convergence meshes |
| Perform water cold-flow bench testing across the 49 orifices | High | No experimental validation exists; CFD is partially verified |
| Perform pressure proof test with strain or crack inspection at gland fillets | High | Proof opens upper gland 0.0103 to 0.0135 mm and loads R0.4 fillets |
| Confirm upper seal material compression and temperature compatibility | Medium | PTFE/FKM upper seal versus metallic C-seal/FFKM lower seal |
| Verify ISO 2768 edition before next drawing revision | Medium | Rev B3 drawings cite ISO 2768-mK; later ISO editions exist |

---

## Limitations and Risks

- **No experimental validation:** no water flow-bench, pressure proof, or hot-fire test data exist in the project. ASME V&V 20-2009 and ASME V&V 10-2019 validation is not satisfied; results are solution-verified only, and CFD is only partially verified.
- **Manifold CFD resolution:** the full 16-case matrix was run at 128-class grid, about 2.8 cells across the Ø2.8 mm baseline orifice, with 23% to 36% in-out mass imbalance. The 192-grid test still gives 10.75% RMS maldistribution and Cd 0.1864. The quarter-sector target grid and grid check are pending.
- **Single-orifice benchmark:** Cd is 0.599 to 0.618, in the short/unreattached range, rather than the 0.78 to 0.82 reattached band expected at L/D 5 to 5.625. Mass balance passes below 0.5% on only one of six runs, and the L/D 5.625 quadratic slope is marginally below the 1.90 gate.
- **FEA fillet convergence:** the local R0.4 mm fillet stress continues to rise with refinement; baseline moves from 138.1 MPa on the coarse mesh to 208.6 MPa on the fine mesh and 231.8 MPa on the production mesh. The baseline proof margin is at or below yield and not yet formally asymptotic; the thick plate margin is positive across meshes.
- **FEA idealization:** linear elastic 316L with E = 193 GPa, nu = 0.30, frictionless z-normal flange contact, fixed bolt-hole walls, no bolt preload, no thermal load, and bonded baffle and pilot interfaces. The 80 kPa operating baffle delta-P is a preliminary 256-grid estimate, not a converged fine-grid result.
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
python3 analysis/scripts/postprocess_cfd.py --run-dir analysis/cfd/runs/prod_baffled_baseline_128_dp1000 --variant baffled_baseline --out analysis/cfd/runs/prod_baffled_baseline_128_dp1000/summary.json
python3 analysis/fea/postprocess_fea.py --variant baseline --load-case proof
python3 analysis/scripts/make_figures.py
python3 analysis/scripts/build_report.py

# Validate summary completeness and sanity checks
python3 analysis/scripts/validate_results.py
```

Detailed CFD/FEA cases, scripts, meshes, and raw outputs are under `analysis/`. The single-orifice runner is `analysis/scripts/run_single_orifice_bench.py`; the quarter-sector fine-grid runner is `analysis/scripts/run_quarter_fine.py`; the local R0.4 fillet convergence runner is `analysis/scripts/run_submodel_convergence.py`. Unit tests: `cargo test --release --workspace` in AK-Vortex and `./build/FEA_Tests` in CrucibleFEA.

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
| `analysis/results/quarter_mask_qa.json` | Quarter-sector baffle mask watertightness audit |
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
