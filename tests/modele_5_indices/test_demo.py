"""Vérifie la démonstration de bout en bout."""

import pytest

from prb.modele_5_indices.decision import ACCEPTER, APPROFONDIR, ECARTER, bilan_production
from prb.modele_5_indices.demo import evaluer, executer_demo, population_controle


def test_masquage_retire_les_indices():
    pieces = population_controle(200, graine=1, taux_manquants=1.0)
    assert all(obs == {} for _, obs in pieces)
    pieces = population_controle(200, graine=1, taux_manquants=0.0)
    assert all(len(obs) == 5 for _, obs in pieces)


def test_cout_d_une_piece():
    # Sans indice, P(S=1) = 8 % : on approfondit, coût = 1 contrôle.
    assert evaluer([(0, {})])["cout_moyen"] == 1
    # Tous les indices présents : écartée ; si elle est bonne, coût = 5.
    tous = {nom: 1 for nom in "EMTDF"}
    assert evaluer([(0, tous)])["cout_moyen"] == 5
    assert evaluer([(1, tous)])["cout_moyen"] == 0
    # Aucun indice présent : acceptée ; si elle est défectueuse, coût = 20.
    aucun = {nom: 0 for nom in "EMTDF"}
    assert evaluer([(1, aucun)])["cout_moyen"] == 20


def test_demo_reproductible_et_complete():
    r1 = executer_demo(500, 2000, graine=7)
    r2 = executer_demo(500, 2000, graine=7)
    assert r1 == r2
    for cle in ("tables_apprises", "vraies_tables"):
        total = sum(a["bonnes"] + a["defectueuses"] for a in r1[cle]["actions"].values())
        assert total == 2000
        assert sum(a["defectueuses"] for a in r1[cle]["actions"].values()) == r1["n_defectueuses"]


def test_vraies_tables_proches_du_calcul_exact():
    """Sur une grande population, les parts observées rejoignent le bilan exact."""
    r = executer_demo(100, 50_000, graine=3)
    exact = bilan_production()
    for action in (ACCEPTER, APPROFONDIR, ECARTER):
        a = r["vraies_tables"]["actions"][action]
        part = (a["bonnes"] + a["defectueuses"]) / r["n_controle"]
        assert part == pytest.approx(exact[action]["part"], abs=0.01)


def test_apprentissage_proche_des_vraies_tables():
    """Avec 10 000 pièces d'apprentissage, le coût moyen reste proche de l'optimum."""
    r = executer_demo(10_000, 20_000, graine=5)
    assert r["tables_apprises"]["cout_moyen"] == pytest.approx(r["vraies_tables"]["cout_moyen"], abs=0.02)
