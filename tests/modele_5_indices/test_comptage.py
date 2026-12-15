"""Vérifie l'estimation par comptage et s'en sert pour juger Gibbs."""

from random import Random

import pytest

from prb.commun import erreur_type, estimer_par_comptage
from prb.modele_5_indices.comptage import CAS, population_complete
from prb.modele_5_indices.gibbs_simplified import gibbs
from prb.modele_5_indices.inference import probabilite_exacte


def test_comptage_a_la_main():
    pieces = [{"A": 1, "B": 1}, {"A": 1, "B": 0}, {"A": 0, "B": 1}, {"A": 1, "B": 1}]
    assert estimer_par_comptage({"B": 1}, {"A": 1}, pieces) == (2 / 3, 3)
    assert estimer_par_comptage({"A": 1}, {}, pieces) == (3 / 4, 4)
    assert estimer_par_comptage({"B": 1}, {"A": 2}, pieces) == (None, 0)


def test_erreur_type():
    assert erreur_type(0.5, 100) == pytest.approx(0.05)
    assert erreur_type(0.5, 0) == float("inf")


@pytest.fixture(scope="module")
def pieces():
    return population_complete(100_000, graine=11)


@pytest.mark.parametrize(("libelle", "requete", "observations"), CAS, ids=[c[0] for c in CAS])
def test_comptage_puis_gibbs_concordent(pieces, libelle, requete, observations):
    """Le comptage rejoint le calcul exact, puis Gibbs rejoint le comptage."""
    comptage, n = estimer_par_comptage(requete, observations, pieces)
    sigma = erreur_type(comptage, n)
    # 4 écarts-types : un faux échec est très improbable.
    assert comptage == pytest.approx(probabilite_exacte(requete, observations), abs=4 * sigma)
    estimation = gibbs(requete, observations, n_iterations=50_000, burn_in=1000, rng=Random(0))
    assert estimation == pytest.approx(comptage, abs=4 * sigma + 0.015)
