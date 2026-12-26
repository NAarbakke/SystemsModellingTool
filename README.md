# Systems Modelling Tool

A modular systems-engineering codebase for modelling flight vehicles (missiles,
cruise vehicles) and their propulsion, GNC, and actuation subsystems.

The code is organised to mirror the physical hierarchy of the vehicles it
models: parts → subcomponents → subsystems → systems.

Purpose of the flight tool: reveal whether systems max out their manoeuvrability,
speed, etc. in test firings or have margin left (collected data alone won't show
this), give more complete velocity profiles, and build understanding of systems
without detailed collection yet.

```
systems/          Top-level vehicle assemblies (e.g. cruise_missile.py) and per-system
                    folders (missiles/, torpedoes/, satellites/, seekers/, propulsion/)
subsystems/        Physical subsystems the systems are built from
  actuators/        Fins, TVC, RCS, jet vanes
  body/              Airframe: aerodynamics, flight dynamics (EoMs), structures, thermodynamics
  dynamics/          Equations of motion
  gnc/               Guidance, Navigation, Control
  propulsion/        Engine components (inlets, compressors, turbines,
                      combustors, heat exchangers, reactors, nozzles, ...)
                      and assembled turbofan/rocket motor models
  warhead/
specifications/     Per-vehicle spec/parameter sets (e.g. SKYF/)
analysis/           Studies: trajectory, stability, detection, combustion, range, ...
environment/        Atmosphere models and physical constants
properties/         Shared fluid, material and propellant property data
tools/              Integrators (RK4, forward Euler), conversions, data import, database IO,
                      report writing (reports/: LaTeX + pgfplots elements)
verifier/           Simulation/model verification tooling
graphics/           Engine layout geometry (to scale) for the dashboard
interface/          FastAPI server (api/), the React dashboard (gui/react/), engine PDF reports (reports/)
studies/            Studies, each with its own report (e.g. liquid_propellant/)
documentation/      Architecture, conventions, theory and guides;
                      requirements.txt; workflow/ task notes (todo.md, lessons.md)
```
## Setup

Dependencies are listed in **`documentation/requirements.txt`** and are installed
into a project-local virtual environment (`.venv/`, gitignored), never into the
system Python. From the repository root (Windows):

```
python -m venv .venv
.venv\Scripts\activate
pip install -r documentation/requirements.txt
```

In VS Code, pick `.venv` via *Python: Select Interpreter*. When you add a
package, install it into `.venv` and add it to `documentation/requirements.txt`.

## Running

Run everything from the repository root so the `subsystems`/`specifications`
namespace packages resolve correctly.

Every engine (turbojets and turbofans, listed in `interface/gui/engines.py`) runs
through the same view, so the CLI, the TUI and the dashboard show the same numbers.
One operating point in the terminal, performance and station tables:

```
.venv\Scripts\python -m interface.cli.run --engine nuclear_turbofan
.venv\Scripts\python -m interface.cli.run --engine nuclear_turbofan --set h_0=5000 --set V_0=250
.venv\Scripts\python -m interface.cli.run --engine nuclear_turbofan --inputs
```

Inputs default to the SKYF specification (`systems/missiles/SSC_X_9_SKYFALL/specifications/`); the flight
condition is altitude and airspeed, with temperature and pressure from the ISA.
The TUI (`python -m interface.tui.reports_app`) shows the same tables live and
builds PDF reports. Studies live in `studies/`, each with its report, e.g.
`.venv\Scripts\python -m studies.liquid_propellant.study`; analysis methods in `analysis/`.

Engine dashboards (a to-scale engine drawing with flow plots underneath, live
inputs) are a web site in `interface/gui/react/` (React +
Vite + Tailwind + shadcn/ui) on top of a FastAPI server in `interface/api/`.
Build the site once (needs Node.js), then one command serves everything:

```
cd interface\gui\react && npm install && npm run build
.venv\Scripts\python -m interface.api.app
    http://127.0.0.1:8000/    (dashboard)    http://127.0.0.1:8000/docs    (API)
```

While editing the site, keep the API running and use `npm run dev` in its folder
(http://localhost:5173/react/) for instant reload.

### Using the dashboard

Choose an engine in the header. Drag the sliders or type values in the left
panel. Changed inputs show their original values and individual reset controls.
**Ctrl+B** (or **Cmd+B**) toggles the inputs. On narrow screens the panel opens
over the dashboard.

Hover to inspect a station, then click a number or plot point to pin its readings.
With a station button focused, use left and right to move along its stream and
up and down to switch between bypass and core. **Compare stations** holds the
first station while you select the second. **Lock axes** holds the vertical plot
scales while the inputs change. A gap or dash means the value is unavailable.

The schematic uses model dimensions for the inlet radius, axial compressor,
fan, reactor length and nozzle exit areas where available. The other lengths,
blade shapes and fairings are illustrative. Select a compressor stage in the
drawing or table to see its dimensions in millimetres.

PDF engine reports (design point, station flow state, compressor, off-design sweeps) are
LaTeX with pgfplots figures; they need TeX Live (`latexmk`, `xelatex`) on PATH:

```
.venv\Scripts\python -m interface.reports.build            # -> interface/reports/output/conventional.pdf
.venv\Scripts\python -m interface.reports.build --set M_0=0.7 --sweep M_0 T_tet
```

The same reports from a terminal UI (`.venv\Scripts\python -m interface.tui.reports_app`) or the
dashboard's **Export report** button (current slider values, via `POST /api/engines/{id}/report`).

## Status

Under active development. The engine models, CLI, dashboard API and reports run;
open items (unfinished modules) are in
`documentation/workflow/todo.md`.
