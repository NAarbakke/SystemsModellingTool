"""
Liquid rocket propellants: the CEA thermo-database species, the injection temperature and the liquid density.
Cryogens are taken at their normal boiling point, which is the temperature CEA tabulates the liquid at.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class LiquidPropellant:
    name: str           # Common name
    cea_name: str       # Species name in the NASA CEA thermo database (cea/data/thermo.lib)
    T: float            # Injection temperature [K]
    rho: float          # Liquid density at T [kg/m^3]


#---- Oxidisers ----#
LOX = LiquidPropellant("LOX", "O2(L)", 90.17, 1141.0)
N2O4 = LiquidPropellant("N2O4", "N2O4(L)", 298.15, 1440.0)
H2O2 = LiquidPropellant("H2O2", "H2O2(L)", 298.15, 1450.0)
IRFNA = LiquidPropellant("IRFNA", "IRFNA", 298.15, 1580.0)

#---- Fuels ----#
LH2 = LiquidPropellant("LH2", "H2(L)", 20.27, 70.8)
LCH4 = LiquidPropellant("LCH4", "CH4(L)", 111.643, 422.6)
RP1 = LiquidPropellant("RP-1", "RP-1", 298.15, 810.0)
UDMH = LiquidPropellant("UDMH", "C2H8N2(L),UDMH", 298.15, 791.0)
MMH = LiquidPropellant("MMH", "CH6N2(L)", 298.15, 874.0)
N2H4 = LiquidPropellant("N2H4", "N2H4(L)", 298.15, 1004.0)
