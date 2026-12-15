"""Vérifie la règle de décision à deux seuils."""

import pytest

from prb.modele_5_indices.decision import (
    ACCEPTER, APPROFONDIR, ECARTER, SEUIL_BAS, SEUIL_HAUT,
    bilan_production, decider, decider_piece, seuils_depuis_couts,
)


def test_seuils_par_defaut():
    assert (SEUIL_BAS, SEUIL_HAUT) == pytest.approx((0.05, 0.80))


@pytest.mark.parametrize(
    ("p", "attendu"),
    [(0.0, ACCEPTER), (0.049, ACCEPTER),
     (0.05, APPROFONDIR), (0.5, APPROFONDIR), (0.799, APPROFONDIR),
     (0.80, ECARTER), (1.0, ECARTER)],
)
def test_bornes(p, attendu):
    # Seuil bas inclus dans « approfondir », seuil haut inclus dans « écarter » (src/prb/modele_5_indices/README.md).
    assert decider(p, 0.05, 0.80) == attendu


@pytest.mark.parametrize("p", [-0.01, 1.01])
def test_probabilite_invalide(p):
    with pytest.raises(ValueError):
        decider(p)


@pytest.mark.parametrize(("bas", "haut"), [(0.5, 0.5), (0.6, 0.4), (-0.1, 0.5), (0.1, 1.2)])
def test_seuils_invalides(bas, haut):
    with pytest.raises(ValueError):
        decider(0.3, bas, haut)


def test_seuils_minimisent_le_cout_moyen():
    controle, bonne, defectueuse = 1, 5, 20
    bas, haut = seuils_depuis_couts(controle, bonne, defectueuse)
    for i in range(1001):
        p = i / 1000
        couts = {ACCEPTER: p * defectueuse, APPROFONDIR: controle, ECARTER: (1 - p) * bonne}
        assert couts[decider(p, bas, haut)] == pytest.approx(min(couts.values()))


def test_controle_trop_couteux_refuse():
    with pytest.raises(ValueError, match="trop coûteux"):
        seuils_depuis_couts(cout_controle=4, cout_bonne_ecartee=5, cout_defectueuse_acceptee=5)


def test_decider_piece_utilise_l_inference():
    p, action = decider_piece({"E": 1, "M": 1})
    assert p == pytest.approx(0.867, abs=5e-4)
    assert action == ECARTER


def test_bilan_production_couvre_toute_la_production():
    bilan = bilan_production()
    assert sum(b["part"] for b in bilan.values()) == pytest.approx(1)
    assert sum(b["defectueuses"] for b in bilan.values()) == pytest.approx(0.08)
