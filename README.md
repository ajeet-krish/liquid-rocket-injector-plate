# Liquid Rocket Injector Plate & Manifold CAD (Rev B3)

A parametric multi-body SolidCraft assembly of a liquid rocket injector plate, dome manifold, drop-in baffle, chamber adapter ring, and static seals, released at **Rev B3** with the verified Rev B solid geometry intact plus targeted drawing, BOM, seal-material, and documentation cleanup. The project includes rebuilt baseline and thick-plate solid assemblies, baffled and unbaffled CFD fluid domains, STEP and STL exports, matched screenshots, a machine-readable audit, and a standalone three-sheet ASME Y14.5-2018 A3 drawing package.

<p align="center">
  <img src="https://img.shields.io/badge/SolidCraft-parametric_CAD-2563eb?style=flat-square" />
  <img src="https://img.shields.io/badge/STEP-export_ready-16a34a?style=flat-square" />
  <img src="https://img.shields.io/badge/ASME_Y14.5--2018-3_sheets-7c3aed?style=flat-square" />
  <img src="https://img.shields.io/badge/CFD_FEA-handoff_geometry-f59e0b?style=flat-square" />
</p>

**Status:** Rev B3 CAD complete, with cold-flow CFD and pressure-vessel FEA analysis now documented in [`analysis/REPORT.md`](analysis/REPORT.md). The verified Rev B solid geometry is unchanged: baseline and thick-plate solid assemblies are closed and watertight with zero pairwise interference. Four fluid domains (baffled and unbaffled, baseline and thick-plate) are single connected closed bodies. STEP read-back matches the native models. The three-sheet Rev B3 drawing package is exported and checked.

## CFD and FEA Analysis (Rev B3)

Cold-flow CFD (AK-Vortex) and 3D static FEA (CrucibleFEA) cases, scripts, meshes, summaries and plots are stored under `analysis/`. Full details and limitations are in `analysis/REPORT.md`.

- CFD matrix: 16 runs at 0.2, 0.5, 1.0 and 1.5 MPa nominal delta-P targets, cold water, 10,000 LBM steps each. Due to shared GPU contention the full matrix was run on a 128-class grid, with a 192-grid test and the legacy 256-grid baseline outputs retained as resolution checks. The 128-grid production results are under-resolved at the 49 orifices (mass imbalance 23 to 36%, Cd 0.048 to 0.107) and are qualitative only; the legacy 256-grid baselines give Cd 0.292 to 0.320, RMS maldistribution 2.57% unbaffled vs 2.97% baffled, and raise center orifice flow from 95.2% to 102.4% with the baffle. The 2% to 3% global uniformity goal is not proven by these runs.
- FEA results: full 4-body 316L assembly, linear elastic E = 193 GPa, nu = 0.30, Sy = 205 MPa. Under 6.0 MPa proof pressure, baseline faceplate center deflection is 0.0835 mm vs 0.0446 mm for the thick plate; global peak stress is 139.7 MPa vs 102.1 MPa; the local R0.4 gland fillet peak is 231.8 MPa (SF 0.88, at/below yield) for the baseline vs 159.9 MPa (SF 1.28) for the thick plate. Upper flange opening at the Ø132 mm gland is 0.0135 mm baseline and 0.0103 mm thick, with circumferential tilt below 0.001 mm peak-to-peak.
- Plots: `analysis/figures/fig1_orifice_maldistribution.png` through `fig5c_faceplate_deflection_stress.png`.

## Revision B3 Drawing Polish

1. **Sheet 1 BOM and notes**
   - BOM Item 5 split into Item 5 `upper manifold seal`, Qty `1`, `PTFE / FKM (Viton)`, Unit Mass `3.080` g and Item 6 `lower chamber seal`, Qty `1`, `Metallic C-Seal / FFKM`, Unit Mass `3.080` g; title-block total mass remains `8670.445 g`.
   - Lower seal balloon on Section A-A updated from `5` to `6`; BOM columns widened so `UNIT MASS (g)`, `QTY`, material names, and `12X SHCS + NUTS/WASHERS` have zero clipping; General Assembly Notes lifted and tightened for clean footer clearance.
