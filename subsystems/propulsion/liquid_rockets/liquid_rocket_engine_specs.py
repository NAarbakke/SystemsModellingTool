"""
Published data of a liquid rocket engine, per thrust chamber. Values live in systems/propulsion/liquid_rocket_engines/.
"""
from dataclasses import dataclass

from environment.constants import P_atm_0, g_0
from properties.propellants.liquid_propellants_data import LiquidPropellant
from subsystems.propulsion.liquid_rockets.liquid_propellant_parameters import LiquidPropellantParameters


@dataclass(frozen=True)
class LiquidRocketEngineSpecs:
    name: str
    fuel: LiquidPropellant
    oxidiser: LiquidPropellant
    cycle: str
    P_c: float              # Chamber pressure [Pa]
    OF: float               # Oxidiser-to-fuel mass ratio [-]
    Isp_sl: float           # Sea-level specific impulse [s]
    Isp_vac: float          # Vacuum specific impulse [s]
    F_vac: float            # Vacuum thrust per chamber [N]
    eps: float | None = None    # Nozzle area ratio A_e/A_t [-], None if unpublished

    @property
    def propellant(self) -> LiquidPropellantParameters:
        """The propellant pair at the published O/F."""
        return LiquidPropellantParameters(self.fuel, self.oxidiser, self.OF)

    def eps_from_isp(self, c_star: float) -> float:
        """Area ratio implied by the published sea-level and vacuum Isp [-]:
        Isp_vac - Isp_sl = P_atm A_e / (m_dot g_0) = P_atm eps c* / (P_c g_0)."""
        return (self.Isp_vac - self.Isp_sl) * g_0 * self.P_c / (P_atm_0 * c_star)
