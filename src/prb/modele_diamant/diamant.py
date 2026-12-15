"""Réseau en diamant : un filament humide, deux défauts, un fléchissement.

Structure (H → S, H → A, S → F ← A) :

    H · Filament humide
    S · Sous-extrusion                     (fille de H)
    A · Mauvaise adhésion entre couches    (fille de H)
    F · Fléchissement excessif sous charge (fils de S et de A)

Un filament qui a pris l'humidité extrude mal (S) et colle mal d'une couche à
l'autre (A). Chacun de ces défauts affaiblit la pièce (F). Le diamant combine
une cause commune (H) et un effet commun (F) : observer S agit sur A par deux
chemins, ce qui rend le résultat difficile à deviner et utile pour vérifier
le code. Les probabilités sont fictives (README.md de ce dossier).

Le module contient tout le nécessaire pour ce réseau : générateur de pièces,
loi jointe et calcul exact, échantillonnage de Gibbs. Le comptage réutilise
`estimer_par_comptage`, qui ne dépend d'aucun réseau.
"""
from collections.abc import Iterator
from itertools import product
from random import Random
from ..commun import erreur_type, estimer_par_comptage

VARIABLES = ("H", "S", "A", "F")  # ordre topologique : parents avant enfants

P_HUMIDE = 0.15                      # P(H=1)
P_S_SACHANT_H = (0.05, 0.30)         # (P(S=1 | H=0), P(S=1 | H=1))
P_A_SACHANT_H = (0.05, 0.40)         # (P(A=1 | H=0), P(A=1 | H=1))
P_F_SACHANT_S_A = {                  # P(F=1 | S=s, A=a), clé (s, a)
    (0, 0): 0.05,
    (1, 0): 0.60,
    (0, 1): 0.70,
    (1, 1): 0.95,
}

# Les quatre tables réunies : c'est le format attendu par les fonctions qui
# acceptent d'autres tables (par exemple apprises par comptage).
TABLES_REFERENCE = {"H": P_HUMIDE, "S": P_S_SACHANT_H, "A": P_A_SACHANT_H, "F": P_F_SACHANT_S_A}

# Configurations remarquables : (libellé, requête, observations).
# Elles vont par paires : on ajoute une observation et on regarde ce qui bouge.
CAS = [
    ("P(A=1 | rien)", {"A": 1}, {}),
    ("P(A=1 | F=1)", {"A": 1}, {"F": 1}),
    ("P(A=1 | F=1, S=1)", {"A": 1}, {"F": 1, "S": 1}),
    ("P(A=1 | F=1, H=0)", {"A": 1}, {"F": 1, "H": 0}),
    ("P(A=1 | F=1, H=0, S=1)", {"A": 1}, {"F": 1, "H": 0, "S": 1}),
    ("P(H=1 | S=1)", {"H": 1}, {"S": 1}),
    ("P(H=1 | S=1, A=1)", {"H": 1}, {"S": 1, "A": 1}),
    ("P(H=1 | F=1)", {"H": 1}, {"F": 1}),
]


def _bernoulli(p_un: float, valeur: int) -> float:
    """P(X = valeur) pour une variable qui vaut 1 avec la probabilité p_un."""
    return p_un if valeur == 1 else 1 - p_un


def proba_jointe(h: int, s: int, a: int, f: int, tables: dict = TABLES_REFERENCE) -> float:
    """P(H=h, S=s, A=a, F=f) = P(h) · P(s | h) · P(a | h) · P(f | s, a)."""
    return (
        _bernoulli(tables["H"], h)
        * _bernoulli(tables["S"][h], s)
        * _bernoulli(tables["A"][h], a)
        * _bernoulli(tables["F"][(s, a)], f)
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
    """Calcule P(requete | observations) en additionnant la loi jointe sur 2^4 = 16 cas."""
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
        h = int(rng.random() < P_HUMIDE)
        s = int(rng.random() < P_S_SACHANT_H[h])
        a = int(rng.random() < P_A_SACHANT_H[h])
        f = int(rng.random() < P_F_SACHANT_S_A[(s, a)])
        yield {"H": h, "S": s, "A": a, "F": f}


def gibbs(
    requete: dict[str, int],
    observations: dict[str, int],
    n_iterations: int,
    burn_in: int,
    rng: Random,
    tables: dict = TABLES_REFERENCE,
) -> float:
    """Estime P(requete | observations) par échantillonnage de Gibbs.

    À chaque tour, chaque variable inconnue est retirée sachant toutes les
    autres. Cette loi conditionnelle est proportionnelle à la loi jointe avec
    la variable à 0 puis à 1 : seuls les facteurs qui la contiennent (sa
    couverture de Markov) changent, les autres se simplifient.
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
    print(f"Diamant H → S, H → A, S → F ← A. Population : {TAILLE} pièces. Gibbs : 50 000 tours.\n")
    print(f"{'Requête':<26} {'exact':>7} {'comptage':>9} {'± (1 σ)':>8} {'pièces gardées':>15} {'Gibbs':>7}")
    for l in comparer(TAILLE):
        comptage = f"{l['comptage']:.2%}" if l["comptage"] is not None else "—"
        incertitude = f"{l['erreur_type']:.2%}" if l["erreur_type"] is not None else "—"
        print(f"{l['libelle']:<26} {l['exact']:7.2%} {comptage:>9} {incertitude:>8} "
              f"{l['n_compatibles']:>15} {l['gibbs']:7.2%}")
