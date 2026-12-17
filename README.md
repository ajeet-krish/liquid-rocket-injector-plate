# Liquid Rocket Injector Plate & Manifold CAD

A parametric multi-part CAD assembly of a liquid rocket injector plate and manifold, modeled in SolidCraft with MCP tools. The design produces four distinct closed solid bodies for STEP export to an internal-flow CFD study of pressure drop and orifice flow distribution, coupled to a structural FEA study of pressure-loaded plate bending and bolted flange stress.

<p align="center">
  <img src="https://img.shields.io/badge/SolidCraft-parametric_CAD-2563eb?style=flat-square" />
  <img src="https://img.shields.io/badge/STEP-export_ready-16a34a?style=flat-square" />
  <img src="https://img.shields.io/badge/CFD_FEA-handoff_planned-f59e0b?style=flat-square" />
</p>

**Status:** CAD complete for baseline and thick-plate variants, STEP exports generated for solids and fluid domains, CFD and FEA results are planned and not yet completed.

## Demo

<table>
  <tr>
    <td colspan="2" align="center" style="border: 2px dashed #999; padding: 36px; background: #fafafa;">
      <strong>PLACEHOLDER: Hero media</strong><br/> Isometric assembly render or turntable animation<br/> <code>assets/animations/turntable.gif</code>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center" style="border: 2px dashed #999; padding: 28px; background: #fafafa;">
      <strong>PLACEHOLDER</strong><br/> Bottom view of the 49-hole injector face<br/> <code>assets/images/injector_face_bottom.png</code>
    </td>
    <td width="50%" align="center" style="border: 2px dashed #999; padding: 28px; background: #fafafa;">
      <strong>PLACEHOLDER</strong><br/> XZ cross-section of the full stack<br/> <code>assets/images/section_xz.png</code>
    </td>
  </tr>
</table>

## Project Summary

This project models a liquid rocket injector plate and propellant manifold as a fully parametric multi-part assembly. The injector faceplate meters propellant through 49 precision orifices arranged in three concentric rings plus a central hole, the standard pattern family used to distribute flow evenly into a combustion chamber. Behind the faceplate sits a domed plenum manifold with a single inlet neck, and inside the plenum a perforated flow baffle conditions the propellant before it reaches the orifices. A retaining ring clamps the stack from the combustion side.

The assembly consists of four distinct closed solid bodies: `injector_plate`, `manifold_dome`, `flow_baffle`, and `retaining_ring`. A separate closed `fluid_domain` body is generated in a companion design by boolean extraction, giving CFD work a clean, watertight volume without exporting structural solids.

All geometry is driven by 22 named parameters in millimeters, with Z as the central axis of revolution. Z = 0 is the combustion-chamber-facing exit surface of the faceplate, and +Z points upstream toward the propellant feed inlet. Because every feature is parameter driven, the design rebuilds cleanly when plate thickness or orifice diameter changes, which is exactly what the planned studies require: sweep the geometry, re-export STEP, and hand the same part family to both CFD and FEA. Both studies are planned, so no results, material assignments, or manufacturing decisions are claimed in this repository.

## CAD Build Breakdown

The model was built in three scripted batches followed by a parametric rebuild and verification cycle.

### Batch 1: Design Setup and Base Solids

- Created a new SolidCraft design with the Z axis as the central axis of revolution.
- Defined all 22 named parameters at their baseline values (table below).
- Built the four base solids as closed bodies: `injector_plate`, `manifold_dome`, `flow_baffle`, and `retaining_ring`.

### Batch 2: Orifices, Groove, Bolt Holes, and Windows

- Cut 49 injector orifices of diameter `orifice_d`: 1 central, 8 at radius 20 mm, 16 at radius 36 mm, and 24 at radius 50 mm.
- Cut the O-ring groove into the plate upstream face only: centered radius 66 mm, width 3.5 mm, depth 2.2 mm, sharp corners.
- Drilled 12 coaxial bolt holes of diameter `bolt_hole_d` on the bolt circle, passing through the injector plate, the manifold dome flange, and the retaining ring so all three align.
- Cut 12 circular flow windows of diameter 16 mm into the flow baffle at radius 38 mm, staggered 15 degrees from the bolt pattern.

### Batch 3: Fillets