2. **Sheet 2 layout**
   - `DETAIL D` reduced from `3:1` to `2.5:1` for clear title-block margin; Manufacturing Notes `1` through `7` reflowed as one evenly spaced lower-left block; `Ø116.0 BAFFLE SEAT SHOULDER` and `8.0 WALL` lifted clear of adjacent lines.
3. **Sheet 3 layout**
   - `BOTTOM VIEW (-Z) SHOWERHEAD FACE` reduced to `0.70:1` and `SECTION C-C` reduced to `1:1`; both male pilot spigots remain `Ø180.0 g6 (-0.014/-0.039)`.
   - The `49X Ø3.2 ±0.02` concentric-ring callout block, Detail E O-ring groove callouts, and Manufacturing Notes `1` through `7` moved into the opened whitespace with at least 6 mm clear margin.
4. **Release files**
   - All three title blocks are `Rev B3`; standalone exports are `drawings/INJ-101-ASSY_revB3.pdf`/`.png`, `drawings/INJ-101-001_revB3.pdf`/`.png`, and `drawings/INJ-101-002_revB3.pdf`/`.png`; combined package is `drawings/rocket_injector_drawing_package_revB3.pdf`.

## Revision B2 Cleanup

1. **Seal material callouts**
   - Upper manifold seal: `PTFE / FKM (VITON)`.
   - Chamber-side lower seal: `METALLIC C-SEAL / FFKM`.
   - Updated on Sheet 1 BOM, title block, assembly notes, Sheet 2 and Sheet 3 mating-seal notes, and this README. The CAD `oring_upper` and `oring_lower` bodies retain the Rev B EPDM material assignment so the verified Rev B mass and volume records stay locked; the BOM and README seal callouts reflect the service/test seal materials.
2. **Baffle plate retention**
   - Sheet 1 Assembly Note 5 and Sheet 2 Manufacturing Note 4 now specify: `BRAZE OR TACK-WELD BAFFLE PLATE TO Ø116.0 SHOULDER AFTER CNC MACHINING TO REACT FORWARD PROPELLANT DELTA-P (DO NOT RELY ON SLIP FIT ALONE)`.
   - The CAD model remains the verified Rev B drop-in baffle seated on the internal Ø116.0 shoulder with zero solid interference.
3. **Drawing release and GD&T cleanup**
   - All three `.scdwg` files are updated to `Rev B2` and reference `../rocket_injector_thick_plate.sc`; the thick-plate document name is `rocket_injector_thick_plate` so drawing footers and PDF metadata no longer print `rocket_injector_baseline`.
   - Sheet 1 layout fixes: Section A-A lowered for top-border clearance, inlet-neck extension line anchored to the outer neck-to-dome fillet shoulder, Item 3 balloon pointed into the hatched faceplate body, and BOM/notes checked at 300 DPI.
   - Sheet 2 single-part fit is the female bore only: `Ø180.0 H7 (+0.040/-0.000)`, with Datum B attached to the dimension line and Perpendicularity `Ø0.025 | A` beneath it. Position `Ø0.1 | A | B` is stacked under the inlet bore `Ø32.0` dimension; layout collisions were cleared around Section B-B, Detail D, Top View, and wall/extension lines.
   - Sheet 3 single-part fits match the CAD external pilots: upper pilot spigot `Ø180.0 g6 (-0.014/-0.039)` with Datum B and Perpendicularity `Ø0.020 | A`; lower pilot spigot `Ø180.0 g6 (-0.014/-0.039)` with Position/Coaxiality `Ø0.025 | A | B`. Sheet 3 Scale is `AS NOTED`, overlapping callouts are separated, and notes are numbered 1 through 7.
   - Previous Rev B exports remain in `drawings/`; the Rev B2 PDF/PNG exports and combined Rev B2 package are new files.

## Revision B DFM Changes

