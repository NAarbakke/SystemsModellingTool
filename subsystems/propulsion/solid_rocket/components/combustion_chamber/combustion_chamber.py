
class CombustionChamber:
    """
    In effect just a wrapper so that modelling fidelity can be chosen independently
    """
    def __init__(self, model_fidelity):
        self.model = model_fidelity
        
    def compute_chamber_state(self, grain_state: GrainState) -> FlowState:
        state = self.model.compute_chamber_state(grain_state)
        return state #now only returns flow state, need grain state too