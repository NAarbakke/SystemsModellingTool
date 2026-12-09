import numpy as np
from systems.missiles.SSC_X_9_SKYFALL.initial_conditions.initial_conditions import initial_conditions_3dof
from systems.missiles.SSC_X_9_SKYFALL.specifications.launch_booster_specifications import launch_booster_specifications
from systems.missiles.SSC_X_9_SKYFALL.specifications.side_booster_specifications import side_booster_specifications
from systems.missiles.SSC_X_9_SKYFALL.specifications.missile_specifications import missile_specifications


class SSC_X_9_SKYFALL:
    def __init__(self):
        #-----Stages-----
        self.launch_booster = LaunchBooster()
        self.side_boosters = [SideBooster(), ]
        self.sustainer = Sustainer()
        
        self.aerodynamic_model = 
     