1. **Drop-in baffle plate architecture**
   - The perforated horizontal baffle is a distinct solid body named `baffle_plate`, seated against a machined 2.0 mm wide by 2.0 mm thick internal shoulder inside `injector_dome` (shoulder inner diameter Ø116.0, bottom at Z = 39.0 in the thick-plate model).
   - The baffle is a line-to-line drop-in fit in the Ø120.0 bore and has zero solid volume overlap with the dome. Rev B2 manufacturing notes require brazing or tack-welding the baffle plate to the Ø116.0 shoulder after CNC machining to react forward propellant delta-P (do not rely on slip fit alone). The fluid domain has a matching ring cut so CFD sees the same shoulder.
2. **Upper and lower static face-seal glands**
   - The original upper O-ring groove in the top face of `injector_faceplate` was retained, and matching R0.4 root fillets were added at both bottom root edges.
   - A matching lower O-ring groove was cut into the bottom face of `injector_faceplate`, inboard of the 12-bolt circle, with the same 3.5 mm width, 2.2 mm depth, and R0.4 bottom root fillets.
   - Compressed seal bodies `oring_upper` and `oring_lower` were added with 3.2 x 1.9 mm rounded cross-sections and 0.15 mm clearance to gland walls, floor, and face. Both are strictly outside `fluid_domain`. The CAD bodies keep the Rev B EPDM material assignment for the verified mass record; Rev B2 drawing/BOM/README callouts specify the upper manifold seal as PTFE / FKM (VITON) and the chamber-side lower seal as METALLIC C-SEAL / FFKM.
3. **Coaxial pilot spigots and flange fastener clearance**
   - Added 1.5 mm tall, 3.0 mm radial coaxial pilot rabbets at both mating interfaces: `injector_dome` to `injector_faceplate`, and `injector_faceplate` to `chamber_adapter_ring`. Nominal CAD geometry is line-to-line Ø180.0. Rev B2 single-part drawing callouts are: dome female bore `Ø180.0 H7 (+0.040/-0.000)`; faceplate external pilots `Ø180.0 g6 (-0.014/-0.039)` for both the upper and lower spigots (upper with Datum B and Perpendicularity `Ø0.020 | A`, lower with Position/Coaxiality `Ø0.025 | A | B`).
   - Flange OD expanded from 180.0 mm to 186.0 mm and bolt circle from 156.0 mm to 162.0 mm. The radial clearance from the 12 bolt-hole centers (r = 81.0) to the outer tangency of the R4.0 dome root fillet (r = 72.0) is now 9.0 mm, above the 8.5 mm criterion (0.85 x 10 mm nominal head envelope), so all 12 fastener heads and washers seat on a flat flange land.
4. **Parametric and fluid-domain preservation**
   - All 22 original named parameters were preserved. New named parameters were added for the Rev B features.
   - Both solid variants and all four fluid-domain variants were rebuilt and verified.

## CAD Preview

| Isometric assembly (thick plate) | XZ section (thick plate) |
|---|---|
| ![Thick-plate isometric](screenshots/rocket_injector_thick_plate_iso.png) | ![Thick-plate XZ section](screenshots/rocket_injector_thick_plate_section_xz.png) |
| **Bottom showerhead view** | **Baffled thick-plate fluid domain** |
| ![Thick-plate bottom view](screenshots/rocket_injector_thick_plate_bottom.png) | ![Baffled thick-plate fluid](screenshots/injector_baffled_thick_plate_fluid.png) |

## Drawing Package Previews (Rev B3, A3, 3 Sheets)

| Sheet 1 of 3: Assembly, INJ-101-ASSY | Sheet 2 of 3: Injector Dome, INJ-101-001 |
|---|---|
| ![Sheet 1 assembly drawing](drawings/INJ-101-ASSY_revB3.png) | ![Sheet 2 injector dome drawing](drawings/INJ-101-001_revB3.png) |

| Sheet 3 of 3: Showerhead Faceplate, INJ-101-002 |
|---|
| ![Sheet 3 injector faceplate drawing](drawings/INJ-101-002_revB3.png) |

