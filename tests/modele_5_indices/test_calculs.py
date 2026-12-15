"""Vérifie les calculs à la main de calculs.py contre l'énumération de la loi jointe."""

import pytest

from prb.modele_5_indices import calculs
from prb.modele_5_indices.inference import probabilite_exacte

TOUS_OUI = {n: 1 for n in "EMTDF"}
TOUS_NON = {n: 0 for n in "EMTDF"}


@pytest.mark.parametrize(
    ("valeur", "requete", "observations"),
    [
        ("p_s_sachant_e_m", {"S": 1}, {"E": 1, "M": 1}),
        ("p_s_sachant_e_m_t_d_f", {"S": 1}, TOUS_OUI),
        ("p_s_sachant_non_e_m_t_d_f", {"S": 1}, TOUS_NON),
        ("p_e", {"E": 1}, {}),
        ("p_m", {"M": 1}, {}),
        ("p_t", {"T": 1}, {}),
        ("p_d", {"D": 1}, {}),
        ("p_f", {"F": 1}, {}),
        ("p_t_sachant_e_m", {"T": 1}, {"E": 1, "M": 1}),
        ("p_s_sachant_f", {"S": 1}, {"F": 1}),
        ("p_s_t_sachant_f", {"S": 1, "T": 1}, {"F": 1}),
        ("p_s_e_m_t_d_f", {"S": 1, **TOUS_OUI}, {}),
        ("p_non_s_e_m_t_d_f", {"S": 0, **TOUS_OUI}, {}),
    ],
)
def test_calcul_a_la_main(valeur, requete, observations):
    assert getattr(calculs, valeur) == pytest.approx(probabilite_exacte(requete, observations), abs=1e-12)
