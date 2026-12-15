"""Vérifie l'inférence exacte de la sous-extrusion."""

from itertools import product

import pytest

from prb.modele_5_indices.inference import p_sous_extrusion_sachant
from prb.modele_5_indices.piece_generator import P_INDICE, P_SOUS_EXTRUSION_A_PRIORI


def par_enumeration(observations, p_s=P_SOUS_EXTRUSION_A_PRIORI, p_indice=P_INDICE):
    indices = list(p_indice)
    numerateur = denominateur = 0.0
    for s, *valeurs in product((0, 1), repeat=1 + len(indices)):
        config = dict(zip(indices, valeurs))
        if any(config[i] != v for i, v in observations.items()):
            continue
        p = p_s if s else 1 - p_s
        for i, x in config.items():
            q = p_indice[i][s]
            p *= q if x else 1 - q
        denominateur += p
        numerateur += p * s
    return numerateur / denominateur


@pytest.mark.parametrize(
    ("observations", "attendu"),
    [  # valeurs de src/prb/modele_5_indices/CPT.md, arrondies à 0,1 point
        ({"E": 1}, 0.449),
        ({"E": 1, "M": 1}, 0.867),
        ({"E": 0, "M": 1}, 0.159),
        ({"E": 1, "M": 1, "T": 1}, 0.972),
    ],
)
def test_references_cpt(observations, attendu):
    assert p_sous_extrusion_sachant(observations) == pytest.approx(attendu, abs=5e-4)


def test_sans_observation_donne_la_probabilite_initiale():
    assert p_sous_extrusion_sachant({}) == pytest.approx(P_SOUS_EXTRUSION_A_PRIORI)


def test_accord_avec_enumeration_sur_toutes_les_observations_possibles():
    # Chaque indice vaut 0, 1 ou est inconnu : 3^5 = 243 cas.
    for etats in product((0, 1, None), repeat=len(P_INDICE)):
        obs = {i: v for i, v in zip(P_INDICE, etats) if v is not None}
        assert p_sous_extrusion_sachant(obs) == pytest.approx(par_enumeration(obs), abs=1e-12)


def test_tables_passees_en_parametre():
    tables = {"E": (0.2, 0.6)}
    attendu = 0.5 * 0.6 / (0.5 * 0.6 + 0.5 * 0.2)
    assert p_sous_extrusion_sachant({"E": 1}, p_s=0.5, p_indice=tables) == pytest.approx(attendu)


@pytest.mark.parametrize(
    "observations", [{"E": 2}, {"E": -1}, {"X": 1}]
)
def test_entrees_invalides(observations):
    with pytest.raises(ValueError):
        p_sous_extrusion_sachant(observations)


def test_observations_impossibles_signalees():
    with pytest.raises(ValueError, match="impossibles"):
        p_sous_extrusion_sachant({"E": 1}, p_s=0.5, p_indice={"E": (0.0, 0.0)})
