from properties.fluids.fluid import Fluid


class GasModel:
    """
    Calorically imperfect ideal gas: cp(T) and gamma(T) of real air (CoolProp), constant R.
    The working fluid is air throughout, including downstream of a combustor.
    """

    def __init__(self, fluid: str = "Air"):
        self.fluid = Fluid(fluid)
        self.R = self.fluid.R                   # [J/(kg K)] 287.05 for air

    def cp(self, T: float) -> float:
        """Ideal-gas cp at T [J/(kg K)]."""
        return self.fluid.cp0(T)

    def gamma(self, T: float) -> float:
        cp = self.cp(T)
        cv = cp - self.R
        gamma = cp / cv
        return gamma

    def a(self) -> float:
        a = 340.29  #at sea level for now, later consider altitude
        return a
