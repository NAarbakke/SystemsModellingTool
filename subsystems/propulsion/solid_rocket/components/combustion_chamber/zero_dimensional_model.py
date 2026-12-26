
class ZeroDimensionalModel:
    """
    Assumes m_dot_burn = m_dot_nozzle throughout (steady state equilibrium)
    
    Unknown parameters that must be optimized for using SID:
        a_coeff     xx < xx < xx
        n_coeff     < 1
    """
    def __init__(self, grain_geometry: GrainGeometry, propellant_parameters: PropellantParameters, motor_geometry: MotorGeometry):
        self.grain_geometry = grain_geometry #BATES(GrainGeometry)     # should be able to choose which ever grain geo - choice of BATES should live in Tsirkon class? to keep this one generic
        self.propellant = propellant_parameters
        #self.motor_geometry = motor_geometry
        self.A_throat = motor_geometry.A_throat

    def compute_chamber_state(self, dt, flow_state: FlowState, grain_state: GrainState) -> FlowState:
        P_chamber = flow_state.P_chamber     # initial guess from propellant params or prev state??
        r_burn = grain_state.r_burn           # from initial state - rename to x_burn?
        A_burn = grain_state.A_burn           # from initial state
        r_grain_in = grain_state.r_grain_in

        for _ in range(max_iter):
            products = self.propellant.combustion_products(P_chamber)
            
            T_chamber = products.T_chamber 
            gamma = products.gamma
            R = products.R
            
            c_star_theoretical = np.sqrt(((R * T_chamber) / gamma) * ((gamma + 1) / 2)**((gamma + 1) / (gamma - 1)))
            m_dot_burn = self.propellant.rho_grain * A_burn * self.propellant.burn_rate(P_chamber)
            P_new = (m_dot_burn * c_star_theoretical) / self.A_throat
            converged = abs(P_new - P_chamber) < tol * P_new
            P_chamber = P_new
            if converged:
                break

        r_dot_burn = self.propellant.burn_rate(P_chamber)
        r_burn = r_dot_burn * dt 
        r_grain_in += r_burn
        A_burn = self.grain_geometry.A_burn(r_grain_in)
        V_burned = self.grain_geometry.V_burned(r_grain_in)

        flow_state = FlowState(P = P_chamber, T = T_chamber, m_dot = m_dot_burn) #P or Pt
        grain_state = GrainState(r_burn = r_burn, r_grain_in = r_grain_in, A_burn = A_burn, V_burned = V_burned)
        
        return flow_state, grain_state