"""
Real-fluid properties from CoolProp (Helmholtz-energy equations of state, NIST-grade).
One Fluid per CoolProp fluid name, e.g. Fluid("Air"), Fluid("Helium"), Fluid("INCOMP::LiqNa").
"""
import threading

import CoolProp.CoolProp as CP

P_REF = 101325.0                    # [Pa] reference pressure for ideal-gas properties (cp0 does not depend on it)


class Fluid:
    """
    Thermodynamic and transport properties of one fluid, in SI units.
    Each thread gets its own CoolProp state (creating one costs ~0.2 ms, a property call ~10 us).
    """

    def __init__(self, name: str):
        self.name = name
        self._backend, self._fluid = name.split("::") if "::" in name else ("HEOS", name)
        self._local = threading.local()

    @property
    def _state(self) -> CP.AbstractState:
        state = getattr(self._local, "state", None)
        if state is None:
            state = self._local.state = CP.AbstractState(self._backend, self._fluid)
        return state

    def _at(self, T: float, P: float) -> CP.AbstractState:
        state = self._state
        state.update(CP.PT_INPUTS, P, T)
        return state

    @property
    def R(self) -> float:
        """Specific gas constant [J/(kg K)]."""
        return self._state.gas_constant() / self._state.molar_mass()

    def cp0(self, T: float) -> float:
        """Ideal-gas specific heat at constant pressure [J/(kg K)]."""
        return self._at(T, P_REF).cp0mass()

    def rho(self, T: float, P: float) -> float:
        """Density [kg/m^3]."""
        return self._at(T, P).rhomass()

    def cp(self, T: float, P: float) -> float:
        """Specific heat at constant pressure [J/(kg K)]."""
        return self._at(T, P).cpmass()

    def mu(self, T: float, P: float) -> float:
        """Dynamic viscosity [Pa s]."""
        return self._at(T, P).viscosity()

    def k(self, T: float, P: float) -> float:
        """Thermal conductivity [W/(m K)]."""
        return self._at(T, P).conductivity()

    def properties(self, T: float, P: float) -> dict:
        """rho, cp, mu, k and Pr at one state, as the heat-transfer correlations take them."""
        state = self._at(T, P)
        rho, cp, mu, k = state.rhomass(), state.cpmass(), state.viscosity(), state.conductivity()
        return dict(rho=rho, cp=cp, mu=mu, k=k, Pr=mu * cp / k)
