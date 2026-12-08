"""
RD-263 (15D117): one of the four thrust chambers of the RD-264 module, first stage of the R-36M / Dnepr.
Oxidiser-rich staged combustion, N2O4/UDMH. Secondary sources (Wikipedia RD-263/RD-264, Astronautix):
P_c 206 bar, O/F 2.67, Isp 293 s (SL) / 318 s (vac), RD-264 vacuum thrust 4520 kN. Area ratio not published.
"""
from properties.propellants.liquid_propellants_data import N2O4, UDMH
from subsystems.propulsion.liquid_rockets.liquid_rocket_engine_specs import LiquidRocketEngineSpecs

RD_263 = LiquidRocketEngineSpecs(
    name="RD-263",
    fuel=UDMH,
    oxidiser=N2O4,
    cycle="Oxidiser-rich staged combustion",
    P_c=20.6e6,
    OF=2.67,
    Isp_sl=293.0,
    Isp_vac=318.0,
    F_vac=4520e3 / 4,
)
