"""Vérifie le programme d'aide à la décision."""

import pytest

from prb.modele_5_indices.aide_decision import analyser, facteur, lire_indices, rapport
from prb.modele_5_indices.decision import ACCEPTER, APPROFONDIR, ECARTER


def test_valeurs_de_reference():
    # Valeurs de IMPRESSION_3D.md : E seul 44,9 %, E et M 86,7 %.
    assert analyser({"E": 1})["p"] == pytest.approx(0.449, abs=0.001)
    assert analyser({"E": 1, "M": 1})["p"] == pytest.approx(0.867, abs=0.001)
    assert analyser({})["action"] == APPROFONDIR          # 8 % sans mesure
    assert analyser({"E": 1, "M": 1})["action"] == ECARTER
    assert analyser({n: 0 for n in "EMTDF"})["action"] == ACCEPTER


def test_facteur():
    assert facteur("E", 1, {"E": (0.08, 0.75)}) == pytest.approx(0.75 / 0.08)
    assert facteur("E", 0, {"E": (0.08, 0.75)}) == pytest.approx(0.25 / 0.92)


def test_mesures_suggerees():
    r = analyser({"E": 1})
    assert {m["indice"] for m in r["a_mesurer"]} == set("MTDF")
    chances = [m["proba_changement"] for m in r["a_mesurer"]]
    assert chances == sorted(chances, reverse=True)
    m = r["a_mesurer"][0]
    assert m["indice"] == "M" and m["action_oui"] == ECARTER
    assert m["p_oui"] == pytest.approx(analyser({"E": 1, "M": 1})["p"])
    # Tous les indices mesurés : plus rien à suggérer.
    assert analyser({n: 1 for n in "EMTDF"})["a_mesurer"] == []


def test_lire_indices():
    assert lire_indices("E=1, m=0") == {"E": 1, "M": 0}
    assert lire_indices("") == {}
    for faux in ("X=1", "E=2", "E"):
        with pytest.raises(ValueError):
            lire_indices(faux)


def test_rapport_lisible():
    texte = rapport({"E": 1}, analyser({"E": 1}))
    assert "44.9%" in texte and "APPROFONDIR" in texte and "M · Masse" in texte