- R4 at the concave manifold flange to outer dome step at Z = 28 baseline.
- R4 at the concave outer inlet neck to dome junction.
- R4.5 at the internal inlet bore to dome ceiling edge.
- R1.5 on the manifold flange top outer edge.
- R1.5 on the retaining ring bottom outer edge.
- Deliberately no fillets on the 49 orifice exits, bolt holes, O-ring groove, or mating-face perimeter edges.

### Parametric Rebuild

- Changed `plate_thickness` from 14 mm to 18 mm and `orifice_d` from 2.8 mm to 3.2 mm, then rebuilt the design.
- The dome and baffle shift upward by 4 mm with the thicker plate; the retaining ring stays at Z = -12 to 0.
- Re-measured volumes and bounding boxes for every body to confirm the rebuild (tables below).

### Verification and Export

- Confirmed every body is closed and watertight, then counted features (49 orifices, 12 bolt holes, 12 baffle windows).
- Recorded per-body volumes and bounding boxes for both variants.
- Exported STEP files for solids and for the extracted fluid domains, then read the STEP files back and confirmed volumes matched the native models.

## Key Capabilities

| Category | Description |
|----------|-------------|
| **Parametric CAD** | 22 named parameters drive a 4-body assembly in SolidCraft |
| **Multi-body Modeling** | 4 distinct closed solids plus a separate closed fluid domain body |
| **Orifice Pattern** | 49 orifices in 3 concentric rings plus a central hole, radius and count driven by parameters |
| **Bolted Stack** | 12 coaxial bolt holes aligned across plate, dome flange, and retaining ring |
| **Flow Conditioning** | Perforated internal baffle with 12 staggered flow windows and a flush central hub |
| **CFD Handoff** | STEP export of solids and boolean-extracted fluid volumes for pressure drop studies (study planned) |
| **FEA Handoff** | Pressure-loaded plate bending and bolted flange stress geometry (study planned) |
| **Parametric Rebuild** | Verified rebuild across plate thickness 14 to 18 mm and orifice diameter 2.8 to 3.2 mm |

## Product Breakdown and BOM

| # | Body | Qty | Role |
|---|------|-----|------|
| 1 | `injector_plate` | 1 | Faceplate with 49 metering orifices, O-ring groove, and bolt holes; spans Z = 0 to plate thickness, Z = 0 is the combustion-side exit surface |
| 2 | `manifold_dome` | 1 | Propellant plenum dome with inlet neck, dome flange, and coaxial bolt holes |
| 3 | `flow_baffle` | 1 | Perforated baffle seated inside the plenum, 12 flow windows plus a flush central solid hub |
| 4 | `retaining_ring` | 1 | Clamp ring spanning Z = -12 to 0 that secures the stack without obstructing the orifices |
| 5 | `fluid_domain` | 1 | Helper body from the companion design, closed volume for CFD meshing, not a manufactured part |

No materials or manufacturing processes are assigned. Those decisions are deferred until the CFD and FEA studies inform them.

## Named Parameters

| # | Parameter | Baseline Value | Description |
|---|-----------|----------------|-------------|
| 1 | `chamber_id` | 120.0 mm | Combustion chamber inner diameter at the injector face |
| 2 | `flange_od` | 180.0 mm | Flange outer diameter shared by plate, dome, and retaining ring |
| 3 | `bolt_circle_d` | 156.0 mm | Bolt circle diameter, radius 78 mm |
| 4 | `bolt_count` | 12 | Number of coaxial bolt holes |
| 5 | `bolt_hole_d` | 9.0 mm | Bolt hole diameter |
| 6 | `plate_thickness` | 14.0 mm | Injector plate thickness from Z = 0 to Z = 14 baseline |
| 7 | `manifold_height` | 45.0 mm | Dome cavity height above the plate upstream face, plate thickness plus this value gives the inner apex at Z = 59 baseline |
| 8 | `dome_wall` | 8.0 mm | Uniform dome wall thickness, outer wall offset |
| 9 | `dome_flange_t` | 14.0 mm | Dome flange thickness, flange spans Z = 14 to Z = 28 baseline |
| 10 | `inlet_id` | 32.0 mm | Inlet neck bore diameter |
| 11 | `inlet_od` | 48.0 mm | Inlet neck outer diameter |
| 12 | `inlet_height` | 35.0 mm | Inlet neck top face height above the outer dome apex, top face at Z = 102 baseline |
| 13 | `orifice_d` | 2.8 mm | Injector orifice diameter |
| 14 | `ring1_r` | 20.0 mm | Radius of the inner orifice ring |
| 15 | `ring1_n` | 8 | Orifice count on the inner ring |
| 16 | `ring2_r` | 36.0 mm | Radius of the middle orifice ring |
| 17 | `ring2_n` | 16 | Orifice count on the middle ring |
| 18 | `ring3_r` | 50.0 mm | Radius of the outer orifice ring |
| 19 | `ring3_n` | 24 | Orifice count on the outer ring |
| 20 | `baffle_t` | 5.0 mm | Flow baffle thickness |
| 21 | `baffle_z_offset` | 16.0 mm | Baffle seating offset above the plate upstream face |
| 22 | `retaining_ring_t` | 12.0 mm | Retaining ring thickness |

