"""Outils communs à tous les modèles : estimation par comptage dans une population.

Ces fonctions ne connaissent aucun réseau : elles marchent pour toute liste de
dictionnaires {variable: valeur}. Elles servent d'arbitre pour juger Gibbs sur
le modèle à cinq indices, le diamant et le X.
"""
from math import sqrt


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
