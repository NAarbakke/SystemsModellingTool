"""
One propellant ingredient as NASA CEA needs it. Base of the liquid propellants and the solid propellant compounds.
"""
from dataclasses import dataclass, field


@dataclass(frozen=True)
class PropellantReactant:
    name: str           # Common name
    cea_name: str       # Species name in the NASA CEA thermo database (cea/data/thermo.lib)
    T: float            # Temperature before combustion: injection (liquid) or grain (solid) [K]
    rho: float          # Density at T [kg/m^3]

    # Only for a species that is not in the CEA database; cea_name is then a free label
    formula: dict[str, float] | None = field(default=None, hash=False)      # Atoms per molecule
    M_w: float | None = None                                                # Molar mass of formula [kg/mol]
    h_f: float | None = None                                                # Enthalpy of formation at T [J/kg]
