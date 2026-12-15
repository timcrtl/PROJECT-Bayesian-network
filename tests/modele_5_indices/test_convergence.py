"""Vérifie les deux scripts d'étude de convergence de Gibbs.

Les tests utilisent des chaînes courtes et peu de graines pour rester rapides :
ils contrôlent la mécanique des scripts, pas la précision de Gibbs
(celle-ci est vérifiée dans test_gibbs.py).
"""

from random import Random

import pytest

from prb.modele_5_indices import convergence_gibbs as simple
from prb.modele_5_indices import convergence_gibbs_general as general
from prb.modele_5_indices.gibbs_simplified import gibbs
from prb.modele_5_indices.inference import probabilite_exacte


# --- convergence_gibbs.py (version pas à pas, une seule requête) ---

def test_une_estimation_par_graine_et_reproductible():
    graines = [0, 1, 2, 3]
    premiere = simple.estimations(n_iterations=500, graines=graines, burn_in=50)
    seconde = simple.estimations(n_iterations=500, graines=graines, burn_in=50)
    assert len(premiere) == len(graines)
    assert premiere == seconde  # mêmes graines => mêmes résultats
    assert all(0 <= e <= 1 for e in premiere)


def test_chaque_estimation_est_une_chaine_gibbs_de_sa_graine():
    graines = [7, 42]
    liste = simple.estimations(n_iterations=500, graines=graines, burn_in=50)
    for graine, e in zip(graines, liste):
        attendu = gibbs(simple.REQUETE, simple.OBSERVATIONS, 500, 50, Random(graine))
        assert e == attendu


def test_graines_differentes_donnent_des_chaines_differentes():
    liste = simple.estimations(n_iterations=500, graines=list(range(10)), burn_in=50)
    assert len(set(liste)) > 1


# --- convergence_gibbs_general.py (plusieurs requêtes, graphiques) ---

def test_version_generale_identique_a_la_version_simple():
    graines = [0, 1, 2]
    assert general.estimations(simple.REQUETE, simple.OBSERVATIONS, 500, graines, 50) == \
        simple.estimations(n_iterations=500, graines=graines, burn_in=50)


@pytest.fixture
def etude_rapide(monkeypatch):
    """Réduit les longueurs et le nombre de graines pour que l'étude tourne en ~1 s."""
    monkeypatch.setattr(general, "LONGUEURS", [200, 2_000, 20_000])
    monkeypatch.setattr(general, "GRAINES", list(range(20)))
    monkeypatch.setattr(general, "BURN_IN", 50)


@pytest.mark.parametrize(("libelle", "requete", "observations"), general.CAS)
def test_etudier_structure_et_calculs(etude_rapide, libelle, requete, observations):
    exact, lignes = general.etudier(requete, observations)
    assert exact == pytest.approx(probabilite_exacte(requete, observations))
    assert [l[0] for l in lignes] == general.LONGUEURS  # une ligne par longueur
    for n, moyenne, ecart, produit in lignes:
        assert 0 <= moyenne <= 1
        assert ecart >= 0
        assert produit == pytest.approx(ecart * (n - general.BURN_IN) ** 0.5)
    # Chaîne 100 fois plus longue => écart nettement plus petit (≈ 10 fois en théorie).
    assert lignes[-1][2] < lignes[0][2] / 3


def test_tracer_enregistre_les_deux_figures(etude_rapide, monkeypatch, tmp_path):
    monkeypatch.setattr(general, "DOSSIER_FIGURES", tmp_path)
    resultats = {libelle: general.etudier(r, o) for libelle, r, o in general.CAS[:2]}
    general.tracer(resultats)
    for nom in ("convergence_gibbs_ecart.png", "convergence_gibbs_constante.png"):
        fichier = tmp_path / nom
        assert fichier.exists() and fichier.stat().st_size > 0
