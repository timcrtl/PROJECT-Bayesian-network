"""Réseau en X : deux causes, un défaut, deux détecteurs.

Structure (B → P ← V, P → M, P → E) :

    B · Bobine de filament défectueuse
    V · Vibrations de la structure
    P · Pièce défectueuse                        (fille de B et de V)
    M · Alerte de la machine, peu fiable         (fille de P)
    E · Essai de déformation sous charge, fiable (fils de P)

Exemple proposé par l'encadrant, adapté du cambriolage ou séisme → alarme →
deux voisins de Stanford. Le X combine un V en haut (deux causes d'un même
défaut) et un V inversé en bas (deux indices du même défaut), reliés par le
seul nœud P. Les probabilités sont fictives (README.md de ce dossier).

Le module contient tout le nécessaire pour ce réseau : générateur de pièces,
loi jointe et calcul exact, échantillonnage de Gibbs. Le comptage réutilise
`estimer_par_comptage`, qui ne dépend d'aucun réseau.
"""
from collections.abc import Iterator
from itertools import product
from random import Random

from ..commun import erreur_type, estimer_par_comptage

VARIABLES = ("B", "V", "P", "M", "E")  # ordre topologique : parents avant enfants

P_BOBINE = 0.05                      # P(B=1)
P_VIBRATIONS = 0.10                  # P(V=1)
P_P_SACHANT_B_V = {                  # P(P=1 | B=b, V=v), clé (b, v)
    (0, 0): 0.03,
    (1, 0): 0.60,
    (0, 1): 0.40,
    (1, 1): 0.85,
}
P_M_SACHANT_P = (0.10, 0.60)         # (P(M=1 | P=0), P(M=1 | P=1)) : peu fiable
P_E_SACHANT_P = (0.02, 0.95)         # (P(E=1 | P=0), P(E=1 | P=1)) : fiable

# Les cinq tables réunies : c'est le format attendu par les fonctions qui
# acceptent d'autres tables (par exemple apprises par comptage).
TABLES_REFERENCE = {
    "B": P_BOBINE,
    "V": P_VIBRATIONS,
    "P": P_P_SACHANT_B_V,
    "M": P_M_SACHANT_P,
    "E": P_E_SACHANT_P,
}

# Configurations remarquables : (libellé, requête, observations).
# Elles vont par paires : on ajoute une observation et on regarde ce qui bouge.
CAS = [
    ("P(P=1 | rien)", {"P": 1}, {}),
    ("P(P=1 | M=1)", {"P": 1}, {"M": 1}),
    ("P(P=1 | E=1)", {"P": 1}, {"E": 1}),
    ("P(P=1 | M=1, E=0)", {"P": 1}, {"M": 1, "E": 0}),
    ("P(P=1 | M=1, E=1)", {"P": 1}, {"M": 1, "E": 1}),
    ("P(B=1 | E=1)", {"B": 1}, {"E": 1}),
    ("P(B=1 | E=1, V=1)", {"B": 1}, {"E": 1, "V": 1}),
    ("P(B=1 | P=1)", {"B": 1}, {"P": 1}),
    ("P(B=1 | P=1, E=1)", {"B": 1}, {"P": 1, "E": 1}),
]


def _bernoulli(p_un: float, valeur: int) -> float:
    """P(X = valeur) pour une variable qui vaut 1 avec la probabilité p_un."""
    return p_un if valeur == 1 else 1 - p_un


def proba_jointe(b: int, v: int, p: int, m: int, e: int, tables: dict = TABLES_REFERENCE) -> float:
    """P(B=b, V=v, P=p, M=m, E=e) = P(b) · P(v) · P(p | b, v) · P(m | p) · P(e | p)."""
    return (
        _bernoulli(tables["B"], b)
        * _bernoulli(tables["V"], v)
        * _bernoulli(tables["P"][(b, v)], p)
        * _bernoulli(tables["M"][p], m)
        * _bernoulli(tables["E"][p], e)
    )


def _verifie(affectation: dict[str, int]) -> None:
    for nom, valeur in affectation.items():
        if nom not in VARIABLES:
            raise ValueError(f"Variable inconnue : {nom} (attendues : {', '.join(VARIABLES)})")
        if valeur not in (0, 1):
            raise ValueError(f"La variable {nom} doit valoir 0 ou 1, et non {valeur}")


