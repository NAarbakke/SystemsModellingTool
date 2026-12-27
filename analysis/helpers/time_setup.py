

@dataclass
class TimeSetup:
    dt: float               # [s] time step
    t_start: float = 0.0    # [s]
    t_max: float = 100.0    # [s] stops a loop that never meets its end condition