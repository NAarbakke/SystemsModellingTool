

class SolidRocket:
    def __init__(self, grain_geometry: GrainGeometry, propellant_parameters: PropellantParameters, nozzle_geometry: NozzleGeometry):
        self.combustion_chamber = CombustionChamber(grain_geometry, propellant_parameters)
        self.nozzle = ConvergentDivergentConicalNozzle(nozzle_geometry)  # generic nozzle - specify Conical in Tsirkon class?

    def run_point(self, t, dt, flow_state: FlowState, grain_state: GrainState) -> MotorState:
        combustion_chamber = self.combustion_chamber.compute_chamber_state(dt, flow_state, grain_state)
        chamber_state = chamber[0]
        grain_state = chamber[1]
        nozzle_state = self.nozzle.compute_exhaust_state(...)
        return MotorState(
            time = t,    #or dont update in here, only in sim
            chamber = chamber_state,
            grain = grain_state,
            throat = ,
            exit = )

    def simulate(self, dt, flow_state: FlowState, grain_state: GrainState) -> list[MotorState]:
        t = t_start
        history = []
    
        while grain_state.A_burn > 0:
            motor_state = self.run_point(t, dt, flow_state, grain_state)
            history.append(motor_state)
            flow_state = motor_state.chamber     # next pressure guess
            grain_state = motor_state.grain      # updated grain
            t += dt
            
        return history
        
    def ideal_thrust(self, t, motor_state: MotorState, altitude) -> float:
        m_dot = motor_state.exit.m_dot[] #pass t somehow
        V_exit = motor_state.exit.V[]
        P_exit = motor_state.exit.P[]
        A_exit = self.nozzle.A_exit
        P_atm = # call get atm function
        
        F_thrust_ideal = m_dot * V_exit + (P_exit - P_atm) * A_exit
        return F_thrust_ideal

    #def momentum_thrust_ideal(self, ) -> float:    # not alt dependent, add pressure thust in integration loop
        #

    #def corrected_thrust(self, t) -> float: