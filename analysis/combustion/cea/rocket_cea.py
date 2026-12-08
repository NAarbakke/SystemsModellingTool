"""
NASA CEA rocket problem for one bipropellant pair: chamber -> throat -> nozzle exit, infinite-area combustor.
RocketCEA builds the CEA mixtures once; solve() runs one operating point and returns a RocketCombustionResult.
"""
from dataclasses import dataclass

import cea
import numpy as np

from environment.constants import g_0
from properties.propellants.liquid_propellants_data import LiquidPropellant

# Where the composition freezes along the nozzle: None = shifting equilibrium, 1 = chamber, 2 = throat
CHEMISTRY = {"equilibrium": None, "frozen_chamber": 1, "frozen_throat": 2}


@dataclass
class RocketCombustionResult:
    """One CEA rocket point. Stations: c chamber, t throat, e nozzle exit."""
    OF: float               # Oxidiser-to-fuel mass ratio [-]
    P_c: float              # Chamber pressure [Pa]
    eps: float              # Nozzle area ratio A_e/A_t [-]
    P_amb: float            # Ambient pressure the delivered Isp is taken at [Pa]
    chemistry: str          # Key of CHEMISTRY

    T_c: float              # Chamber temperature [K]
    T_t: float              # Throat temperature [K]
    T_e: float              # Exit temperature [K]
    P_e: float              # Exit pressure [Pa]
    M_w_c: float            # Chamber molar mass [kg/mol]
    M_w_e: float            # Exit molar mass [kg/mol]
    gamma_c: float          # Chamber isentropic exponent [-]
    gamma_e: float          # Exit isentropic exponent [-]
    M_e: float              # Exit Mach number [-]
    c_star: float           # Characteristic velocity [m/s]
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


class RocketCEA:
    """A CEA rocket solver for one fuel / oxidiser pair at their injection temperatures."""

    def __init__(self, fuel: LiquidPropellant, oxidiser: LiquidPropellant):
        self.fuel = fuel
        self.oxidiser = oxidiser
        names = [fuel.cea_name, oxidiser.cea_name]
        self._reactants = cea.Mixture(names)
        self._solver = cea.RocketSolver(cea.Mixture(names, products_from_reactants=True), reactants=self._reactants)
        self._solution = cea.RocketSolution(self._solver)
        self._T_reactants = np.array([fuel.T, oxidiser.T])

    def solve(self, OF: float, P_c: float, eps: float, P_amb: float = 0.0,
              chemistry: str = "equilibrium") -> RocketCombustionResult:
        weights = self._reactants.of_ratio_to_weights(np.array([0.0, 1.0]), np.array([1.0, 0.0]), OF)
        h_c = self._reactants.calc_property(cea.ENTHALPY, weights, self._T_reactants) / cea.R
        s = self._solution
        self._solver.solve(s, weights, P_c * 1e-5, supar=[eps], n_frz=CHEMISTRY[chemistry], hc=h_c)    # [Pa] -> [bar]
        if not s.converged:
            raise RuntimeError(f"CEA did not converge ({self.oxidiser.name}/{self.fuel.name}, O/F={OF:.3g}, "
                               f"P_c={P_c:.4g} Pa, eps={eps:.4g}, {chemistry})")

        return RocketCombustionResult(
            OF=OF, P_c=P_c, eps=eps, P_amb=P_amb, chemistry=chemistry,
            T_c=s.T[0], T_t=s.T[1], T_e=s.T[2], P_e=s.P[2] * 1e5,                  # [bar] -> [Pa]
            M_w_c=s.M[0] * 1e-3, M_w_e=s.M[2] * 1e-3,                               # [g/mol] -> [kg/mol]
            gamma_c=s.gamma_s[0], gamma_e=s.gamma_s[2], M_e=s.Mach[2],
            c_star=s.c_star[0], v_e=s.Isp[2])                                       # CEA Isp at P_e = exit velocity [m/s]
