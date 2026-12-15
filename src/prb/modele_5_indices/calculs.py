"""Calculs à la main sur le modèle à cinq indices, formule par formule.

Chaque probabilité est écrite avec la règle de Bayes et l'indépendance des
indices sachant S, sans boucle ni fonction générique. Les tables viennent du
générateur. `tests/modele_5_indices/test_calculs.py` compare chaque valeur au calcul exact
par énumération (`inference.probabilite_exacte`).
"""
from .piece_generator import P_INDICE, P_SOUS_EXTRUSION_A_PRIORI

p_s = P_SOUS_EXTRUSION_A_PRIORI
p_non_s = 1 - p_s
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


if __name__ == "__main__":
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
