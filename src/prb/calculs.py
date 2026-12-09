p_s = 0.08
p_non_s = 1 - p_s
P_INDICE = {
    "E": (0.08, 0.75), # P(E∣S=0) = 0.08, P(E∣S=1) = 0.75 
    "M": (0.10, 0.80), # P(M∣S=0) = 0.10, P(M∣S=1) = 0.80
    "T": (0.12, 0.65), # P(T∣S=0) = 0.12, P(T∣S=1) = 0.65
    "D": (0.15, 0.55), # P(D∣S=0) = 0.15, P(D∣S=1) = 0.55
    "F": (0.12, 0.70), # P(F∣S=0) = 0.12, P(F∣S=1) = 0.70
}
p_s_sachant_e_m = (p_s * P_INDICE["E"][1] * P_INDICE["M"][1]) / (p_s * P_INDICE["E"][1] * P_INDICE["M"][1] + p_non_s * P_INDICE["E"][0] * P_INDICE["M"][0])
p_s_e_m_t_d_f = p_s * P_INDICE["E"][1] * P_INDICE["M"][1] * P_INDICE["T"][1] * P_INDICE["D"][1] * P_INDICE["F"][1]
p_non_s_e_m_t_d_f = p_non_s * P_INDICE["E"][0] * P_INDICE["M"][0] * P_INDICE["T"][0] * P_INDICE["D"][0] * P_INDICE["F"][0]
p_s_sachant_e_m_t_d_f = p_s_e_m_t_d_f / (p_s_e_m_t_d_f + p_non_s_e_m_t_d_f)

p_s_non_e_m_t_d_f = p_s * (1 - P_INDICE["E"][1]) * (1 - P_INDICE["M"][1]) * (1 - P_INDICE["T"][1]) * (1 - P_INDICE["D"][1]) * (1 - P_INDICE["F"][1])
p_non_s_non_e_m_t_d_f = p_non_s * (1 - P_INDICE["E"][0]) * (1 - P_INDICE["M"][0]) * (1 - P_INDICE["T"][0]) * (1 - P_INDICE["D"][0]) * (1 - P_INDICE["F"][0])
p_s_sachant_non_e_m_t_d_f = p_s_non_e_m_t_d_f / (p_s_non_e_m_t_d_f + p_non_s_non_e_m_t_d_f)

p_e = p_s * P_INDICE["E"][1] + p_non_s * P_INDICE["E"][0]
p_m = p_s * P_INDICE["M"][1] + p_non_s * P_INDICE["M"][0]
p_t = p_s * P_INDICE["T"][1] + p_non_s * P_INDICE["T"][0]
p_d = p_s * P_INDICE["D"][1] + p_non_s * P_INDICE["D"][0]
p_f = p_s * P_INDICE["F"][1] + p_non_s * P_INDICE["F"][0]

p_t_sachant_e_m = p_s_sachant_e_m * P_INDICE["T"][1] + (1 - p_s_sachant_e_m) * P_INDICE["T"][0]

p_s_sachant_f = (p_s * P_INDICE["F"][1]) / (p_s * P_INDICE["F"][1] + p_non_s * P_INDICE["F"][0])
p_s_t_sachant_f = p_s_sachant_f * P_INDICE["T"][1]
#print(P_INDICE["E"][1])
#print(P_INDICE["M"][1])
#print(P_INDICE["T"][1])
#print(P_INDICE["D"][1])
#print(P_INDICE["F"][1])
print(f"P(S=1, E=1, M=1, T=1, D=1, F=1) = {p_s_e_m_t_d_f:.5%}")
print(f"P(S=0, E=1, M=1, T=1, D=1, F=1) = {p_non_s_e_m_t_d_f:.5%}")
print(f"P(S∣E,M,T,D,F) = {p_s_sachant_e_m_t_d_f:.5%}")
print(f"P(S∣¬E,¬M,¬T,¬D,¬F) = {p_s_sachant_non_e_m_t_d_f:.5%}")
print(f"P(E) = {p_e:.5%}")
print(f"P(M) = {p_m:.5%}")
print(f"P(T) = {p_t:.5%}")
print(f"P(D) = {p_d:.5%}")
print(f"P(F) = {p_f:.5%}")
print(f"P(T∣E,M) = {p_t_sachant_e_m:.5%}")
print(f"P(S∣F) = {p_s_sachant_f:.5%}")
print(f"P(T,S∣F) = {p_s_t_sachant_f:.5%}")
