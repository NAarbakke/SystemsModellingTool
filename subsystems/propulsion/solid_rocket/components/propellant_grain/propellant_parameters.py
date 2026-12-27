import math
from dataclasses import dataclass

from properties.propellants.solid_propellant_compounds_data import SolidPropellantCompound
from subsystems.propulsion.helpers.propellant_parameters import PropellantParameters


@dataclass(frozen=True)
class SolidPropellantParameters(PropellantParameters):
    a_coeff: float              # [m/s] burn rate coefficient (grain composition dependent)
    n_coeff: float              # [-] pressure exponent (grain composition dependent)

    # Grain composition: (compound, mass fraction) pairs, e.g. ((AP, 0.70), (Al, 0.15), (HTPB, 0.15))
    composition: tuple[tuple[SolidPropellantCompound, float], ...]

    def __post_init__(self):
        if not math.isclose(sum(self.mass_fractions), 1.0, abs_tol=1e-6):
            raise ValueError(f"Mass fractions of the grain sum to {sum(self.mass_fractions):.6g}, not 1")

    @property
    def reactants(self) -> tuple[SolidPropellantCompound, ...]:
        return tuple(compound for compound, _ in self.composition)

    @property
    def mass_fractions(self) -> tuple[float, ...]:
        return tuple(f for _, f in self.composition)

    @property
    def rho_grain(self) -> float:
        """[kg/m3] grain density as mixed."""
        return 1 / sum(f / compound.rho for compound, f in self.composition)

    def burn_rate(self, P_chamber) -> float:
        return self.a_coeff * P_chamber**self.n_coeff
