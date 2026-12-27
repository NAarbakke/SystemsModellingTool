from dataclasses import dataclass

from properties.propellants.liquid_propellants_data import LiquidPropellant
from subsystems.propulsion.helpers.propellant_parameters import PropellantParameters


@dataclass(frozen=True)
class LiquidPropellantParameters(PropellantParameters):
    """A bipropellant pair at one mixture ratio."""
    fuel: LiquidPropellant
    oxidiser: LiquidPropellant
    OF: float                   # [-] oxidiser-to-fuel mass ratio

    @property
    def reactants(self) -> tuple[LiquidPropellant, ...]:
        return self.fuel, self.oxidiser

    @property
    def mass_fractions(self) -> tuple[float, ...]:
        return 1 / (1 + self.OF), self.OF / (1 + self.OF)
