"""Vérifie la démonstration avec Gibbs et Gibbs sur des tables apprises."""

from random import Random

import pytest

from prb.modele_5_indices.decision import ACCEPTER, APPROFONDIR, ECARTER
from prb.modele_5_indices.demo import cout_piece, evaluer, population_controle
from prb.modele_5_indices.demo_gibbs import executer_demo_gibbs, juger_par_gibbs
from prb.modele_5_indices.gibbs_simplified import gibbs
from prb.modele_5_indices.inference import probabilite_exacte, p_sous_extrusion_sachant

# Tables volontairement différentes de celles du générateur.
P_S_AUTRE = 0.3
P_INDICE_AUTRE = {"E": (0.2, 0.6), "M": (0.1, 0.9), "T": (0.3, 0.5), "D": (0.25, 0.4), "F": (0.05, 0.7)}


@pytest.mark.parametrize("observations", [{}, {"E": 1}, {"E": 0, "M": 1, "F": 0}])
def test_gibbs_suit_les_tables_donnees(observations):
    exact = p_sous_extrusion_sachant(observations, P_S_AUTRE, P_INDICE_AUTRE)
    estimation = gibbs({"S": 1}, observations, 50_000, 1000, Random(0), P_S_AUTRE, P_INDICE_AUTRE)
    assert estimation == pytest.approx(exact, abs=0.015)
    # Sans tables, Gibbs garde celles du générateur.
    defaut = gibbs({"S": 1}, observations, 50_000, 1000, Random(0))
    assert defaut == pytest.approx(probabilite_exacte({"S": 1}, observations), abs=0.015)


def test_cout_piece():
    assert cout_piece(APPROFONDIR, 0) == cout_piece(APPROFONDIR, 1) == 1
    assert cout_piece(ACCEPTER, 1) == 20 and cout_piece(ACCEPTER, 0) == 0
    assert cout_piece(ECARTER, 0) == 5 and cout_piece(ECARTER, 1) == 0


def test_cout_exact_identique_a_la_demo():
    pieces = population_controle(300, graine=4, taux_manquants=0.2)
    r = juger_par_gibbs(pieces, P_S_AUTRE, P_INDICE_AUTRE, n_tours=100, graine=0)
    assert r["cout_moyen_exact"] == pytest.approx(evaluer(pieces, P_S_AUTRE, P_INDICE_AUTRE)["cout_moyen"])


def test_chaines_longues_rejoignent_le_calcul_exact():
    r = executer_demo_gibbs(500, 200, graine=1, longueurs=(50, 5000))
    courte, longue = r["resultats"]
    assert r["n_controle"] == 200
    assert longue["ecart_moyen"] < courte["ecart_moyen"]
    assert longue["ecart_max"] < 0.05
    assert longue["decisions_changees"] == sum(longue["changements"].values())


def test_reproductible():
    assert executer_demo_gibbs(200, 100, graine=3, longueurs=(100,))["resultats"][0]["changements"] == \
           executer_demo_gibbs(200, 100, graine=3, longueurs=(100,))["resultats"][0]["changements"]