The three sheets are standalone ISO A3 landscape (420 x 297 mm) drawings using third-angle projection, ASME Y14.5-2018, ISO 2768-mK general tolerances, and Document status `FOR MFG`. The combined Rev B3 package is `drawings/rocket_injector_drawing_package_revB3.pdf`; previous Rev B2 and Rev B exports are retained.

## Project Summary

The Rev B assembly has six closed bodies:

| Item | Body | Qty | Material | Role |
|---|---|---|---|---|
| 1 | `injector_dome` | 1 | 316L stainless steel | Domed propellant manifold with inlet neck, 12-bolt flange, coaxial pilot lip, and internal 2.0 mm baffle seat shoulder |
| 2 | `baffle_plate` | 1 | 316L stainless steel | Drop-in perforated flow baffle, 12 flow windows, seated on the dome shoulder |
| 3 | `injector_faceplate` | 1 | 316L stainless steel | Showerhead plate with 49 metering orifices, upper and lower O-ring glands, bolt holes, and upper/lower pilot recesses |
| 4 | `chamber_adapter_ring` | 1 | 316L stainless steel | Chamber-side adapter ring with coaxial pilot lip, 12 bolt holes, and Ø120 chamber bore |
| 5 | `oring_upper`, `oring_lower` | 2 | Upper PTFE / FKM (VITON); lower metallic C-seal / FFKM (CAD body material: EPDM elastomer) | Compressed static face-seal bodies in the upper and lower glands |

The fluid domains are helper bodies, not manufactured parts:

| Variant | Body | Description |
|---|---|---|
| Baffled baseline | `fluid_domain` | Baseline 14 mm plate, baffled flow path, 12 windows, ledge cut, 49 orifices |
| Unbaffled baseline | `fluid_domain` | Baseline 14 mm plate, baffle obstruction suppressed |
| Baffled thick plate | `fluid_domain` | Thick 18 mm plate, baffled flow path |
| Unbaffled thick plate | `fluid_domain` | Thick 18 mm plate, baffle obstruction suppressed |

## Verified Body Masses and Volumes

Material densities used in the verified CAD records: 316L stainless steel 8.0 g/cm3, EPDM 1.25 g/cm3 for the retained CAD `oring_upper`/`oring_lower` bodies, fluid domain 1.141 g/cm3. Masses are computed directly from the CAD bodies.

### Baseline (plate thickness 14 mm, orifice diameter 2.8 mm)

| Body | Volume (mm3) | Mass (g) | Bounding box (mm) |
|---|---:|---:|---|
| `injector_faceplate` | 353987.653 | 2831.901 | [-93,-93,0] to [93,93,14] |
| `baffle_plate` | 44484.952 | 355.880 | [-60,-60,30] to [60,60,35] |
| `chamber_adapter_ring` | 183487.900 | 1467.903 | [-93,-93,-12] to [93,93,1.5] |
| `injector_dome` | 398311.483 | 3186.492 | [-93,-93,12.5] to [93,93,102] |
| `oring_upper` | 2464.361 | 3.080 | [-67.6,-67.6,11.95] to [67.6,67.6,13.85] |
| `oring_lower` | 2464.361 | 3.080 | [-67.6,-67.6,0.15] to [67.6,67.6,2.05] |
| **Total solids** | **985200.710** | **7848.337** | |

### Thick Plate (plate thickness 18 mm, orifice diameter 3.2 mm)

| Body | Volume (mm3) | Mass (g) | Bounding box (mm) |
|---|---:|---:|---|
| `injector_faceplate` | 456751.159 | 3654.009 | [-93,-93,0] to [93,93,18] |
| `baffle_plate` | 44484.952 | 355.880 | [-60,-60,34] to [60,60,39] |
| `chamber_adapter_ring` | 183487.900 | 1467.903 | [-93,-93,-12] to [93,93,1.5] |
| `injector_dome` | 398311.483 | 3186.492 | [-93,-93,16.5] to [93,93,106] |
| `oring_upper` | 2464.361 | 3.080 | [-67.6,-67.6,15.95] to [67.6,67.6,17.85] |
| `oring_lower` | 2464.361 | 3.080 | [-67.6,-67.6,0.15] to [67.6,67.6,2.05] |
| **Total solids** | **1087964.216** | **8670.445** | |

