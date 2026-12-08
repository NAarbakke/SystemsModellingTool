"""
Optimal mixture ratio of one engine: operating point, optima per chemistry assumption, curves against O/F.
"""
from analysis.combustion.find_optimal_OF import OBJECTIVES, OFStudy, OFSweep, OptimalOF
from tools.reports.elements.element import Element, Raw
from tools.reports.elements.table import Group, Table
from studies.liquid_propellant.figures.of_curves import NAMES, of_curves
from tools.reports.latex import escape, num
from tools.reports.report import Section
from subsystems.propulsion.liquid_rockets.liquid_rocket_engine_specs import LiquidRocketEngineSpecs


class OperatingPoint(Section):
    title = "Engine and operating point"
    label = "operating-point"

    def __init__(self, engine: LiquidRocketEngineSpecs, study: OFStudy, eps_note: str):
        self.engine, self.study, self.eps_note = engine, study, eps_note

    def elements(self) -> list[Element]:
        e, s = self.engine, self.study
        rows = [
            ["Propellants", rf"{escape(e.oxidiser.name)} / {escape(e.fuel.name)}", ""],
            ["Cycle", escape(e.cycle), ""],
            ["Chamber pressure $P_c$", num(e.P_c * 1e-6, 3), "MPa"],
            ["Published mixture ratio $O/F$", num(e.OF, 3), "--"],
            [r"Published $I_{sp}$ sea level / vacuum", rf"{num(e.Isp_sl, 3)} / {num(e.Isp_vac, 3)}", "s"],
            [r"Nozzle area ratio $\varepsilon$", num(s.eps, 3), "--"],
            ["Ambient pressure $P_a$", num(s.P_amb * 1e-3, 4), "kPa"],
            [rf"Injection temperature {escape(e.oxidiser.name)} / {escape(e.fuel.name)}",
             rf"{num(e.oxidiser.T, 4)} / {num(e.fuel.T, 4)}", "K"],
            [rf"Liquid density {escape(e.oxidiser.name)} / {escape(e.fuel.name)}",
             rf"{num(e.oxidiser.rho, 4)} / {num(e.fuel.rho, 4)}", r"kg/m$^3$"],
        ]
        table = Table("Engine data and study inputs.", "operating-point", [["Quantity", "Value", "Unit"]],
                      [Group(rows)], "lrl", notes=[self.eps_note])
        return [Raw(rf"The study finds the oxidiser-to-fuel ratio that maximises the "
                    rf"{escape(OBJECTIVES[s.objective][0].lower())} of the {escape(e.name)} thrust chamber "
                    r"(\autoref{tab:operating-point}). Every point is a NASA CEA rocket problem with an infinite-area "
                    r"combustor, solved twice: with shifting equilibrium through the nozzle (upper bound) and with the "
                    r"composition frozen at the throat (lower bound). The real engine lies between the two."), table]


class OptimalMixtureRatio(Section):
    title = "Optimal mixture ratio"
    label = "optimal-of"

    def __init__(self, engine: LiquidRocketEngineSpecs, cases: list[tuple[OFStudy, OFSweep, OptimalOF]]):
        self.engine, self.cases = engine, cases

    def elements(self) -> list[Element]:
        header = [["Chemistry", r"$O/F_{opt}$", r"$I_{sp}$ [s]", r"$I_{sp,vac}$ [s]", r"$c^*$ [m/s]", r"$T_c$ [K]",
                   r"$\mathcal{M}_c$ [g/mol]", r"$\gamma_c$"]]
        rows = [[NAMES[s.chemistry], num(o.OF, 4), num(o.result.Isp, 4), num(o.result.Isp_vac, 4), num(o.result.c_star, 4),
                 num(o.result.T_c, 4), num(o.result.M_w_c * 1e3, 4), num(o.result.gamma_c, 4)] for s, _, o in self.cases]
        objective = escape(OBJECTIVES[self.cases[0][0].objective][0].lower())
        table = Table(rf"Mixture ratio of maximum {objective}.", "optimum", header, [Group(rows)], "l" + "r" * 7, small=True)
        fig = of_curves(self.cases, self.engine.OF, escape(self.engine.name))
        optima = [o.OF for _, _, o in self.cases]
        lo, hi = min(optima), max(optima)
        return [Raw(rf"The optimum lies between $O/F = {num(lo, 3)}$ and ${num(hi, 3)}$ "
                    rf"(\autoref{{tab:optimum}}); the published {escape(self.engine.name)} value of "
                    rf"${num(self.engine.OF, 3)}$ sits {'inside' if lo <= self.engine.OF <= hi else 'outside'} that band. "
                    r"Performance against mixture ratio is in \autoref{fig:of-curves}. Equilibrium recombination in the "
                    r"nozzle releases more heat at high $O/F$ (more dissociated products), which moves its optimum leaner in fuel."),
                table, fig]
