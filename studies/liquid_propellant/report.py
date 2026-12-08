"""
The liquid-propellant mixture-ratio report: operating point, optima and curves against O/F, assembled from sections.
"""
from analysis.combustion.find_optimal_OF import OFStudy, OFSweep, OptimalOF
from tools.reports.latex import escape, num
from tools.reports.report import Report
from studies.liquid_propellant.sections.of_study import OperatingPoint, OptimalMixtureRatio
from subsystems.propulsion.liquid_rockets.liquid_rocket_engine_specs import LiquidRocketEngineSpecs

AUTHOR = "Systems Modelling Tool"


def of_study_report(engine: LiquidRocketEngineSpecs, cases: list[tuple[OFStudy, OFSweep, OptimalOF]],
                    eps_note: str) -> Report:
    pair = rf"{escape(engine.oxidiser.name)}/{escape(engine.fuel.name)}"
    optima = ", ".join(rf"{num(o.OF, 3)} ({s.chemistry.replace('_', ' ')})" for s, _, o in cases)
    return Report(
        title=rf"{escape(engine.name)}: optimal mixture ratio",
        subtitle=rf"{pair} propellant study with NASA CEA",
        author=AUTHOR,
        abstract=(rf"The oxidiser-to-fuel ratio of the {escape(engine.name)} ({pair}, $P_c$ = {num(engine.P_c * 1e-6, 3)}~MPa) "
                  rf"is optimised with NASA CEA. Optimal $O/F$: {optima}; published: {num(engine.OF, 3)}."),
        sections=[OperatingPoint(engine, cases[0][0], eps_note), OptimalMixtureRatio(engine, cases)])
