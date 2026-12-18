# Injector CFD and FEA Analysis

This folder contains the cold-flow CFD (AK-Vortex) and static pressure-vessel FEA (CrucibleFEA) study for the Rev B3 liquid rocket injector plate and manifold.

- `REPORT.md`: full results narrative, tables, figures, sanity checks and limitations.
- `scripts/`: CFD case generation, matrix runner, CFD postprocessing, figure generation, report builder and validation.
- `cfd/cases/`: AK-Vortex case JSON files.
- `cfd/runs/`: solver outputs and JSON summaries per case.
- `fea/`: mesh builders, local/global drivers, mesh bundles, solver runs and FEA postprocessing.
- `figures/`: generated plots.
- `results/`: aggregated FEA summary, Roark cross-check and local mesh sensitivity JSON.

The large raw binary snapshots and solver field files are regenerable and are ignored by git; summaries, scripts, meshes, plots and reports are tracked.
