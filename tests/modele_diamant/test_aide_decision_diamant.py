"""Vérifie les deux aides à la décision du diamant (comptage et Gibbs)."""

from functools import partial

import pytest

from prb.modele_5_indices.decision import ACCEPTER, APPROFONDIR, ECARTER
from prb.modele_diamant.aide_decision_commune import analyser, lire_observations, p_defaut, rapport
from prb.modele_diamant.aide_decision_comptage import apprendre_tables
from prb.modele_diamant.aide_decision_gibbs import proba_gibbs
from prb.modele_diamant.diamant import TABLES_REFERENCE, generer_pieces, probabilite_exacte

EXACT = probabilite_exacte  # tables de référence


def test_p_defaut_a_la_main():
    # H=1 : 1 − 0,70 × 0,60 = 0,58 ; H=0 : 1 − 0,95² = 0,0975.
    assert p_defaut(EXACT, {}) == pytest.approx(0.15 * 0.58 + 0.85 * 0.0975)
    assert p_defaut(EXACT, {"S": 1}) == 1
    assert p_defaut(EXACT, {"S": 0, "A": 0, "F": 1}) == 0


def test_decisions_de_reference():
    assert analyser({}, EXACT)["action"] == APPROFONDIR          # 17 % sans mesure
    assert analyser({"S": 1}, EXACT)["action"] == ECARTER
    assert analyser({"H": 0, "F": 0}, EXACT)["action"] == ACCEPTER


def test_mesures_suggerees():
    r = analyser({"F": 1}, EXACT)
    assert {m["variable"] for m in r["a_mesurer"]} == set("HSA")
    chances = [m["proba_changement"] for m in r["a_mesurer"]]
    assert chances == sorted(chances, reverse=True)
    assert set(r["detail"]) == set("HSA")
    assert analyser({v: 0 for v in "HSAF"}, EXACT)["a_mesurer"] == []


def test_apprentissage_par_comptage_retrouve_les_tables():
    appris = apprendre_tables(list(generer_pieces(100_000, graine=5)))
    assert appris["H"] == pytest.approx(TABLES_REFERENCE["H"], abs=0.01)
    for nom in ("S", "A"):
        for h in (0, 1):
            assert appris[nom][h] == pytest.approx(TABLES_REFERENCE[nom][h], abs=0.015)
    for cle, p in TABLES_REFERENCE["F"].items():
        assert appris["F"][cle] == pytest.approx(p, abs=0.03)  # (1, 1) est rare


def test_apprentissage_a_la_main():
    pieces = [{"H": 1, "S": 1, "A": 0, "F": 1}, {"H": 0, "S": 0, "A": 0, "F": 0}]
    t = apprendre_tables(pieces)  # lissage 1 : (compte + 1) / (effectif + 2)
    assert t["H"] == 0.5
    assert t["S"] == (1 / 3, 2 / 3) and t["A"] == (1 / 3, 1 / 3)
    assert t["F"][(1, 0)] == 2 / 3 and t["F"][(0, 0)] == 1 / 3
    assert t["F"][(1, 1)] == 0.5  # cas jamais vu : 1/2 au lieu d'une division par zéro
    with pytest.raises(ValueError):
        apprendre_tables(pieces, lissage=0)


def test_comptage_proche_de_l_exact():
    tables = apprendre_tables(list(generer_pieces(100_000, graine=5)))
    proba = partial(probabilite_exacte, tables=tables)
    for obs in ({}, {"F": 1}, {"F": 1, "H": 0}, {"H": 1}):
        assert p_defaut(proba, obs) == pytest.approx(p_defaut(EXACT, obs), abs=0.02)


@pytest.mark.parametrize("obs", [{}, {"F": 1}, {"F": 1, "H": 0}, {"H": 1, "F": 0}])
def test_gibbs_proche_de_l_exact(obs):
    assert p_defaut(proba_gibbs(20_000), obs) == pytest.approx(p_defaut(EXACT, obs), abs=0.02)


def test_gibbs_reproductible_et_meme_decision():
    proba = proba_gibbs(5_000, graine=3)
    assert analyser({"F": 1}, proba)["p"] == analyser({"F": 1}, proba)["p"]
    assert analyser({"F": 1}, proba)["action"] == analyser({"F": 1}, EXACT)["action"]
    with pytest.raises(ValueError):
        proba_gibbs(5)


def test_lire_observations():
    assert lire_observations("h=0, F=1") == {"H": 0, "F": 1}
    assert lire_observations("") == {}
    for faux in ("E=1", "F=2", "F"):
        with pytest.raises(ValueError):
            lire_observations(faux)


def test_rapport_lisible():
    texte = rapport({"F": 1}, analyser({"F": 1}, EXACT))
    assert "Probabilité de défaut" in texte and "H · Filament humide" in texte
