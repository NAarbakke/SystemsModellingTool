# Generic RocketCEA: one solver for solid and liquid propellants

User (2026-12-27): make `rocket_cea.py` generic so it serves solid and liquid rockets. `RocketCEA` takes a
PropellantParameters object (one class for solids, one for liquids); separate methods for chamber and nozzle.

## Plan
- [x] 1. `properties/propellants/`: `PropellantReactant` base (optional formula, M_w, h_f for species missing from the
      CEA database); `LiquidPropellant` inherits from it; add `AP`, `AL`, `HTPB`
- [x] 2. `PropellantParameters` base (`reactants`, `mass_fractions`); `SolidPropellantParameters` (the existing class,
      with one `composition`); `LiquidPropellantParameters(fuel, oxidiser, OF)`
- [x] 3. `rocket_cea.py`: `RocketCEA(propellant)` with `solve_chamber(P_c)` and `solve_nozzle(P_c, eps, P_amb, chemistry)`
- [x] 4. Liquid callers: `find_optimal_OF.py`, `studies/liquid_propellant/`, `LiquidRocketEngineSpecs.propellant`
- [x] 5. `zero_dimensional_model.py` uses `RocketCEA.solve_chamber`; class name in `solid_rocket_2.py`
- [x] 6. Verify: liquid study output unchanged, solid chamber point, frozen/aluminium error, chamber pressure iteration

## Review
- Done 2026-12-27. Chamber conditions do not depend on eps or P_amb, so `solve_chamber` takes neither; CEA never uses P_amb.
- Verified: old and new solver agree to 4e-8 on 4 liquid pairs x 3 chemistries; the liquid study prints identical output
  and builds its PDF; 70/15/15 AP/Al/HTPB at 7 MPa gives T_c 3293 K, gamma 1.146, c* 1586 m/s.
- `ZeroDimensionalModel` ran 20 steps with a stand-in grain and nozzle (P_c within 0.05 % of the closed-form steady
  state). Not run with the real ones: `grain_geometry.py`, `BATES.py` and `solid_rocket_2.py` do not parse yet.
- Limits: frozen chemistry fails for aluminised grains (clear error); two-phase flow losses are not included.
- Aluminium density: `rho_Al = 2700` (solid metal) replaces the loose-powder value; compound `AL` renamed `Al`.

## Still open
- Tsirkon `propellant_parameters.py` passes `H2(L)`/`O2(L)`, MR = 5 to CEA (placeholder) for an AP/Al/HTPB grain.
- About 20 ms per chamber solve and 4 solves per time step: tabulate against P_c if burn simulations get slow.

---

# Real air properties from CoolProp (GasModel and air_properties)

User (2026-12-08): install CoolProp, use it where it helps; plan then implement items 1 and 2:
`air_properties` cp polynomial is 15 % high at 1200 K (1345 vs 1174 J/kg/K), and `GasModel` holds cp fixed at
1004.5 (gamma 1.40 everywhere; real air at 1200 K is 1.32).

Scope: air only. Combustion products stay modelled as air (as today); CEA is the tool for those later.
Coolants (sodium, NaK, helium via CoolProp) are a later step.

## Plan
- [x] 1. `properties/fluids/fluid.py`: `Fluid` class, a thin CoolProp wrapper for one fluid. Ideal-gas `cp0(T)`, `R`,
      and at (T, P): `rho`, `cp`, `mu`, `k`, `Pr`. Shared, generic, owned by `properties/` like the other fluid data.
- [x] 2. `GasModel` (`subsystems/propulsion/helpers/gas_model.py`): same interface (`cp(T)`, `gamma(T)`, `R`, `a()`),
      backed by `Fluid("Air")`: `cp(T)` = ideal-gas cp of air, `R` from CoolProp (287.05), `gamma = cp/(cp - R)`.
      Ideal-gas cp because every engine relation in the code is ideal-gas (constant R); pressure effect on cp is <0.1 % here.
      Constructor stays `GasModel()` so no caller changes. Drop the commented-out dead code.
- [x] 3. `air_properties(T, P)` (moved to `properties/fluids/air_properties.py` on request): same signature and returned dict, values from `Fluid("Air")`. Default `P` fixed to
      101325 Pa (was 1013250 = 10 bar).
