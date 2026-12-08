"""
Liquid propellant study: optimal O/F of the Dnepr first-stage engine (RD-263, N2O4/UDMH) with NASA CEA.

Sweeps O/F at the published chamber pressure, finds the optimum for shifting-equilibrium and frozen-at-throat
chemistry, prints the result and writes a PDF report with the curves (studies/liquid_propellant/output/liquid_propellant_study.pdf).

Run from the repo root: .venv/bin/python -m studies.liquid_propellant.study
"""
from pathlib import Path

from analysis.combustion.cea.rocket_cea import RocketCEA
from analysis.combustion.find_optimal_OF import OBJECTIVES, OFStudy
from environment.constants import P_atm_0
from studies.liquid_propellant.report import of_study_report
from systems.propulsion.liquid_rocket_engines.RD_263 import RD_263

engine = RD_263
OBJECTIVE = "Isp"                           # Isp | Isp_vac | c_star | rho_Isp
CHEMISTRIES = ["equilibrium", "frozen_throat"]
P_amb = P_atm_0                             # First stage: delivered Isp at sea level [Pa]
OF_min, OF_max, n_points = 1.0, 5.0, 81
PDF = Path(__file__).parent / "output" / "liquid_propellant_study.pdf"


#---- Nozzle area ratio: published if known, else implied by the published sea-level and vacuum Isp ----#
if engine.eps is not None:
    eps = engine.eps
    eps_note = "Area ratio: published."
else:
    c_star = RocketCEA(engine.fuel, engine.oxidiser).solve(engine.OF, engine.P_c, eps=10.0).c_star     # c* independent of eps
    eps = engine.eps_from_isp(c_star)
    eps_note = (r"Area ratio not published: estimated from $I_{sp,vac} - I_{sp,SL} = P_a\,\varepsilon\,c^*/(P_c\,g_0)$ "
                r"with the ideal CEA $c^*$ at the published $O/F$.")


#---- Study ----#
cases = []
for chemistry in CHEMISTRIES:
    study = OFStudy(engine.fuel, engine.oxidiser, engine.P_c, eps, P_amb, chemistry, OBJECTIVE)
    sweep = study.sweep(OF_min, OF_max, n_points)
    cases.append((study, sweep, study.optimise(sweep)))


#---- Results ----#
label, unit, _ = OBJECTIVES[OBJECTIVE]
print(f"\n{engine.name}  {engine.oxidiser.name}/{engine.fuel.name}  P_c = {engine.P_c * 1e-6:.1f} MPa  "
      f"eps = {eps:.1f}  P_amb = {P_amb * 1e-3:.1f} kPa")
print(f"Objective: {label} [{unit}]   Published O/F = {engine.OF}, Isp = {engine.Isp_sl:.0f} s (SL) / {engine.Isp_vac:.0f} s (vac)\n")
print(f"{'Chemistry':<15}{'O/F_opt':>9}{'Isp [s]':>10}{'Isp_vac [s]':>13}{'c* [m/s]':>10}{'T_c [K]':>9}{'M_w [g/mol]':>13}")
for study, _, opt in cases:
    r = opt.result
    print(f"{study.chemistry:<15}{opt.OF:>9.3f}{r.Isp:>10.1f}{r.Isp_vac:>13.1f}{r.c_star:>10.1f}{r.T_c:>9.0f}{r.M_w_c * 1e3:>13.2f}")

print(f"\nSweep ({cases[0][0].chemistry}):")
print(f"{'O/F':>6}{'Isp [s]':>10}{'Isp_vac [s]':>13}{'c* [m/s]':>10}{'T_c [K]':>9}")
_, sweep, _ = cases[0]
for r in sweep.results[::8]:
    if r:
        print(f"{r.OF:>6.2f}{r.Isp:>10.1f}{r.Isp_vac:>13.1f}{r.c_star:>10.1f}{r.T_c:>9.0f}")

PDF.parent.mkdir(parents=True, exist_ok=True)
print(f"\nReport: {of_study_report(engine, cases, eps_note).build(PDF)}")
