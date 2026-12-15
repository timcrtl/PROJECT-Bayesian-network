"""Vérifie le réseau en X : calcul exact, comptage et Gibbs."""

from itertools import product
from random import Random

import pytest

from prb.commun import erreur_type, estimer_par_comptage
from prb.modele_x.x import CAS, generer_pieces, gibbs, probabilite_exacte, proba_jointe


def test_loi_jointe_somme_a_un():
    assert sum(proba_jointe(*valeurs) for valeurs in product((0, 1), repeat=5)) == pytest.approx(1)


def test_lecture_directe_des_tables():
    assert probabilite_exacte({"B": 1}, {}) == pytest.approx(0.05)
    assert probabilite_exacte({"P": 1}, {"B": 0, "V": 1}) == pytest.approx(0.40)
    assert probabilite_exacte({"E": 1}, {"P": 1}) == pytest.approx(0.95)


def test_marginale_de_p_a_la_main():
    # P(P=1) = 0,95·0,90·0,03 + 0,95·0,10·0,40 + 0,05·0,90·0,60 + 0,05·0,10·0,85 = 0,0949
    assert probabilite_exacte({"P": 1}, {}) == pytest.approx(0.0949)


def test_essai_a_la_main():
    # Bayes sur P seul : 0,0949 × 0,95 / (0,0949 × 0,95 + 0,9051 × 0,02)
    attendu = 0.0949 * 0.95 / (0.0949 * 0.95 + 0.9051 * 0.02)
    assert probabilite_exacte({"P": 1}, {"E": 1}) == pytest.approx(attendu)


def test_causes_independantes_tant_que_rien_n_est_observe():
    assert probabilite_exacte({"B": 1}, {"V": 1}) == pytest.approx(0.05)


def test_le_defaut_fait_ecran():
    # P connu : les détecteurs n'apprennent plus rien sur les causes, ni l'un sur l'autre.
    p = probabilite_exacte
    assert p({"B": 1}, {"P": 1, "E": 1}) == pytest.approx(p({"B": 1}, {"P": 1}))
    assert p({"V": 1}, {"P": 0, "M": 1}) == pytest.approx(p({"V": 1}, {"P": 0}))
    assert p({"M": 1}, {"P": 1, "E": 1}) == pytest.approx(0.60)


def test_configurations_remarquables():
    p = probabilite_exacte
    # Le détecteur fiable pèse bien plus que le peu fiable.
    assert p({"P": 1}, {"M": 1}) == pytest.approx(0.386, abs=1e-3)
    assert p({"P": 1}, {"E": 1}) == pytest.approx(0.833, abs=1e-3)
    # Détecteurs en désaccord : l'essai l'emporte. D'accord : quasi-certitude.
    assert p({"P": 1}, {"M": 1, "E": 0}) == pytest.approx(0.031, abs=1e-3)
    assert p({"P": 1}, {"M": 1, "E": 1}) == pytest.approx(0.968, abs=1e-3)
    # Explication concurrente : les vibrations expliquent le défaut, la bobine est innocentée.
    assert p({"B": 1}, {"E": 1}) == pytest.approx(0.278, abs=1e-3)
    assert p({"B": 1}, {"E": 1, "V": 1}) == pytest.approx(0.098, abs=1e-3)
    assert p({"B": 1}, {"E": 1, "V": 0}) == pytest.approx(0.388, abs=1e-3)


def test_entrees_invalides():
    with pytest.raises(ValueError):
        probabilite_exacte({"S": 1}, {})
    with pytest.raises(ValueError):
        probabilite_exacte({"P": 2}, {})


@pytest.fixture(scope="module")
def pieces():
    return list(generer_pieces(100_000, graine=11))


@pytest.mark.parametrize(("libelle", "requete", "observations"), CAS, ids=[c[0] for c in CAS])
def test_comptage_puis_gibbs_concordent(pieces, libelle, requete, observations):
    comptage, n = estimer_par_comptage(requete, observations, pieces)
    sigma = erreur_type(comptage, n)
    assert comptage == pytest.approx(probabilite_exacte(requete, observations), abs=4 * sigma)
    estimation = gibbs(requete, observations, n_iterations=50_000, burn_in=1000, rng=Random(0))
    assert estimation == pytest.approx(comptage, abs=4 * sigma + 0.015)