The thick-plate dry assembly mass, 8670.445 g, is the mass shown in the Sheet 1 title block and BOM. The BOM includes a reference fastener row for 12X SHCS + nuts/washers that is not included in the dry assembly mass.

## Orifice L/D Comparison

The injector uses 49 through orifices: 1 center, 8 on ring 1 at r = 20.0 mm (Ø40.0 BCD), 16 on ring 2 at r = 36.0 mm (Ø72.0 BCD), and 24 on ring 3 at r = 50.0 mm (Ø100.0 BCD).

| Variant | Plate thickness L (mm) | Orifice diameter D (mm) | L/D | Orifice count |
|---|---:|---:|---:|---:|
| `baseline` | 14.0 | 2.8 | 5.000 | 49 |
| `thick_plate` | 18.0 | 3.2 | 5.625 | 49 |

The thick-plate configuration increases L/D by 12.5% relative to baseline while keeping the same orifice pattern and 12-bolt flange.

## Fluid Domain Results

All four fluid domains are single closed, connected shells. Their maximum radial extent is 60.0 mm, which is inside the O-ring groove inner radius of 64.25 mm, so both upper and lower grooves are strictly excluded from `fluid_domain`.

| CFD variant | Volume (mm3) | Max radius (mm) | Closed | Single shell |
|---|---:|---:|---|---|
| Baffled baseline | 694779.747 | 60.0 | Yes | Yes |
| Unbaffled baseline | 739264.699 | 60.0 | Yes | Yes |
| Baffled thick plate | 697649.152 | 60.0 | Yes | Yes |
| Unbaffled thick plate | 742134.104 | 60.0 | Yes | Yes |

## Named Parameters

All 22 original parameters are preserved. The table shows the Rev B values and the 11 new DFM parameters.

| # | Parameter | Baseline | Thick plate | Description |
|---|---|---:|---:|---|
| 1 | `chamber_id` | 120.0 mm | 120.0 mm | Combustion chamber and cavity inner diameter |
| 2 | `flange_od` | 186.0 mm | 186.0 mm | Flange outer diameter (expanded from 180.0 in Rev B) |
| 3 | `bolt_circle_d` | 162.0 mm | 162.0 mm | Bolt circle diameter / bolt BCD (expanded from 156.0 in Rev B) |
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

## Geometry and Design Details

### Injector Dome

- Outer flange OD 186.0 mm, thickness 14.0 mm, top at Z = 32.0 mm in the thick-plate model.
- Dome wall OD 136.0 mm, elliptical outer cap to Z = 71.0 mm, inlet neck OD 48.0 / ID 32.0 to Z = 106.0 mm.
- Internal cavity Ø120.0 mm, elliptical inner cap with radial semi-axis 60.0 mm and crown 24.0 mm, apex at 45.0 mm above the flange face.
- Internal baffle seat shoulder: Ø116.0 mm inner diameter, 2.0 mm radial width, 2.0 mm axial thickness, bottom face at Z = 39.0 mm.
- Coaxial pilot lip: outer Ø186.0 mm flush with flange OD, pilot diameter Ø180.0 mm, 1.5 mm high below the flange mating face.
- 12 bolt holes Ø9.0 mm on Ø162.0 BCD; radial clearance from bolt centers r = 81.0 mm to the R4.0 root fillet tangency at r = 72.0 mm is 9.0 mm.

### Injector Faceplate

- Main thickness 14.0 mm baseline or 18.0 mm thick plate.
- 49 through orifices Ø2.8 mm baseline or Ø3.2 mm thick plate.
- Upper and lower O-ring grooves: centerline radius 66.0 mm, width 3.5 mm, depth 2.2 mm, R0.4 bottom root fillets.
- Upper and lower outer pilot recesses: 1.5 mm deep, radial 3.0 mm, pilot diameter Ø180.0 mm.
- Lower O-ring groove opens on the bottom face Z = 0; upper groove opens on the top face Z = plate thickness.

### Baffle Plate

