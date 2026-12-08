# Workflow Orchestration

## 1. Plan Node Default
- Enter plan mode for ANY non-trivial task (3+ steps or architectural decisions)
- If something goes sideways, STOP and re-plan immediately – don't keep pushing
- Use plan mode for verification steps, not just building
- Write detailed specs upfront to reduce ambiguity
- Before starting a new task, check always reference documentation in `documentation/codebase` to understand codebase architecture and conventions.

## 2. Subagent Strategy
- Use subagents liberally to keep main context window clean
- Offload research, exploration, and parallel analysis to subagents
- For complex problems, throw more compute at it via subagents
- One tack per subagent for focused execution

## 3. Self-Improvement Loop
- After ANY correction from the user: update `documentation/workflow/lessons.md` with the pattern
- Write rules for yourself that prevent the same mistake
- Ruthlessly iterate on these lessons until mistake rate drops
- Review lessons at session start for relevant project

## 4. Verification Before Done
- Never mark a task complete without proving it works
- Diff behavior between main and your changes when relevant
- Ask yourself: "Would a staff engineer approve this?"
- Run tests, check logs, demonstrate correctness

## 5. Demand Elegance (Balanced)
- For non-trivial changes: pause and ask "is there a more elegant way?"
- If a fix feels hacky: "Knowing everything I know now, implement the elegant solution"
- Skip this for simple, obvious fixes – don't over-engineer
- Challenge your own work before presenting it

## 6. Autonomous Bug Fixing
- When given a bug report: just fix it. Don't ask for hand-holding
- Point at logs, errors, failing tests – then resolve them
- Zero context switching required from the user
- Go fix failing CI tests without being told how


---

# Task Management

1. **Plan First**: Write plan to `documentation/workflow/todo.md` with checkable items.
2. **Verify Plan**: Check in before starting implementation
3. **Track Progress**: Mark items complete as you go
4. **Explain Changes**: High-level summary at each step
5. **Document Results**: Add review section to `documentation/workflow/todo.md`
6. **Capture Lessons**: Update `documentation/workflow/lessons.md` after corrections

---

# Core Principles

- **Simplicity First**: Make every change as simple as possible. Impact minimal code.
- **No Laziness**: Find root causes. No temporary fixes. Senior developer standards.
- **Minimal Impact**: Changes should only touch what's necessary. Avoid introducing bugs.



# Project Context
Architecture: @documentation/codebase/architecture.md
Conventions: @documentation/codebase/conventions.md

# Accumulated Lessons
@documentation/workflow/lessons.md

# Task Workflow
1. Write plan to `documentation/workflow/todo.md` with checkable items
2. Verify with user before implementing
3. Mark items complete as you progress
4. After any user correction, append the lesson to `documentation/workflow/lessons.md`

# Setup
- Dependencies: `documentation/requirements.txt` (the only requirements file - don't create another one)
- Environment: `.venv/` at the repo root (gitignored). Never `pip install` into the system Python.
  - Create: `python -m venv .venv`
  - Install: `.venv/Scripts/python -m pip install -r documentation/requirements.txt`
  - Run scripts from the repo root with `.venv/Scripts/python <script>.py`
- New package → install into `.venv` and add it to `documentation/requirements.txt`

# Dashboards
- Dynamic only (no static HTML). FastAPI (`interface/api/`) runs the models; the frontend `interface/gui/react/` (React + Vite + Tailwind + shadcn/ui) consumes it.
- The API sends ready-to-draw geometry (bands, upper half only) from `interface/api/serialise.py`; geometry decisions stay in Python, the frontend only paints.
- An engine joins the dashboards through `interface/gui/<engine>_view.py`: an `EngineView` (title, stations, streams, inputs, `evaluate()`), framework-neutral. Inputs per component are in `interface/gui/component_inputs.py`.
- Every front end (CLI `interface/cli/run.py`, TUI, dashboard, reports) runs engines only through `ENGINES` (`interface/gui/engines.py`) -> `view.evaluate(values)`; printed tables come from `interface/tables.py`. No per-engine entry scripts.
- Stations: SAE ARP755 numbering (0 freestream, 1 inlet lip, 2 engine face, 25 compressor face behind a fan, 3, 4, 5, 9 nozzle exit; bypass 13, 17, 19), one table in `subsystems/propulsion/motors/helpers/stations.py`. Engines, views and layouts all use it.
- Engine layout geometry (no drawing) is in `graphics/`; shared engine-view types, plot panels and tiles in `interface/gui/dashboard_view.py`. No plotting libraries: the dashboard and the PDF reports are the only places things are drawn.

# Reports
- Report machinery (generic) is in `tools/reports/`: LaTeX (xelatex via latexmk, TeX Live) + pgfplots, Jinja2 shell template, `Report`/`Section`, elements (`Table`, `Figure`/`Axis`/marks). It imports nothing outside `tools/`.
- Built like the models: `Report` (system) <- `Section`s (subsystems) <- elements. Each report's own sections/figures live with what it reports on.
- Engine report: `interface/reports/` (`Case`, sections, figures painting the dashboard's ready-to-draw data from `serialise.py`; no geometry decided there). Run `.venv/Scripts/python -m interface.reports.build`.
- Study reports: next to the study, e.g. `studies/liquid_propellant/{study.py, report.py, sections/, figures/}`; PDFs in the study's `output/`.
- Three front ends, one function (`interface.reports.build.build_report`): CLI `python -m interface.reports.build`, TUI `python -m interface.tui.reports_app` (Textual), and `POST /api/engines/{id}/report` behind the dashboard's "Export report" button.


# Purpose
Tool for systems modelling of weapon systems (missiles, torpedoes, satellites). Both the subsystems and the overall
system can be modelled and simulated. Mindset: a systems engineer's. Every modelled system is made of smaller systems,
which can be modelled in turn.

# Codebase logic
- `subsystems/`: the physics of every component needed to model a system (body, propulsion, gnc, actuators, warhead, ...)
- `systems/`: the unique architecture of each system (e.g. `systems/missiles/<name>/`), built from `subsystems/`
- `properties/`, `environment/`: generic material, fluid and propellant properties, and atmosphere/constants, shared by all models
- `analysis/`: frameworks and code for each type of analysis
- `tools/`: utilities (numerical integrators, unit conversions, data import, database IO)

## Project Specific Guidelines

Give engine architeture examples so claude.md understands my logic in terms of framework/code logic architecture- modular systems modelling approach

engineering / modelling agent / systems engineer agent

Structure to code like the physical systems youre trying to model are build - parts (code lines and functions) which make up subcomponents (functions/classes) which again make up subsystems (classes) which finally make up a system (class) 

Think: 3 stage rocket - 3 individual systems - each of whixh consists of engines, actuators, gnc , airframe , - some of these consist of smaller subcomponents like nozzle , turbine, HX, airframe (fuel tank) - compressor (blades)

Each system/component etc has various properties (FlowState, Geometry, HXResult?, Properties/Specs/Characteristics (efficiency, mass, etc)

How to organise/categorise all possible spexs/properties logically and practically? 

Style

Inheritance 

Rather many scripts thab long scripts 

Modular

Represents the physical system im modelling

«Digital model»

Easy to read

Class

varianle_