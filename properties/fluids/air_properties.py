from properties.fluids.fluid import Fluid

_air = Fluid("Air")


def air_properties(T, P=101325.0):
    """Air properties (CoolProp): rho, cp, mu, k, Pr at T [K] and P [Pa]. Valid 60 - 2000 K."""
    return _air.properties(T, P)