- Ø120.0 mm disc, 5.0 mm thick, located at Z = 34.0 to 39.0 mm in the thick-plate model.
- 12 circular flow windows Ø16.0 mm at r = 38.0 mm, staggered 15 degrees from the bolt pattern.
- Seated against the dome shoulder with a line-to-line bore fit and zero overlap.

### Chamber Adapter Ring

- OD 186.0 mm, ID 120.0 mm, main thickness 12.0 mm from Z = -12.0 to 0.
- Coaxial pilot lip 1.5 mm high above Z = 0 with pilot diameter Ø180.0 mm.
- 12 bolt holes Ø9.0 mm on Ø162.0 BCD; R1.5 bottom outer fillet.

### Static Face Seals

- Compressed ring bodies with rounded rectangular cross-section 3.2 mm radial by 1.9 mm axial, R0.4 corner rounds. The CAD bodies retain the Rev B EPDM material assignment for verified mass; Rev B2 specifies the upper manifold seal as PTFE / FKM (VITON) and the chamber-side lower seal as METALLIC C-SEAL / FFKM.
- Upper seal spans Z = T - 2.05 to T - 0.15 mm; lower seal spans Z = 0.15 to 2.05 mm.
- Radial clearance to gland walls 0.15 mm; axial clearance to floor and face 0.15 mm.

## Verification

| Check | Baseline | Thick plate |
|---|---|---|
| Body count | 6 | 6 |
| All bodies closed | Yes | Yes |
| Single shell per body | Yes | Yes |
| Pairwise solid interference | 0 | 0 |
| Timeline errors or warnings | 0 | 0 |
| Total solid volume (mm3) | 985200.710 | 1087964.216 |
| Dry assembly mass (g) | 7848.337 | 8670.445 |

- STEP read-back volumes match the native models for both solid assemblies and the representative fluid export set.
- All four fluid domains are single connected closed shells with volume and bbox recorded in `audit/verification.json`.
- Both O-ring grooves are strictly excluded from all fluid domains: fluid max radius is 60.0 mm versus groove inner radius 64.25 mm.
- Baffle seat shoulder and pilot spigots are parameter-driven and were verified by interference checking (0 overlaps).
- `audit/verification.json` contains the full machine-readable audit, including masses, volumes, bounding boxes, interference counts, fluid variants, STEP read-back results, and drawing release metadata.

## STEP and STL Exports

```
exports/rocket_injector_baseline_solids.step
exports/rocket_injector_baseline_fluid.step
exports/rocket_injector_thick_plate_solids.step
exports/rocket_injector_thick_plate_fluid.step
exports/injector_baffled_baseline_solids.step
exports/injector_baffled_baseline_fluid.step
exports/injector_baffled_baseline_fluid.stl
exports/injector_unbaffled_solids.step
exports/injector_unbaffled_fluid.step
exports/injector_unbaffled_fluid.stl
exports/injector_baffled_thick_plate_solids.step
exports/injector_baffled_thick_plate_fluid.step
exports/injector_baffled_thick_plate_fluid.stl
exports/injector_unbaffled_thick_plate_solids.step
exports/injector_unbaffled_thick_plate_fluid.step
exports/injector_unbaffled_thick_plate_fluid.stl
```

`exports/fsi_surface_loads_baffled.json` is retained legacy solver sample data from the earlier baseline configuration; it is not CAD geometry and was not regenerated.

## Drawing Package

