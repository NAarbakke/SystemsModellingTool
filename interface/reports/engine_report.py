"""
The engine performance report: design point, flow state, compressor and off-design sweeps, assembled from sections.
"""
from interface.gui.dashboard_view import KPIS
from tools.reports.latex import escape, in_sentence, num, split_unit
from interface.reports.case import Case
from tools.reports.report import Report
from interface.reports.sections.compressor import Compressor
from interface.reports.sections.design_point import DesignPoint
from interface.reports.sections.engine_model import EngineModel
from interface.reports.sections.nomenclature import Nomenclature
from interface.reports.sections.off_design import OffDesign
from interface.reports.sections.station_results import StationResults
from interface.reports.sweep import run_sweep
from systems.missiles.SSC_X_9_SKYFALL.specifications.flight_state.cruise import cruise

AUTHOR = "Systems Modelling Tool"


def _kpi(case: Case, key: str) -> str:
    _, unit, scale = KPIS[key]
    return rf"{num(case.snap.result[key] * scale, 3)}~{escape(unit)}"


def _abstract(case: Case, sweep_keys: list[str]) -> str:
    v = case.values
    text = (rf"This report documents the design-point performance of the {escape(case.view.title.lower())} at "
            rf"an altitude of {num(cruise.h, 4)}~m and a true airspeed of {num(cruise.V, 3)}~m/s: a flight Mach number of "
            rf"{num(cruise.M, 3)}, static temperature {num(cruise.atmosphere.T, 4)}~K and static pressure {num(cruise.atmosphere.P * 1e-3, 4)}~kPa "
            rf"(International Standard Atmosphere). The engine delivers a net thrust of {_kpi(case, 'Thrust')}")
    text += rf" at a TSFC of {_kpi(case, 'TSFC')}." if "TSFC" in case.snap.result else "."
    text += (" The flow state at every station"
             + (", the sizing of the axial compressor" if case.snap.sizing else "")
             + (" and the off-design performance against " + ", ".join(
                 escape(in_sentence(split_unit(i.label)[0])) for g in case.view.inputs.values() for i in g if i.key in sweep_keys)
                if sweep_keys else "")
             + " are reported.")
    return text


def engine_report(case: Case, sweep_keys: list[str], n_points: int = 25) -> Report:
    sweeps = [run_sweep(case, key, n_points) for key in sweep_keys]
    sections = [Nomenclature(case), EngineModel(case), DesignPoint(case), StationResults(case)]
    if case.snap.sizing:
        sections.append(Compressor(case))
    if sweeps:
        sections.append(OffDesign(case, sweeps))
    return Report(
        title=escape(case.view.title),
        subtitle="Design-point and off-design performance",
        author=AUTHOR,
        abstract=_abstract(case, sweep_keys),
        sections=sections)
