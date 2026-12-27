"""
Optimal oxidiser-to-fuel ratio of a liquid rocket engine with NASA CEA, for a given fuel, oxidiser, chamber pressure,
nozzle area ratio and ambient pressure.

OFStudy.sweep() maps performance over an O/F range; OFStudy.optimise() brackets the best grid point of a sweep and
refines it by golden-section search. The objective is one of OBJECTIVES (delivered Isp by default).
"""
import math
from dataclasses import dataclass

import numpy as np

from analysis.combustion.cea.rocket_cea import RocketCEA, RocketCombustionResult
from properties.propellants.liquid_propellants_data import LiquidPropellant
from subsystems.propulsion.liquid_rockets.liquid_propellant_parameters import LiquidPropellantParameters


def bulk_density(OF: float, fuel: LiquidPropellant, oxidiser: LiquidPropellant) -> float:
    """Density of the propellant load at mixture ratio OF [kg/m^3]."""
    return (1 + OF) / (OF / oxidiser.rho + 1 / fuel.rho)


# Objective: (label, unit, value of one point). rho_Isp is the figure of merit for volume-limited vehicles.
OBJECTIVES = {
    "Isp": ("Delivered specific impulse", "s", lambda r, study: r.Isp),
    "Isp_vac": ("Vacuum specific impulse", "s", lambda r, study: r.Isp_vac),
    "c_star": ("Characteristic velocity", "m/s", lambda r, study: r.c_star),
    "rho_Isp": ("Density specific impulse", "kg s/m^3", lambda r, study: r.Isp * bulk_density(r.propellant.OF, study.fuel, study.oxidiser)),
}


@dataclass
class OFSweep:
    """CEA results over a grid of O/F; failed points are None."""
    OF: np.ndarray
    results: list[RocketCombustionResult | None]

    def series(self, quantity: str) -> np.ndarray:
        """One result attribute along the sweep, NaN where CEA failed."""
        return np.array([getattr(r, quantity) if r else math.nan for r in self.results])


@dataclass
class OptimalOF:
    objective: str
    value: float                        # Objective at the optimum, in OBJECTIVES units
    result: RocketCombustionResult      # Full CEA point at the optimum

    @property
    def OF(self) -> float:
        return self.result.propellant.OF


class OFStudy:
    """One engine operating point (P_c, eps, P_amb) with one propellant pair and chemistry assumption."""

    def __init__(self, fuel: LiquidPropellant, oxidiser: LiquidPropellant, P_c: float, eps: float,
                 P_amb: float = 0.0, chemistry: str = "equilibrium", objective: str = "Isp"):
        if objective not in OBJECTIVES:
            raise ValueError(f"Unknown objective '{objective}', choose from {list(OBJECTIVES)}")
        self.fuel = fuel
        self.oxidiser = oxidiser
        self.P_c = P_c
        self.eps = eps
        self.P_amb = P_amb
        self.chemistry = chemistry
        self.objective = objective

    def evaluate(self, OF: float) -> RocketCombustionResult:
        propellant = LiquidPropellantParameters(self.fuel, self.oxidiser, OF)
        return RocketCEA(propellant).solve_nozzle(self.P_c, self.eps, self.P_amb, self.chemistry)

    def objective_value(self, result: RocketCombustionResult) -> float:
        return OBJECTIVES[self.objective][2](result, self)

    def sweep(self, OF_min: float, OF_max: float, n: int = 41) -> OFSweep:
        OF = np.linspace(OF_min, OF_max, n)
        results = []
        for x in OF:
            try:
                results.append(self.evaluate(x))
            except RuntimeError:
                results.append(None)
        return OFSweep(OF, results)

    def optimise(self, sweep: OFSweep, tol: float = 1e-4) -> OptimalOF:
        """Golden-section search for the maximum, bracketed by the neighbours of the sweep's best point."""
        values = np.array([self.objective_value(r) if r else -math.inf for r in sweep.results])
        i = int(np.argmax(values))
        if not math.isfinite(values[i]):
            raise RuntimeError("No converged point in the sweep")
        if i in (0, len(values) - 1):
            raise RuntimeError(f"Optimum at the edge of the sweep (O/F={sweep.OF[i]:.3g}): widen the O/F range")

        f = lambda x: self.objective_value(self.evaluate(x))
        a, b = sweep.OF[i - 1], sweep.OF[i + 1]
        k = (math.sqrt(5) - 1) / 2
        c, d = b - k * (b - a), a + k * (b - a)
        f_c, f_d = f(c), f(d)
        while b - a > tol:
            if f_c > f_d:
                b, d, f_d = d, c, f_c
                c = b - k * (b - a)
                f_c = f(c)
            else:
                a, c, f_c = c, d, f_d
                d = a + k * (b - a)
                f_d = f(d)

        result = self.evaluate((a + b) / 2)
        return OptimalOF(self.objective, self.objective_value(result), result)
