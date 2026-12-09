
class CombustionChamber:
    def __init__(self, state: CombustionChamberState):
        self.zero_dimensional_model = ZeroDimensionalModel(GrainGeometry, Propellant, MotorGeometry)
        
        
    def compute_chamber_state(self) -> CombustionChamberState:
        state = self.zero_dimensional_model.compute_chamber_state(t)
        return CombustionChamberState(
            P_chamber = state[0],
            
        )