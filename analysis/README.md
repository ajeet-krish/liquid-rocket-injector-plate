# Injector CFD and FEA Analysis

This folder contains the cold-flow CFD (AK-Vortex) and static pressure-vessel FEA (CrucibleFEA) study for the Rev B3 liquid rocket injector plate and manifold.

- `REPORT.md`: full results narrative, tables, figures, sanity checks and limitations.
- `scripts/`: CFD case generation, matrix runner, CFD postprocessing, figure generation, report builder and validation.
- `cfd/cases/`: legacy full-domain AK-Vortex case JSON files.
- `cfd/quarter_cases/`: earlier coarse and dx = 0.33 mm quarter-sector cases.
- `cfd/quarter_cases_dx040/`: dx = 0.40 mm quarter-sector TRT production case JSON files.
- `cfd/quarter_stl/`: verified X >= 0, Y >= 0 quarter fluid STLs.
- `cfd/quarter_runs/`: quarter-sector solver outputs, including the dx = 0.40 mm production runs and the dx = 0.66 mm validation snapshot.
- `cfd/runs/`: legacy full-domain 128/192/256-grid runs retained for historical provenance only.
- `cfd/single_orifice/`: single-orifice TRT benchmark runs.
- `fea/`: mesh builders, local/global drivers, mesh bundles, solver runs and FEA postprocessing.
- `figures/`: generated plots.
- `results/`: aggregated CFD and FEA summaries, Roark cross-check, mask QA, convergence and validation evidence.

Scripts added for the dx = 0.40 mm production pass: `gen_quarter_dx040_cases.py`, `run_vortex_job.py` (inspect/validate/plan/run --approve CLI workflow), `run_dx040_suite.py`, `postprocess_quarter.py`, `aggregate_dx040.py`, `qa_quarter_mask.py`, and `refresh_operating_fea.py`.

The large raw binary snapshots and solver field files are regenerable and are ignored by git; summaries, scripts, meshes, plots and reports are tracked.
