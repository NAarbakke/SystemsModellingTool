from dataclasses import dataclass

@dataclass
class CombustionChamberState:
    P_chamber: float = 5e6      # Chmaber pressure [MPa] - 5 MPa initial guess
    r_burn: float = 0           # Burn radius [m]
    
    A_burn: float || None 
    T_chamber: float || None
    m_dot: float
    #V_burned?
    #gamma?
    #R?

