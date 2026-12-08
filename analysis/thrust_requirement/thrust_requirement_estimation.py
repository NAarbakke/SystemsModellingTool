import numpy as np
from environment.constants import g_0
from systems.missiles.AS_23_KODIAK.parameter_estimations import L_D_max_vel
from systems.missiles.AS_23_KODIAK.specifications.specifications import m


# make generic, put specifics into system class


m_AS_23_KODIAK = m
m = np.arange(2000, 10001, 500)

L_D_max_vel_AS_23_KODIAK = L_D_max_vel

#L_D_cruise = np.arange(3, 13, 2)
L_D_cruise = [L_D_max_vel_AS_23_KODIAK, 6, 7, 8, 9, 10]

labels = []
labels.append(f"L/D = {L_D_max_vel_AS_23_KODIAK:.1f} (AS-23 @ Mach 0.79)")
for i in range(len(L_D_cruise) - 1):
    labels.append(f"L/D = {L_D_cruise[i + 1]:.1f}")


T_cruise_req = []

for i in range(len(L_D_cruise)):
    T_cruise_req_entry = (m * g_0) / L_D_cruise[i]
    T_cruise_req.append(T_cruise_req_entry)


# Thrust requirement [N] per mass, one column per L/D
print("Thrust requirement vs missile mass @ cruise velocity [N]")
print("  m [kg]  " + "  ".join(f"L/D={L_D:>5.1f}" for L_D in L_D_cruise))
for j, m_j in enumerate(m):
    print(f"  {m_j:6.0f}  " + "  ".join(f"{T[j]:9.0f}" for T in T_cruise_req))
