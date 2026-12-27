"""
NASA CEA rocket problem for any propellant, solid or liquid, with an infinite-area combustor.

RocketCEA takes a PropellantParameters object (SolidPropellantParameters or LiquidPropellantParameters):
    solve_chamber(P_c)          chamber products: all a combustion chamber model needs
    solve_nozzle(P_c, eps)      the same, expanded through the throat to the nozzle exit

Condensed products (liquid Al2O3 of an aluminised grain) are assumed to keep the velocity and temperature of the gas,
so Isp of such propellants is an upper bound: two-phase flow losses are not included.
"""
from dataclasses import dataclass
from functools import lru_cache

import cea
import numpy as np

from environment.constants import R, g_0
from properties.propellants.propellant_reactant import PropellantReactant
from subsystems.propulsion.helpers.propellant_parameters import PropellantParameters

# Where the composition freezes along the nozzle: None = shifting equilibrium, 1 = chamber, 2 = throat.
# Frozen chemistry does not converge for aluminised propellants: the Al2O3 leaves its liquid temperature range.
CHEMISTRY = {"equilibrium": None, "frozen_chamber": 1, "frozen_throat": 2}


@dataclass
class ChamberProducts:
    """Combustion products in the chamber (station c), independent of the nozzle area ratio and ambient pressure."""
    propellant: PropellantParameters
    P_c: float              # Chamber pressure [Pa]
    T_c: float              # Chamber temperature [K]
    M_w_c: float            # Chamber molar mass: total mass, condensed products included, per mole of gas [kg/mol]
    gamma_c: float          # Chamber isentropic exponent [-]
    c_star: float           # Characteristic velocity [m/s]

    @property
    def R_c(self) -> float:
        """Specific gas constant of the chamber products [J/(kg K)]."""
        return R / self.M_w_c


@dataclass
class RocketCombustionResult(ChamberProducts):
    """The chamber products expanded through the nozzle. Stations: c chamber, t throat, e nozzle exit."""
    eps: float              # Nozzle area ratio A_e/A_t [-]
    P_amb: float            # Ambient pressure the delivered Isp is taken at [Pa]
    chemistry: str          # Key of CHEMISTRY

    T_t: float              # Throat temperature [K]
    T_e: float              # Exit temperature [K]
    P_e: float              # Exit pressure [Pa]
    M_w_e: float            # Exit molar mass [kg/mol]
    gamma_e: float          # Exit isentropic exponent [-]
    M_e: float              # Exit Mach number [-]
    v_e: float              # Exit velocity [m/s]

    @property
    def Isp_vac(self) -> float:
        """Vacuum specific impulse [s]: (v_e + P_e A_e / m_dot) / g_0, with A_e / m_dot = eps c* / P_c."""
        return (self.v_e + self.P_e * self.eps * self.c_star / self.P_c) / g_0

    @property
    def Isp(self) -> float:
        """Delivered specific impulse at P_amb [s]."""
        return self.Isp_vac - self.P_amb * self.eps * self.c_star / (self.P_c * g_0)

    @property
    def C_F(self) -> float:
        """Thrust coefficient at P_amb [-]."""
        return self.Isp * g_0 / self.c_star


def _cea_species(reactant: PropellantReactant) -> str | cea.Reactant:
    """The database name, or a custom CEA reactant for a species that is not in the database."""
    if reactant.formula is None:
        return reactant.cea_name
    return cea.Reactant(name=reactant.cea_name, formula=reactant.formula, molecular_weight=reactant.M_w * 1e3,
                        enthalpy=reactant.h_f, enthalpy_units="J/kg", temperature=reactant.T)


@lru_cache
def _build_solver(reactants: tuple[PropellantReactant, ...]) -> tuple[cea.Mixture, cea.RocketSolver, cea.RocketSolution]:
    """CEA mixture, solver and solution of one set of ingredients. Building costs as much as a solve, so it is shared
    by every propellant with the same ingredients (e.g. all points of an O/F sweep)."""
    species = [_cea_species(r) for r in reactants]
    mixture = cea.Mixture(species)
    solver = cea.RocketSolver(cea.Mixture(species, products_from_reactants=True), reactants=mixture)
    return mixture, solver, cea.RocketSolution(solver)


class RocketCEA:
    """The CEA rocket solver of one propellant."""

    def __init__(self, propellant: PropellantParameters):
        self.propellant = propellant
        self._mixture, self._solver, self._solution = _build_solver(propellant.reactants)
        self._weights = np.array(propellant.mass_fractions)
        T_reactants = np.array([r.T for r in propellant.reactants])
        self._h_c = self._mixture.calc_property(cea.ENTHALPY, self._weights, T_reactants) / cea.R

    def solve_chamber(self, P_c: float) -> ChamberProducts:
        """Equilibrium combustion products in the chamber."""
        return ChamberProducts(**self._chamber(self._run(P_c), P_c))

    def solve_nozzle(self, P_c: float, eps: float, P_amb: float = 0.0,
                     chemistry: str = "equilibrium") -> RocketCombustionResult:
        """Chamber products and their expansion to the nozzle exit. CEA does not use P_amb: it only sets Isp and C_F."""
        s = self._run(P_c, eps, chemistry)
        return RocketCombustionResult(
            **self._chamber(s, P_c), eps=eps, P_amb=P_amb, chemistry=chemistry,
            T_t=s.T[1], T_e=s.T[2], P_e=s.P[2] * 1e5,                               # [bar] -> [Pa]
            M_w_e=s.M[2] * 1e-3, gamma_e=s.gamma_s[2], M_e=s.Mach[2],               # [g/mol] -> [kg/mol]
            v_e=s.Isp[2])                                                           # CEA Isp at P_e = exit velocity [m/s]

    def _run(self, P_c: float, eps: float | None = None, chemistry: str = "equilibrium") -> cea.RocketSolution:
        """One CEA solve, to the throat only if eps is None."""
        s = self._solution
        self._solver.solve(s, self._weights, P_c * 1e-5, supar=None if eps is None else [eps],                 # [Pa] -> [bar]
                           n_frz=CHEMISTRY[chemistry], hc=self._h_c)
        if not s.converged:
            mix = ", ".join(f"{f:.3g} {r.name}" for r, f in zip(self.propellant.reactants, self._weights))
            hint = "" if chemistry == "equilibrium" else "; frozen chemistry fails for aluminised propellants, use equilibrium"
            raise RuntimeError(f"CEA did not converge ({mix} by mass, P_c={P_c:.4g} Pa, eps={eps}, {chemistry}{hint})")
        return s

    def _chamber(self, s: cea.RocketSolution, P_c: float) -> dict:
        """The ChamberProducts fields of a solution."""
        return dict(propellant=self.propellant, P_c=P_c, T_c=s.T[0], M_w_c=s.M[0] * 1e-3,       # [g/mol] -> [kg/mol]
                    gamma_c=s.gamma_s[0], c_star=s.c_star[0])
