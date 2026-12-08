


class Booster_with_GNC(Stage):
    def __init__(self):
        # Subsystems
        self.propulsion = RocketEngineSimple(..)
        #self.actuator = ThrustVectorControl(..)

        # GNC
        self.guidance = PitchProgram(..)
        #self.navigation = FromStateWithNoise(...)
        #self.control = PIDController(..)

        # Properties
        self.physical_properties = PhysicalProperties(..)
        #self.aerodynamics = AeroConstModel     #for splashdown estimation