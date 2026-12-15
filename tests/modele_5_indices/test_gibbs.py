"""Vérifie que Gibbs et le calcul exact générique concordent."""

from itertools import product
from random import Random

import pytest

from prb.modele_5_indices.gibbs_simplified import gibbs
from prb.modele_5_indices.inference import p_sous_extrusion_sachant, probabilite_exacte
from prb.modele_5_indices.piece_generator import P_INDICE


def test_probabilite_exacte_concorde_avec_bayes_pour_s():
    for etats in product((0, 1, None), repeat=len(P_INDICE)):
        obs = {i: v for i, v in zip(P_INDICE, etats) if v is not None}
        assert probabilite_exacte({"S": 1}, obs) == pytest.approx(p_sous_extrusion_sachant(obs), abs=1e-12)


def test_probabilite_exacte_retrouve_les_tables():
    assert probabilite_exacte({"F": 1}, {"S": 1}) == pytest.approx(0.70)
    assert probabilite_exacte({"T": 1}, {"S": 0}) == pytest.approx(0.12)


@pytest.mark.parametrize(
    ("requete", "observations"),
    [
        ({"S": 1}, {}),
        ({"S": 1}, {"E": 1, "M": 1}),
        ({"S": 1}, {"E": 1, "M": 1, "T": 1, "D": 1, "F": 1}),
        ({"T": 1}, {"E": 1, "M": 1}),
        ({"F": 1}, {"S": 1}),
        ({"S": 1, "T": 1}, {"F": 1}),
        ({"D": 0}, {}),
    ],
)
def test_gibbs_proche_du_calcul_exact(requete, observations):
    estimation = gibbs(requete, observations, n_iterations=50000, burn_in=1000, rng=Random(0))
    # Tolérance de 1,5 point : l'écart-type Monte-Carlo est d'environ 0,2 à 0,3 point ici.
    assert estimation == pytest.approx(probabilite_exacte(requete, observations), abs=0.015)
