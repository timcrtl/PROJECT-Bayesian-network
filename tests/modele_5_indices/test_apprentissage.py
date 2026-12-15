"""Vérifie le générateur de pièces et l'apprentissage des tables par comptage."""

import csv

import pytest

from prb.modele_5_indices.apprentissage import apprendre_tables, estimer_tables
from prb.modele_5_indices.piece_generator import P_INDICE, P_SOUS_EXTRUSION_A_PRIORI, generate_pieces


# --- Générateur -------------------------------------------------------------

def test_generateur_reproductible_et_bien_forme():
    a = list(generate_pieces(100, seed=3, missing_rate=0.3))
    assert a == list(generate_pieces(100, seed=3, missing_rate=0.3))
    assert a != list(generate_pieces(100, seed=4, missing_rate=0.3))
    for complete, observee in a:
        assert complete[0] == observee[0]                # même identifiant
        assert len(complete) == 7 and len(observee) == 6  # id, S, 5 indices / id, 5 indices
        assert all(v in (0, 1) for v in complete[1:])
        # Un indice observé est soit masqué, soit égal à la vraie valeur.
        assert all(o in ("", v) for o, v in zip(observee[1:], complete[2:]))


def test_masquage_n_altere_pas_la_population():
    """Le masquage a son propre générateur : les vraies valeurs ne dépendent pas du taux."""
    sans = [c for c, _ in generate_pieces(200, seed=1, missing_rate=0.0)]
    avec = [c for c, _ in generate_pieces(200, seed=1, missing_rate=0.5)]
    assert sans == avec


@pytest.mark.parametrize("taux", [0.0, 0.3, 1.0])
def test_taux_de_masquage(taux):
    observees = [o for _, o in generate_pieces(5000, seed=2, missing_rate=taux)]
    part = sum(v == "" for o in observees for v in o[1:]) / (5 * len(observees))
    assert part == pytest.approx(taux, abs=0.01)


def test_generateur_refuse_les_valeurs_invalides():
    with pytest.raises(ValueError):
        list(generate_pieces(-1))
    with pytest.raises(ValueError):
        list(generate_pieces(10, missing_rate=1.5))


def test_frequences_conformes_aux_tables():
    pieces = [c for c, _ in generate_pieces(50_000, seed=0)]
    defauts = [c for c in pieces if c[1] == 1]
    assert len(defauts) / len(pieces) == pytest.approx(P_SOUS_EXTRUSION_A_PRIORI, abs=0.005)
    for i, nom in enumerate(P_INDICE):
        part = sum(c[2 + i] for c in defauts) / len(defauts)
        assert part == pytest.approx(P_INDICE[nom][1], abs=0.03)


# --- Apprentissage ----------------------------------------------------------

def piece(s, **indices):
    return {"S": s, **{nom: indices.get(nom, 0) for nom in P_INDICE}}


def test_comptage_a_la_main():
    # 4 pièces : 1 défectueuse avec E=1, 3 bonnes dont une avec E=1.
    pieces = [piece(1, E=1), piece(0, E=1), piece(0), piece(0)]
    p_s, p_indice = estimer_tables(pieces, lissage=0)
    assert p_s == pytest.approx(1 / 4)
    assert p_indice["E"] == pytest.approx((1 / 3, 1.0))
    assert p_indice["M"] == pytest.approx((0.0, 0.0))


def test_lissage_de_laplace():
    pieces = [piece(1, E=1), piece(0, E=1), piece(0), piece(0)]
    p_s, p_indice = estimer_tables(pieces, lissage=1)
    assert p_s == pytest.approx((1 + 1) / (4 + 2))
    assert p_indice["E"] == pytest.approx(((1 + 1) / (3 + 2), (1 + 1) / (1 + 2)))
    # Aucune probabilité n'est 0 ou 1 : jamais de réponse « certaine ».
    assert all(0 < q < 1 for paire in p_indice.values() for q in paire)


def test_lissage_sur_population_vide():
    p_s, p_indice = estimer_tables([], lissage=1)
    assert p_s == 0.5 and all(paire == (0.5, 0.5) for paire in p_indice.values())


def test_apprentissage_retrouve_les_vraies_tables():
    pieces = [dict(zip(("S", *P_INDICE), c[1:])) for c, _ in generate_pieces(50_000, seed=8)]
    p_s, p_indice = estimer_tables(pieces)
    assert p_s == pytest.approx(P_SOUS_EXTRUSION_A_PRIORI, abs=0.005)
    for nom in P_INDICE:
        assert p_indice[nom] == pytest.approx(P_INDICE[nom], abs=0.03)


def test_apprendre_depuis_un_csv(tmp_path):
    chemin = tmp_path / "verite.csv"
    with chemin.open("w", encoding="utf-8", newline="") as f:
        ecrivain = csv.writer(f)
        ecrivain.writerow(("id_piece", "S", *P_INDICE))
        for complete, _ in generate_pieces(300, seed=5):
            ecrivain.writerow(complete)
    pieces = [dict(zip(("S", *P_INDICE), c[1:])) for c, _ in generate_pieces(300, seed=5)]
    assert apprendre_tables(str(chemin)) == estimer_tables(pieces)
