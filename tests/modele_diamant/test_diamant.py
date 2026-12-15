"""Vérifie le réseau en diamant : calcul exact, comptage et Gibbs."""

from random import Random

import pytest

from prb.commun import erreur_type, estimer_par_comptage
from prb.modele_diamant.diamant import CAS, generer_pieces, gibbs, probabilite_exacte, proba_jointe


def test_loi_jointe_somme_a_un():
    total = sum(proba_jointe(h, s, a, f) for h in (0, 1) for s in (0, 1) for a in (0, 1) for f in (0, 1))
    assert total == pytest.approx(1)


def test_lecture_directe_des_tables():
    assert probabilite_exacte({"H": 1}, {}) == pytest.approx(0.15)
    assert probabilite_exacte({"S": 1}, {"H": 1}) == pytest.approx(0.30)
    assert probabilite_exacte({"F": 1}, {"S": 1, "A": 0}) == pytest.approx(0.60)


def test_marginale_de_s_a_la_main():
    # P(S=1) = 0,15 × 0,30 + 0,85 × 0,05 = 0,0875
    assert probabilite_exacte({"S": 1}, {}) == pytest.approx(0.0875)


def test_s_et_a_independants_sachant_h():
    sans_s = probabilite_exacte({"A": 1}, {"H": 1})
    avec_s = probabilite_exacte({"A": 1}, {"H": 1, "S": 1})
    assert avec_s == pytest.approx(sans_s)


def test_configurations_remarquables():
    p = probabilite_exacte
    # Remonter de l'effet vers une cause.
    assert p({"A": 1}, {"F": 1}) > p({"A": 1}, {})
    # S explique déjà F : A baisse, mais l'humidité suggérée par S freine la baisse.
    assert p({"A": 1}, {"F": 1, "S": 1}) == pytest.approx(0.321, abs=1e-3)
    # H connu : le chemin par la cause commune est coupé, la baisse est bien plus forte.
    assert p({"A": 1}, {"F": 1, "H": 0}) == pytest.approx(0.326, abs=1e-3)
    assert p({"A": 1}, {"F": 1, "H": 0, "S": 1}) == pytest.approx(0.077, abs=1e-3)
    # Deux défauts concordants désignent leur cause commune.
    assert p({"H": 1}, {"S": 1, "A": 1}) == pytest.approx(0.894, abs=1e-3)


def test_entrees_invalides():
    with pytest.raises(ValueError):
        probabilite_exacte({"X": 1}, {})
    with pytest.raises(ValueError):
        probabilite_exacte({"S": 2}, {})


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
