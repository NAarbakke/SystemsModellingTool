
class CombustionChamber:
    """
    In effect just a wrapper so that modelling fidelity can be chosen independently
    """
    def __init__(self, model_fidelity):
        self.model = model_fidelity
        
    def compute_chamber_state(self, dt, flow_state: FlowState, grain_state: GrainState) -> FlowState:
        flow_state, grain_state = self.model.compute_chamber_state(dt, flow_state, grain_state)
        return flow_state, grain_state