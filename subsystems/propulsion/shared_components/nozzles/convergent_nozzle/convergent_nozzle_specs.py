from dataclasses import dataclass


@dataclass
class ConvergentNozzleSpecs:
    """
    No defaults: values come from a vehicle specification (e.g. systems/missiles/SSC_X_9_SKYFALL/specifications/engine.py).
    """
    eta_isen: float     # [-]   isentropic efficiency
    A_exit: float       # [m^2] exit area
    C_discharge: float  # [-]   discharge coefficient
