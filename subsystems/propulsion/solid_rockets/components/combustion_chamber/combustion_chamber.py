# in effect this is just a wrapper so one can easily choose modelling fidelity!!!

class CombustionChamber:
    def __init__(self, grain_geometry: ....):
        
    def compute_chamber_state(self, model) -> CombustionChamberState:
        #model = ZeroDimensionalModel(GrainGeometry, Propellant, MotorGeometry)
        #model = one_dimensional_model
        state = model.compute_chamber_state(t)
        return CombustionChamberState(
            P_chamber = state[0],
            r_burn = ,
            A_burn = ,
            T_chamber = ,
            m_dot = )