- [x] 4. `CoolProp==8.1.0` in `documentation/requirements.txt` (done at install)
- [x] 5. Verify:
      - cp, gamma, mu, k of air at 300 / 700 / 1200 / 1800 K against reference values
      - All 5 engines: before/after net thrust, TSFC, station temperatures (baseline saved before the change); explain the shifts
      - Evaluate time per engine stays interactive (baseline 0.4-2 ms)
      - CLI, API evaluate/report, engine PDF, coolant study and liquid propellant study all run

- [x] 6. (Added after re-plan) Combustor, convergent nozzle and centrifugal compressor computed delta h as
      `cp(T2)*T2 - cp(T1)*T1`: exact for constant cp, 15 % (fuel) / 9 % (jet velocity) too high with real cp. Switched to
      `cp(T_mean) * (T2 - T1)`, the form the axial compressor, fan and reactor already use (user's choice).

## Review
- Done 2026-12-08. New `properties/fluids/fluid.py` (`Fluid`, CoolProp, one state per thread); `GasModel` and
  `air_properties` use it; `air_properties` moved to `properties/fluids/`.
- Air vs reference tables (cp 1005/1075/1174/1237 J/kg/K at 300/700/1200/1800 K, gamma 1.324 at 1200 K): match.
- Control: with cp forced back to 1004.5 / R 287.0 and the old air polynomial, all 5 engines reproduce the baseline
  CLI output exactly, so the component edits change nothing at constant cp.
- Result shifts (default SKYF point): fuel flow / reactor power +9-10 % (real delta h 400->1200 K is 877 vs 804 kJ/kg),
  net thrust +2-3 %, closed-cycle reactor power -4.7 % (old polynomial cp ~5 % high). Coolant ranking unchanged.
- Evaluate 1-4 ms per engine (was 0.4-2 ms). CLI, API evaluate/report, engine PDF, TUI import, coolant and
  liquid propellant studies all run.
- Not changed: the axial turbine still uses cp at its inlet temperature for the temperature drop (~0.6 % vs mean cp).

---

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

# Fix broken imports after the restructuring

User (2026-12-07): fix broken imports. `subsystems/propulsion/motors/` and `specifications/` no longer exist; ~47 files
still import from them (e.g. `graphics/core_layout.py`, `interface/gui/*_view.py`). Blocks the engine views, API,
CLI and engine reports.

## Plan
- [x] List every import whose target module no longer exists (`subsystems.propulsion.motors.*`, `specifications.*`, others)
- [x] Map each to its current file, confirming the imported names are defined there; flag paths with no clear home
- [x] Rewrite import lines only (no logic changes)
- [x] Verify: every touched module imports; `interface.cli.run`, `interface.reports.build` and `studies.liquid_propellant.study` run

## Review
- Done 2026-12-08. 51 files, 246 import lines rewritten; the diff touches import lines only.
- Mapping: `motors.components.*` -> `shared_components.*` (fan, duct, splitter -> `turbofans/components/`; convergent
  nozzle -> `nozzles/convergent_nozzle/`), `motors.helpers|turbofans|turbojets|solid_rockets` -> same name one level up,
  `specifications.SKYF.*` -> `systems.missiles.SSC_X_9_SKYFALL.specifications.*`, `coolants.possible_coolants` ->
  `properties.fluids`, `integrators.*` -> `tools.integrators.*`, U_ `shared.flow_state` -> `helpers.flow_state`
  (type hint only, no old definition to compare against).
- Verified: CLI runs all 5 engines; API `/api/engines`, `evaluate` (all 5) and `report` return 200 (PDF);
  `python -m interface.reports.build` writes the engine PDF; the TUI imports; the liquid propellant study still builds.

## Still open (not import paths, need a decision)
- `systems/missiles/SS_N_33_Tsirkon/specifications/motor_burn_profile.py` calls `compute_motor_characteristics()`
  without `propellant_parameters` and `n_prop` (signature mismatch, runtime error).
- 17 files have syntax errors (unfinished bodies / placeholders), e.g. `subsystems/gnc/control/control.py`,
  `subsystems/gnc/navigation/navigation.py`, `subsystems/body/types/airframe.py`, `analysis/static_fire/static_fire.py`,
  `systems/missiles/*/architecture/*.py`, solid-rocket chamber/grain files, CD nozzle files.
- CoolProp is not installed or listed in `documentation/requirements.txt` (scipy is installed).
