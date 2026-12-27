from analysis.combustion.cea.rocket_cea import RocketCEA
from subsystems.propulsion.solid_rocket.components.propellant_grain.propellant_parameters import SolidPropellantParameters


class ZeroDimensionalModel:
    """
    Assumes m_dot_burn = m_dot_nozzle throughout (steady state equilibrium)
    
    Unknown parameters that must be optimized for using SID:
        a_coeff     xx < xx < xx
        n_coeff     < 1
    """
    def __init__(self, grain_geometry: GrainGeometry, propellant_parameters: SolidPropellantParameters, nozzle_geometry: NozzleGeometry):
        self.grain_geometry = grain_geometry #BATES(GrainGeometry)     # should be able to choose which ever grain geo - choice of BATES should live in Tsirkon class? to keep this one generic
        self.propellant = propellant_parameters
        self.cea = RocketCEA(propellant_parameters)
        self.nozzle_geometry = nozzle_geometry

    def compute_chamber_state(self, dt, flow_state: FlowState, grain_state: GrainState) -> FlowState:
        P_chamber = flow_state.Pt     # initial guess from propellant params or prev state??
        r_burn = grain_state.r_burn           # from initial state - rename to x_burn?
        A_burn = grain_state.A_burn           # from initial state
        r_grain_in = grain_state.r_grain_in

        max_iter = 1000
        tol = 1e-3
        for _ in range(max_iter):
            products = self.cea.solve_chamber(P_chamber)
            
            T_chamber = products.T_c
            gamma = products.gamma_c
            R = products.R_c
            c_star_theoretical = products.c_star

            m_dot_burn = self.propellant.rho_grain * A_burn * self.propellant.burn_rate(P_chamber)
            P_new = (m_dot_burn * c_star_theoretical) / self.nozzle_geometry.A_throat
            converged = abs(P_new - P_chamber) < tol * P_new
            P_chamber = P_new
            if converged:
                break

        r_dot_burn = self.propellant.burn_rate(P_chamber)
        r_burn = r_dot_burn * dt 
        r_grain_in += r_burn
        A_burn = self.grain_geometry.A_burn(r_grain_in)
        V_burned = self.grain_geometry.V_burned(r_grain_in)

        flow_state = FlowState(Pt = P_chamber, Tt = T_chamber, m_dot = m_dot_burn, P = P_chamber, T = T_chamber, gamma = gamma, R = R) #P or Pt
        grain_state = GrainState(r_burn = r_burn, r_grain_in = r_grain_in, A_burn = A_burn, V_burned = V_burned)
        
        return flow_state, grain_state