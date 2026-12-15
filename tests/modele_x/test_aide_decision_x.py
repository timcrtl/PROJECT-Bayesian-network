"""Vérifie les deux aides à la décision du X (comptage et Gibbs)."""

from functools import partial

import pytest

from prb.modele_5_indices.decision import ACCEPTER, APPROFONDIR, ECARTER
from prb.modele_x.aide_decision_commune import analyser, lire_observations, p_defaut, rapport
from prb.modele_x.aide_decision_comptage import apprendre_tables
from prb.modele_x.aide_decision_gibbs import proba_gibbs
from prb.modele_x.x import TABLES_REFERENCE, generer_pieces, probabilite_exacte

EXACT = probabilite_exacte  # tables de référence


def test_p_defaut_est_p():
    assert p_defaut(EXACT, {}) == pytest.approx(0.0949)
    assert p_defaut(EXACT, {"E": 1}) == pytest.approx(EXACT({"P": 1}, {"E": 1}))


def test_decisions_de_reference():
    assert analyser({}, EXACT)["action"] == APPROFONDIR          # 9,5 % sans mesure
    assert analyser({"M": 1}, EXACT)["action"] == APPROFONDIR    # alerte seule : 38,6 %
    assert analyser({"E": 1}, EXACT)["action"] == ECARTER        # essai anormal : 83,3 %
    assert analyser({"E": 0}, EXACT)["action"] == ACCEPTER       # essai normal : 0,5 %
    assert analyser({"M": 1, "E": 0}, EXACT)["action"] == ACCEPTER


def test_mesures_suggerees_sans_p():
    r = analyser({"M": 1}, EXACT)
    assert {m["variable"] for m in r["a_mesurer"]} == set("BVE")
    assert r["a_mesurer"][0]["variable"] == "E"  # l'essai tranche à coup sûr
    chances = [m["proba_changement"] for m in r["a_mesurer"]]
    assert chances == sorted(chances, reverse=True)
    assert set(r["detail"]) == set("BVE")
    assert analyser({v: 0 for v in "BVME"}, EXACT)["a_mesurer"] == []


def test_apprentissage_par_comptage_retrouve_les_tables():
    appris = apprendre_tables(list(generer_pieces(100_000, graine=5)))
    for nom in ("B", "V"):
        assert appris[nom] == pytest.approx(TABLES_REFERENCE[nom], abs=0.01)
    for cle, p in TABLES_REFERENCE["P"].items():
        assert appris["P"][cle] == pytest.approx(p, abs=0.05)  # (1, 1) : 500 pièces seulement
    for nom in ("M", "E"):
        for d in (0, 1):
            assert appris[nom][d] == pytest.approx(TABLES_REFERENCE[nom][d], abs=0.015)


def test_apprentissage_a_la_main():
    pieces = [{"B": 1, "V": 0, "P": 1, "M": 0, "E": 1}, {"B": 0, "V": 0, "P": 0, "M": 0, "E": 0}]
    t = apprendre_tables(pieces)  # lissage 1 : (compte + 1) / (effectif + 2)
    assert t["B"] == 0.5 and t["V"] == 0.25
    assert t["P"][(1, 0)] == 2 / 3 and t["P"][(0, 0)] == 1 / 3
    assert t["P"][(1, 1)] == 0.5  # cas jamais vu : 1/2 au lieu d'une division par zéro
    assert t["M"] == (1 / 3, 1 / 3) and t["E"] == (1 / 3, 2 / 3)
    with pytest.raises(ValueError):
        apprendre_tables(pieces, lissage=0)


def test_comptage_proche_de_l_exact():
    tables = apprendre_tables(list(generer_pieces(100_000, graine=5)))
    proba = partial(probabilite_exacte, tables=tables)
    for obs in ({}, {"M": 1}, {"E": 1}, {"E": 1, "V": 1}):
        assert p_defaut(proba, obs) == pytest.approx(p_defaut(EXACT, obs), abs=0.02)


@pytest.mark.parametrize("obs", [{}, {"M": 1}, {"E": 1}, {"M": 1, "V": 1}])
def test_gibbs_proche_de_l_exact(obs):
    assert p_defaut(proba_gibbs(20_000), obs) == pytest.approx(p_defaut(EXACT, obs), abs=0.02)


def test_gibbs_reproductible_et_meme_decision():
    proba = proba_gibbs(5_000, graine=3)
    assert analyser({"M": 1}, proba)["p"] == analyser({"M": 1}, proba)["p"]
    assert analyser({"M": 1}, proba)["action"] == analyser({"M": 1}, EXACT)["action"]
    with pytest.raises(ValueError):
        proba_gibbs(5)


def test_lire_observations():
    assert lire_observations("m=1, E=0") == {"M": 1, "E": 0}
    assert lire_observations("") == {}
    for faux in ("P=1", "H=1", "E=2", "E"):  # P est le défaut cherché, pas une mesure
        with pytest.raises(ValueError):
            lire_observations(faux)


def test_rapport_lisible():
    texte = rapport({"M": 1}, analyser({"M": 1}, EXACT))
    assert "Probabilité de défaut" in texte and "B · Bobine de filament défectueuse" in texte
