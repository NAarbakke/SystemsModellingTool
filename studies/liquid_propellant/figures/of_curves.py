"""
Rocket performance against O/F, one panel per quantity, one line per chemistry assumption.
Optima marked on the objective's panel; the engine's published O/F drawn as a vertical line on every panel.
"""
from analysis.combustion.find_optimal_OF import OFSweep, OFStudy, OptimalOF, bulk_density
from tools.reports.elements.plot import ABOVE, Axis, Figure, GroupPlot, Line, VLine

# (result attribute or function of (result, study), y label, SI -> display scale)
PANELS = [
    ("Isp", r"$I_{sp}$ at $P_a$ [s]", 1.0),
    ("Isp_vac", r"$I_{sp,vac}$ [s]", 1.0),
    ("c_star", r"$c^*$ [m/s]", 1.0),
    ("C_F", r"$C_F$ at $P_a$ [-]", 1.0),
    ("T_c", r"$T_c$ [K]", 1.0),
    ("M_w_c", r"$\mathcal{M}_c$ [g/mol]", 1e3),
    ("gamma_c", r"$\gamma_c$ [-]", 1.0),
    ("rho_Isp", r"$\rho_b I_{sp}$ [g\,s/cm$^3$]", 1e-3),
]
STYLES = {"equilibrium": "color=total, thick, no markers", "frozen_chamber": "color=static, thick, dashed, no markers",
          "frozen_throat": "color=static, thick, dashed, no markers"}
NAMES = {"equilibrium": "Shifting equilibrium", "frozen_chamber": "Frozen at chamber", "frozen_throat": "Frozen at throat"}


def _series(study: OFStudy, sweep: OFSweep, key: str) -> list[float]:
    if key == "rho_Isp":
        return [r.Isp * bulk_density(r.propellant.OF, study.fuel, study.oxidiser) if r else None for r in sweep.results]
    return list(sweep.series(key))


def _value(study: OFStudy, opt: OptimalOF, key: str) -> float:
    r = opt.result
    return r.Isp * bulk_density(r.propellant.OF, study.fuel, study.oxidiser) if key == "rho_Isp" else getattr(r, key)


def of_curves(cases: list[tuple[OFStudy, OFSweep, OptimalOF]], OF_engine: float, engine: str) -> Figure:
    axes = []
    for i, (key, ylabel, scale) in enumerate(PANELS):
        marks = []
        for study, sweep, opt in cases:
            legend = NAMES[study.chemistry] if i == 0 else None
            marks.append(Line(list(sweep.OF), [v * scale if v is not None else None for v in _series(study, sweep, key)],
                              style=STYLES[study.chemistry], legend=legend))
            if key == study.objective:
                marks.append(Line([opt.OF], [_value(study, opt, key) * scale],
                                  style=f"only marks, mark=*, mark size=2pt, forget plot, {STYLES[study.chemistry].split(',')[0]}"))
        marks.append(VLine(OF_engine, style="black!60, densely dotted"))
        options = {"xlabel": "{$O/F$ [-]}", "ylabel": f"{{{ylabel}}}", "grid": "major"}
        if i == 0:
            options["legend style"] = ABOVE
        axes.append(Axis(marks, options))

    drawing = GroupPlot(axes, 2, {"width": r"0.47\textwidth", "height": "4.6cm", "scaled y ticks": "false",
                                  "yticklabel style": "{/pgf/number format/fixed}", "xmin": f"{cases[0][1].OF[0]:g}",
                                  "xmax": f"{cases[0][1].OF[-1]:g}"})
    objective = cases[0][0].objective
    caption = (r"Ideal performance against mixture ratio (NASA CEA, infinite-area combustor). Dots: optimum of "
               rf"{PANELS_BY_KEY.get(objective, objective)} per chemistry assumption; dotted line: published {engine} $O/F$. "
               r"Chamber quantities ($c^*$, $T_c$, $\mathcal{M}_c$, $\gamma_c$) do not depend on the nozzle chemistry, "
               r"so their two lines coincide.")
    return Figure(drawing, caption, "of-curves")


PANELS_BY_KEY = {k: label.split(" [")[0] for k, label, _ in PANELS}