def probabilite_exacte(
    requete: dict[str, int], observations: dict[str, int], tables: dict = TABLES_REFERENCE
) -> float:
    """Calcule P(requete | observations) en additionnant la loi jointe sur 2^5 = 32 cas."""
    _verifie(requete)
    _verifie(observations)
    numerateur = denominateur = 0.0
    for valeurs in product((0, 1), repeat=len(VARIABLES)):
        config = dict(zip(VARIABLES, valeurs))
        if any(config[v] != x for v, x in observations.items()):
            continue  # incompatible avec ce qu'on sait
        p = proba_jointe(*valeurs, tables)
        denominateur += p
        if all(config[v] == x for v, x in requete.items()):
            numerateur += p
    if denominateur == 0:
        raise ValueError("Observations impossibles avec ces tables : P(observations) = 0")
    return numerateur / denominateur


def generer_pieces(taille: int, graine: int | None = None) -> Iterator[dict[str, int]]:
    """Tire des pièces complètes en suivant le graphe, parents avant enfants."""
    if taille < 0:
        raise ValueError("La taille doit être positive ou nulle.")
    rng = Random(graine)
    for _ in range(taille):
        b = int(rng.random() < P_BOBINE)
        v = int(rng.random() < P_VIBRATIONS)
        p = int(rng.random() < P_P_SACHANT_B_V[(b, v)])
        m = int(rng.random() < P_M_SACHANT_P[p])
        e = int(rng.random() < P_E_SACHANT_P[p])
        yield {"B": b, "V": v, "P": p, "M": m, "E": e}


def gibbs(
    requete: dict[str, int],
    observations: dict[str, int],
    n_iterations: int,
    burn_in: int,
    rng: Random,
    tables: dict = TABLES_REFERENCE,
) -> float:
    """Estime P(requete | observations) par échantillonnage de Gibbs.

    Même écriture que pour le diamant : à chaque tour, chaque variable inconnue
    est retirée sachant toutes les autres, en comparant la loi jointe avec la
    variable à 0 puis à 1. Seuls les facteurs qui la contiennent (sa couverture
    de Markov) changent, les autres se simplifient.
    """
    _verifie(requete)
    probabilite_exacte({}, observations, tables)  # lève une erreur si les observations sont impossibles
    inconnues = [v for v in VARIABLES if v not in observations]
    etat = {**{v: 0 for v in inconnues}, **observations}  # départ arbitraire

    compteur = 0
    for t in range(n_iterations):
        for nom in inconnues:
            etat[nom] = 1
            p1 = proba_jointe(*(etat[v] for v in VARIABLES), tables)
            etat[nom] = 0
            p0 = proba_jointe(*(etat[v] for v in VARIABLES), tables)
            etat[nom] = int(rng.random() * (p0 + p1) < p1)
        if t >= burn_in and all(etat[v] == x for v, x in requete.items()):
            compteur += 1
    return compteur / (n_iterations - burn_in)


def comparer(taille: int = 200_000, graine: int = 0, n_gibbs: int = 50_000) -> list[dict]:
    """Pour chaque cas remarquable : calcul exact, comptage et Gibbs côte à côte."""
    pieces = list(generer_pieces(taille, graine))
    lignes = []
    for libelle, requete, observations in CAS:
        comptage, n = estimer_par_comptage(requete, observations, pieces)
        lignes.append({
            "libelle": libelle,
            "exact": probabilite_exacte(requete, observations),
            "comptage": comptage,
            "n_compatibles": n,
            "erreur_type": erreur_type(comptage, n) if comptage is not None else None,
            "gibbs": gibbs(requete, observations, n_gibbs, 1000, Random(graine)),
        })
    return lignes


if __name__ == "__main__":
    TAILLE = 200_000
    print(f"X : B → P ← V, P → M, P → E. Population : {TAILLE} pièces. Gibbs : 50 000 tours.\n")
    print(f"{'Requête':<26} {'exact':>7} {'comptage':>9} {'± (1 σ)':>8} {'pièces gardées':>15} {'Gibbs':>7}")
    for l in comparer(TAILLE):
        comptage = f"{l['comptage']:.2%}" if l["comptage"] is not None else "—"
        incertitude = f"{l['erreur_type']:.2%}" if l["erreur_type"] is not None else "—"
        print(f"{l['libelle']:<26} {l['exact']:7.2%} {comptage:>9} {incertitude:>8} "
              f"{l['n_compatibles']:>15} {l['gibbs']:7.2%}")