## Geometry and Design Details

### Dome

- Inner cylindrical wall diameter 120 from Z = `plate_thickness` to Z = 35 baseline, then an elliptical inner cap with radial semi-axis 60 and crown 24 mm to the inner apex at Z = 59 baseline.
- Outer wall diameter 136 up to Z = 35, then an outer elliptical cap with radial semi-axis 68 and crown 32 mm to the outer apex at Z = 67 baseline.
- The outer wall is a uniform 8 mm offset from the inner wall, matching `dome_wall`.

### Inlet Neck

- Outer diameter 48 with a diameter 32 bore.
- Top face sits 35 mm above the outer dome apex, flat face normal to Z, so the top face lands at Z = 102 baseline.
- The bore opens into the plenum through the dome wall.

### Flow Baffle

- Diameter 120, thickness 5, seated at Z = `plate_thickness` + 16, which is Z = 30 to 35 baseline.
- 12 circular windows of diameter 16 on radius 38, staggered 15 degrees from the bolt pattern.
- A central diameter 24 solid center remains flush with the baffle face, no raised boss.

### Retaining Ring

- ID 120, OD 180, thickness 12, spanning Z = -12 to 0.
- The 49 orifices in the plate remain unobstructed through the ring bore.

### O-Ring Groove

- Present only in the injector plate upstream face at Z = `plate_thickness`.
- Centered radius 66, width 3.5, depth 2.2, sharp corners.
- No matching groove in the dome and no O-ring solid body is modeled.

### Fillets

- R4 at the concave manifold flange to outer dome step at Z = 28 baseline.
- R4 at the concave outer inlet neck to dome junction.
- R4.5 at the internal inlet bore to dome ceiling edge.
- R1.5 on the manifold flange top outer edge.
- R1.5 on the retaining ring bottom outer edge.
- No fillets on the 49 orifice exits, bolt holes, O-ring groove, or mating-face perimeter edges.

## Verification and Parametric Rebuild

### Baseline Variant (plate_thickness 14 mm, orifice_d 2.8 mm)

| Body | Volume (mm3) | Bounding box (mm) |
|------|--------------|-------------------|
| `injector_plate` | 338151.73 | [-90,-90,0] to [90,90,14] |
| `manifold_dome` | 370156.73 | [-90,-90,14] to [90,90,102] |
| `flow_baffle` | 44484.95 | [-60,-60,30] to [60,60,35] |
| `retaining_ring` | 160213.09 | [-90,-90,-12] to [90,90,0] |
| **Total solids** | **913006.50** | |
| `fluid_domain` (helper) | 413466.88 | [-60,-60,0] to [60,60,102] |

### Thick-Plate Variant (plate_thickness 18 mm, orifice_d 3.2 mm)

| Body | Volume (mm3) | Bounding box (mm) |
|------|--------------|-------------------|
| `injector_plate` | 434016.30 | [-90,-90,0] to [90,90,18] |
| `manifold_dome` | 370156.73 | [-90,-90,18] to [90,90,106] |
| `flow_baffle` | 44484.95 | [-60,-60,34] to [60,60,39] |
| `retaining_ring` | 160213.09 | [-90,-90,-12] to [90,90,0] |
| **Total solids** | **1008871.07** | |
| `fluid_domain` (helper) | 416336.29 | [-60,-60,0] to [60,60,106] |

### Verification Facts