- `drawings/INJ-101-ASSY_revB3.pdf` and `.png`: Sheet 1 of 3, assembly, top view, Section A-A, bottom showerhead view, isometric reference, split seal BOM Items 5 and 6, general assembly notes.
- `drawings/INJ-101-001_revB3.pdf` and `.png`: Sheet 2 of 3, `injector_dome`, top view, Section B-B at 1:1, Detail D at 2.5:1, isometric reference, GD&T.
- `drawings/INJ-101-002_revB3.pdf` and `.png`: Sheet 3 of 3, `injector_faceplate`, bottom showerhead view at 0.70:1, Section C-C at 1:1, Detail E at 3:1, isometric reference, GD&T, title-block scale `AS NOTED`.
- `drawings/rocket_injector_drawing_package_revB3.pdf`: combined three-sheet Rev B3 vector PDF.
- `drawings/*.scdwg`: native SolidCraft drawing files updated to Rev B3, referencing `../rocket_injector_thick_plate.sc`.
- `drawings/INJ-101-*_revB2.*`, `drawings/INJ-101-*.pdf`, `drawings/INJ-101-*.png`, and `drawings/rocket_injector_drawing_package_revB.pdf`: previous Rev B2 and Rev B exports retained alongside the Rev B3 files.
- Drawings were generated by `scripts/drawings/build_drawings.py` and checked with SolidCraft `drawing.check` (no findings beyond expected title-block and text overrides).

## Screenshots

Matched 1600 x 1200 PNG files in `screenshots/`:

- `rocket_injector_baseline_iso.png`, `_bottom.png`, `_section_xz.png`, `_section_xz_iso.png`
- `rocket_injector_thick_plate_iso.png`, `_bottom.png`, `_section_xz.png`, `_section_xz_iso.png`
- `injector_baffled_baseline_fluid.png`
- `injector_unbaffled_fluid.png`
- `injector_baffled_thick_plate_fluid.png`
- `injector_unbaffled_thick_plate_fluid.png`

Regenerate them with `scripts/screenshots/render_all.sh`.

## Project Structure

```
liquid-rocket-injector-plate/
├── README.md
├── .gitignore
├── rocket_injector_baseline.sc          # Rev B baseline 14 mm solid assembly (6 bodies)
├── rocket_injector_thick_plate.sc       # Rev B thick-plate 18 mm solid assembly (6 bodies), Rev B2/Rev B3 drawing source
├── fluid_domain_variants.sc             # Rev B baffled baseline fluid-domain master
├── variants/
│   ├── fluid_baffled_baseline.sc
│   ├── fluid_unbaffled_baseline.sc
│   ├── fluid_baffled_thick_plate.sc
│   └── fluid_unbaffled_thick_plate.sc
├── audit/
│   └── verification.json
├── scripts/
│   ├── drawings/build_drawings.py
│   └── screenshots/
│       ├── render_all.sh
│       ├── show_assembled.json
│       ├── show_faceplate_only.json
│       └── show_fluid_only.json
├── analysis/                            # CFD/FEA cases, scripts, meshes, figures, REPORT.md
├── exports/
├── drawings/
└── screenshots/
```

## Tech Stack

| Tool | Purpose |
|---|---|
| SolidCraft | Parametric multi-body CAD modeling, interference checks, drawing generation |
| SolidCraft CLI headless mode | Scripted rebuilds, evaluations, detail crops, STEP/STL exports, snapshots |
| SolidCraft drawing engine | ASME Y14.5-2018 A3 sheets, GD&T, dimensions, PDF/PNG export |
| Python and Pillow | Drawing automation, detail-view raster crops, audit generation |
| STEP / STL | CFD and FEA geometry handoff |

## Notes

- Units are millimeters throughout. Z is the central axis of revolution.
- Z = 0 is the combustion-chamber-side face of the injector faceplate; +Z points upstream toward the propellant inlet.
- `bolt_circle_d` is the Rev B parameter name for the bolt BCD (162.0 mm).
- Rev B2 drawing and BOM seal callouts: upper PTFE / FKM (VITON), lower METALLIC C-SEAL / FFKM. CAD `oring_upper`/`oring_lower` bodies remain EPDM for verified mass/volume records.
- Rev B2 baffle retention: braze or tack-weld the baffle plate to the Ø116.0 shoulder after CNC machining to react forward propellant delta-P (do not rely on slip fit alone).
- The faceplate has a flat bottom face with a lower O-ring gland; the chamber bore interface reference circle Ø120.0 is shown on the Sheet 3 bottom view as a reference only and does not represent a cut in the faceplate.
- `analysis/` contains the CFD/FEA cases, scripts, meshes, summaries, plots, and `REPORT.md`. Large raw snapshots and solver binary outputs are regenerable and ignored by git.
