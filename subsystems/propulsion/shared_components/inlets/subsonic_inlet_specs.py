from dataclasses import dataclass


@dataclass
class SubsonicInletSpecs:
    """
    No defaults: values come from a vehicle specification (e.g. systems/missiles/SSC_X_9_SKYFALL/specifications/engine.py).
    Dimensions live in SubsonicInletGeometry.
    """
    PR: float           # [-] total pressure recovery (Pt_out / Pt_in)
