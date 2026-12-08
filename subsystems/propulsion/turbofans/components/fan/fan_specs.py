from dataclasses import dataclass


@dataclass
class FanSpecs:
    """
    No defaults: values come from a vehicle specification (e.g. systems/missiles/SSC_X_9_SKYFALL/specifications/engine.py).
    """
    PR: float           # [-] total pressure ratio
    eta_poly: float     # [-] polytropic efficiency
    r_tip: float        # [m] tip radius
    r_hub: float        # [m] hub radius
    M_face: float       # [-] design point face Mach nr - sets how much air the engine swallows
