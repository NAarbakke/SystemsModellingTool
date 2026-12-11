

class ZeroDimensionalModel:
    """
    Assumes m_dot_burn = m_dot_nozzle throughout (steady state equilibrium)
    
    Unknown parameters that must be optimized for using SID:
        a_coeff     xx < xx < xx
        n_coeff     < 1
    """
    def __init__(self, grain_geometry: GrainGeometry, propellant_parameters: PropellantParameters, motor_geometry: MotorGeometry):
        self.grain_geometry = BATES(GrainGeometry)     # should be able to choose which ever grain geo - choice of BATES should live in Tsirkon class? to keep this one generic
        self.a_coeff = propellant_parameters.a_coeff
        self.A_throat = motor_geometry.A_throat

    def compute_chamber_state(self, t, state: FlowState) -> CombustionChamberState:         # issue wit this method: i have not converged/solved for my actual pressure
        P_chamber = state.P_chamber
        r_burn = state.r_burn
        A_burn = state.A_burn = self.grain_geometry.A_burn(r_burn)  #how to solve this one? maybe i dont need A_burn in state dataclass
        
        while A_burn > 0:
            T_chamber = #cea 
            gamma = #cea 
            R = #cea 
            
            r_dot_burn = self.a_coeff * P_chamber ** self.n_coeff
            r_burn = r_dot_burn * t 
            A_burn = grain_geometry.A_burn(r_burn)
            c_star_theoretical = np.sqrt(((R * T_chamber) / gamma) * ((gamma + 1) / 2)**((gamma + 1) / (gamma - 1)))
            P_chamber = ((self.rho_grain * A_burn * self.a_coeff * c_star_theoretical) / self.A_throat) ** (1 / (1 - self.n_coeff))
            V_burned = grain_geometry.V_burned(r_burn)
            m_dot_burn = self.rho_grain * A_burn * r_dot_burn   # = m_dot_grain
            
        return CombustionChamberState(
            P_chamber,    #output instead m_dot, V_exit?? nah dont think so
            r_burn,
            A_burn,
            T_chamber,
            m_dot = m_dot_burn)