"""
Solid propellant compounds: the ingredients of a grain, as NASA CEA needs them.
"""
from dataclasses import dataclass

from properties.propellants.propellant_reactant import PropellantReactant

#import from excel file

rho_AP = 1950                                                                       
rho_Al = 2700                           #solid metal, not loose powder (~700): the binder fills the gaps between the particles
rho_HTPB_R45HTLO = 899                  #depending on formulation


@dataclass(frozen=True)
class SolidPropellantCompound(PropellantReactant):
    """T is the grain temperature before ignition, rho the density of the compound inside the cast grain."""


#---- Oxidisers ----#
AP = SolidPropellantCompound("AP", "NH4CLO4(I)", 298.15, rho_AP)

#---- Metal fuels ----#
Al = SolidPropellantCompound("Al", "AL(cr)", 298.15, rho_Al)

#---- Binders ----#
# IPDI-cured R-45M, not in the CEA database. Formula and h_f: Thomas & Petersen (2021), DOI 10.2514/6.2021-1971
HTPB = SolidPropellantCompound("HTPB", "HTPB", 298.15, rho_HTPB_R45HTLO,
                               formula={"C": 213.8, "H": 323.0, "O": 4.6, "N": 2.3}, M_w=2.9993, h_f=114e3)
