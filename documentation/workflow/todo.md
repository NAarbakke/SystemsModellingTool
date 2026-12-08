# Split `reports/` into a generic tool, the engine report and the study reports

User (2026-12-07): move the report-writing and plotting machinery to `tools/`, the engine report (dashboard / API / TUI /
CLI) to `interface/reports/`, and each study's report next to its study in `studies/`. `reports/` disappears.

Rule: `tools/reports/` imports nothing from `interface/`, `studies/`, `systems/`, `subsystems/` or `analysis/`.
File moves and import rewrites only; no logic changes.

## Target layout
```
tools/reports/                      generic: LaTeX text, elements, Report/Section, template, latexmk build
  latex.py                          <- reports/latex.py (escape, num, split_unit, coord, FIELD_SYMBOLS)
  report.py                         <- reports/report.py minus Case: Report, Section, ReportError, Jinja env
  elements/{element,table,plot}.py  <- reports/elements/
  templates/report.tex.j2           <- reports/templates/

interface/reports/                  engine report, one of the engine front ends
  case.py                           <- Case, split out of reports/report.py (EngineView + serialise.py)
  build.py                          <- reports/build.py (build_report, CLI; OUTPUT = interface/reports/output)
  sweep.py                          <- reports/sweep.py
  engine_report.py                  <- reports/engine_report.py
  sections/{design_point,station_results,compressor,off_design,engine_model,nomenclature}.py
  figures/{engine_section,station_plots,compressor_annulus,sweep_plot}.py
  output/                           gitignored

studies/liquid_propellant/          a study and its report together
  study.py                          <- studies/liquid_propellant_study.py (PDF -> studies/liquid_propellant/output/)
  report.py                         <- reports/propellant_report.py
  sections/of_study.py              <- reports/sections/of_study.py
  figures/of_curves.py              <- reports/figures/of_curves.py
  output/                           gitignored
studies/solid_propellant/study.py   <- studies/solid_propellant_study.py (empty placeholder, moved for consistency)
```

## Plan
- [x] 0. Commit the current uncommitted work first (you, or me on request) so the moves show up as clean renames
- [x] 1. Move the files: `git mv` for tracked files, `mv` for untracked ones (`of_curves.py`, `propellant_report.py`,
      `of_study.py`, `studies/`); delete `reports/output/` (generated) and the `__pycache__` folders
- [x] 2. Split `Case` out of `tools/reports/report.py` into `interface/reports/case.py`, together with its
      `TYPE_CHECKING` import of `EngineView`/`Snapshot`
- [x] 3. Rewrite imports:
      - `reports.latex|report|elements.*` -> `tools.reports.*`
      - `reports.report.Case` -> `interface.reports.case.Case`
      - `reports.build|sweep|engine_report|sections.*|figures.*` (engine) -> `interface.reports.*`
      - `reports.propellant_report|sections.of_study|figures.of_curves` -> `studies.liquid_propellant.*`
      - Callers outside `reports/`: `interface/api/app.py`, `interface/tui/reports_app.py`, the study script
- [x] 4. Update paths: `OUTPUT` in `interface/reports/build.py`, `PDF` and run line in the study docstring,
      `.gitignore` (`interface/reports/output/`, `studies/*/output/`), docstrings that say `reports/...`
- [x] 5. Docs, kept brief: `CLAUDE.md` "Reports" section and the `README.md` tree + commands
      (`python -m interface.reports.build`, `python -m studies.liquid_propellant.study`)
- [x] 6. Verify:
      - `grep -rn "from reports\.\|import reports\|reports/" --include=*.py .` finds nothing left
      - Every moved module imports (`python -c "import ..."` for each)
      - `tools/reports/` imports nothing outside `tools/` (grep)
      - `python -m studies.liquid_propellant.study` builds its PDF end to end
      - `python -m interface.reports.build` fails, if at all, only with the same broken-import errors (`motors`,
        `specifications`) as before the move. Those are the open task below, not this one.

## Review
- Done 2026-12-08. Prior work committed first (7e676b7, includes the deleted `logs/` and its `.gitignore` rules).
- All moves recorded by git as renames; `reports/` is gone. `Case` now in `interface/reports/case.py`.
- Verified: no `reports.` imports left; `tools/reports/` imports only stdlib, jinja2 and `tools.*`;
  `python -m studies.liquid_propellant.study` builds `studies/liquid_propellant/output/liquid_propellant_study.pdf` (gitignored).
- Engine-report modules that touch the engine models (`build`, `engine_report`, `sweep`, `off_design`, `nomenclature`,
  `sweep_plot`, API, TUI) fail only on `subsystems.propulsion.motors`, the same error as before the move (open task below).

---

# Fix broken imports after the restructuring (in progress)

User (2026-12-07): fix broken imports. `subsystems/propulsion/motors/` and `specifications/` no longer exist; ~47 files
still import from them (e.g. `graphics/core_layout.py`, `interface/gui/*_view.py`). Blocks the engine views, API,
CLI and engine reports.

## Plan
- [ ] List every import whose target module no longer exists (`subsystems.propulsion.motors.*`, `specifications.*`, others)
- [ ] Map each to its current file, confirming the imported names are defined there; flag paths with no clear home
- [ ] Rewrite import lines only (no logic changes)
- [ ] Verify: every touched module imports; `interface.cli.run`, `interface.reports.build` and `studies.liquid_propellant.study` run

## Known issues to recheck after the fix
- Engine specs (`specifications/SKYF/engine.py`, cruise flight state) - new location not confirmed (`systems/missiles/SSC_X_9_SKYFALL/`?)
- Turbojet model (`motors/turbojets/...`) - new location not confirmed
- `BlackBoxReactor.__init__` type-hints an undefined `BlackBoxReactorSpecs` (may be fixed by `black_box_reactor_specs.py`)
- `CentrifugalCompressor` and other components imported their specs from the SKYF engine file
- `subsystems/gnc/control/control.py`, `subsystems/gnc/navigation/navigation.py`: unfinished function bodies (syntax errors)
- Code moved from `U_SystemsModellingTool/` still uses U_-layout imports (`integrators.*`, `subsystems.propulsion.shared.*`,
  `graphics.plots.*`) and needs scipy and CoolProp, which are not in `documentation/requirements.txt`
