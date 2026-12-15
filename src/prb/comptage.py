"""Estimation par comptage dans une population générée : la vérification « à coup sûr ».

Idée (réunion du 14 décembre) : pour estimer P(requête | observations), on
génère une grande population avec le réseau, on garde les pièces qui
présentent exactement les observations, puis on compte la part de ces pièces
qui satisfait la requête. Aucune approximation de méthode : seul le hasard du
tirage joue, et il diminue quand la population grandit. C'est moins efficace
que Gibbs, car on jette toutes les pièces incompatibles avec les observations,
mais cela ne dépend que du générateur. On s'en sert donc pour juger Gibbs sur
des réseaux trop grands pour un calcul à la main.

`estimer_par_comptage` ne connaît pas le réseau : elle marche pour toute liste
de dictionnaires {variable: valeur}, donc aussi pour les structures suivantes.
"""
from math import sqrt
from random import Random
from .gibbs_simplified import gibbs
from .inference import probabilite_exacte
from .piece_generator import P_INDICE, generate_pieces

# Mêmes requêtes que l'étude de convergence de Gibbs.
CAS = [
    ("P(S=1 | E=1, M=1)", {"S": 1}, {"E": 1, "M": 1}),
    ("P(S=1 | aucune observation)", {"S": 1}, {}),
    ("P(S=1 | 5 indices observés)", {"S": 1}, {"E": 1, "M": 1, "T": 0, "D": 1, "F": 0}),
    ("P(T=1 | E=1, M=1)", {"T": 1}, {"E": 1, "M": 1}),
    ("P(S=1, T=1 | F=1)", {"S": 1, "T": 1}, {"F": 1}),
]


def estimer_par_comptage(
    requete: dict[str, int], observations: dict[str, int], pieces: list[dict[str, int]]
) -> tuple[float | None, int]:
    """Renvoie (estimation de P(requete | observations), nombre de pièces compatibles).

    L'estimation vaut None si aucune pièce ne présente les observations.
    """
    compatibles = [p for p in pieces if all(p[v] == x for v, x in observations.items())]
    if not compatibles:
        return None, 0
    favorables = sum(all(p[v] == x for v, x in requete.items()) for p in compatibles)
    return favorables / len(compatibles), len(compatibles)


def erreur_type(p: float, n: int) -> float:
    """Écart-type du hasard d'une proportion estimée sur n pièces : racine(p(1 − p) / n)."""
    return sqrt(p * (1 - p) / n) if n else float("inf")


def population_complete(taille: int, graine: int) -> list[dict[str, int]]:
    """Pièces complètes (S et les cinq indices) tirées avec le réseau de référence."""
    return [dict(zip(("S", *P_INDICE), c[1:])) for c, _ in generate_pieces(taille, graine)]


def comparer(taille: int = 200_000, graine: int = 0, n_gibbs: int = 50_000) -> list[dict]:
    """Pour chaque requête de CAS : calcul exact, comptage et Gibbs côte à côte."""
    pieces = population_complete(taille, graine)
    lignes = []
    for libelle, requete, observations in CAS:
        comptage, n = estimer_par_comptage(requete, observations, pieces)
        lignes.append({
            "libelle": libelle,
            "exact": probabilite_exacte(requete, observations),
            "comptage": comptage,
            "n_compatibles": n,
            "erreur_type": erreur_type(comptage, n) if comptage is not None else None,
            "gibbs": gibbs(requete, observations, n_iterations=n_gibbs, burn_in=1000, rng=Random(graine)),
        })
    return lignes


if __name__ == "__main__":
    TAILLE = 200_000
    print(f"Population générée : {TAILLE} pièces. Gibbs : 50 000 tours.\n")
    print(f"{'Requête':<30} {'exact':>7} {'comptage':>9} {'± (1 σ)':>8} {'pièces gardées':>15} {'Gibbs':>7}")
    for l in comparer(TAILLE):
        comptage = f"{l['comptage']:.2%}" if l["comptage"] is not None else "—"
        incertitude = f"{l['erreur_type']:.2%}" if l["erreur_type"] is not None else "—"
        print(f"{l['libelle']:<30} {l['exact']:7.2%} {comptage:>9} {incertitude:>8} "
              f"{l['n_compatibles']:>15} {l['gibbs']:7.2%}")