- All bodies are closed and watertight in both variants.
- 49 orifices present in both variants: 1 central, 8 at r = 20, 16 at r = 36, 24 at r = 50.
- 12 bolt holes at r = 78, angles 0 to 330 degrees, coaxial across `injector_plate`, `manifold_dome`, and `retaining_ring`.
- 12 baffle windows at r = 38, angles 15 to 345 degrees.
- In the thick variant the dome shifts upward 4 mm, the baffle shifts from Z 30 to 35 to Z 34 to 39, and the retaining ring is unchanged.
- STEP read-back volumes matched the native models.
- The thick-plate rebuild emits two non-fatal geometry-pick warnings on the dome fillet features. Closedness, face count, and volume confirm the fillets remain in place.

## CFD and FEA Handoff

Exported files for the two planned studies:

```
exports/rocket_injector_baseline_solids.step
exports/rocket_injector_baseline_fluid.step
exports/rocket_injector_thick_plate_solids.step
exports/rocket_injector_thick_plate_fluid.step
```

The `exports/` directory also contains existing baffled and unbaffled variant exports (`injector_baffled_baseline_*` and `injector_unbaffled_*` in STEP and STL, plus `fsi_surface_loads_baffled.json`) kept for downstream study variants. These files are geometry only; no CFD or FEA results are claimed for them here.

## Media Assets

All entries below are placeholders. Current working screenshots live in `screenshots/` and can replace these placeholders later.

| Category | Planned Asset | Planned Path | Status |
|----------|---------------|--------------|--------|
| Screenshot | Isometric assembly | `assets/images/assembly_iso.png` | PLACEHOLDER |
| Screenshot | Bottom view of 49-hole injector face | `assets/images/injector_face_bottom.png` | PLACEHOLDER |
| Screenshot | XZ cross-section | `assets/images/section_xz.png` | PLACEHOLDER |
| Screenshot | Cutaway isometric | `assets/images/cutaway_iso.png` | PLACEHOLDER |
| Screenshot | Thick-plate comparison | `assets/images/thick_plate_comparison.png` | PLACEHOLDER |
| Build video | Build process video or GIF | `assets/animations/build_process.gif` | PLACEHOLDER |
| Build video | Turntable video | `assets/animations/turntable.gif` | PLACEHOLDER |
| Drawing | Assembly drawing PDF | `drawings/assembly_drawing.pdf` | PLACEHOLDER |
| Drawing | Cross-section drawing PDF | `drawings/section_drawing.pdf` | PLACEHOLDER |
| Drawing | Bill of materials or parameter sheet PDF | `drawings/bom_parameters.pdf` | PLACEHOLDER |

## Tech Stack

| Tool | Purpose |
|------|---------|
| SolidCraft | Parametric multi-body CAD modeling of the 4-solid assembly |
| SolidCraft MCP tools | Scripted batched feature creation, measurement, and rebuild verification |
| STEP export | Cross-platform solids and fluid domain handoff files |
| Fluid domain boolean extraction | Companion design generating the closed `fluid_domain` body |
| CFD (planned) | Internal-flow pressure drop and orifice flow distribution study |
| FEA (planned) | Pressure-loaded plate bending and bolted flange stress study |

## Project Structure

```
liquid-rocket-injector-plate/
├── README.md                            # This file
├── .gitignore                           # Ignores .DS_Store
├── rocket_injector_baseline.sc          # SolidCraft design: baseline 14 mm plate
├── rocket_injector_thick_plate.sc       # SolidCraft design: 18 mm thick-plate variant
├── fluid_domain_variants.sc             # Companion design: fluid_domain extraction
├── exports/
│   ├── rocket_injector_baseline_solids.step
│   ├── rocket_injector_baseline_fluid.step
│   ├── rocket_injector_thick_plate_solids.step
│   ├── rocket_injector_thick_plate_fluid.step
│   ├── injector_baffled_baseline_solids.step   # Downstream variant exports
│   ├── injector_baffled_baseline_fluid.step
│   ├── injector_baffled_baseline_fluid.stl
│   ├── injector_unbaffled_solids.step
│   ├── injector_unbaffled_fluid.step
│   ├── injector_unbaffled_fluid.stl
│   └── fsi_surface_loads_baffled.json
└── screenshots/                         # 10 working PNGs: baseline and thick iso, bottom, XZ section, fluid domains
```

## Notes

- Units are millimeters throughout. Z is the central axis of revolution.
- Z = 0 is the combustion-chamber-facing exit surface of the faceplate. +Z points upstream toward the propellant feed inlet.
- No materials are assigned and no manufacturing processes are specified. That analysis happens after the studies report back.
- CFD and FEA results are planned, not completed. Nothing in this repository should be read as validated performance data.
