from dataclasses import dataclass

from subsystems.propulsion.helpers.flow_state import FlowState


@dataclass
class MotorState:
    """
    Complete motor snapshot at a single timestep: the flow state at each
    key station of the motor (chamber, throat, exit) plus the grain
    regression state and derived performance quantities.
    """
    time: float                     # Elapsed time [s]
    chamber: FlowState              # Chamber conditions
    grain: GrainState
    throat: FlowState               # Nozzle throat conditions
    exit: FlowState                 # Nozzle exit plane conditions
