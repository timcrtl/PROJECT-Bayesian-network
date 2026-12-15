"""Aide à la décision du diamant, avec des probabilités estimées par Gibbs.

Chaque probabilité affichée est estimée par sa propre chaîne de Gibbs : on
part d'un état arbitraire, on retire chaque variable inconnue sachant toutes
les autres, et on compte la part des tours où la requête est satisfaite. Les
premiers tours (un dixième de la chaîne) sont jetés, le temps que la chaîne
oublie son point de départ.

Le résultat est donc approché : avec 20 000 tours, l'écart au calcul exact
est de l'ordre d'un demi-point. Près d'un seuil, la décision peut basculer
d'une graine à l'autre. L'option --comparer affiche le calcul exact à côté
pour le voir.

Par défaut, la chaîne utilise les vraies tables. Avec --apprendre N, elle
utilise les tables apprises par comptage sur N pièces générées, comme
`aide_decision_comptage.py`.

Utilisation :
  uv run -m prb.modele_diamant.aide_decision_gibbs                    # questions une à une
  uv run -m prb.modele_diamant.aide_decision_gibbs --observations F=1,H=0
  uv run -m prb.modele_diamant.aide_decision_gibbs --observations F=1 --tours 2000 --comparer
"""
import argparse
from random import Random
from .aide_decision_commune import Proba, analyser, lancer, lire_observations, rapport
from .aide_decision_comptage import apprendre_tables, decrire_tables
from .diamant import TABLES_REFERENCE, generer_pieces, gibbs, probabilite_exacte


def proba_gibbs(tours: int = 20_000, graine: int = 0, tables: dict = TABLES_REFERENCE) -> Proba:
    """Renvoie une fonction proba(requete, observations) qui lance une chaîne de Gibbs.

    Chaque appel repart de la même graine : deux appels identiques donnent le
    même résultat, ce qui rend le programme reproductible.
    """
    if tours < 10:
        raise ValueError("Il faut au moins 10 tours de Gibbs.")

    def proba(requete: dict[str, int], observations: dict[str, int]) -> float:
        return gibbs(requete, observations, tours, tours // 10, Random(graine), tables)

    return proba


def comparaison(observations: dict[str, int], resultat: dict, tables: dict) -> str:
    """Probabilité de défaut et décision selon Gibbs puis selon le calcul exact."""
    exact = analyser(observations, lambda r, o: probabilite_exacte(r, o, tables))
    return (f"Comparaison : Gibbs {resultat['p']:.1%} → {resultat['action']}, "
            f"calcul exact {exact['p']:.1%} → {exact['action']} "
            f"(écart {abs(resultat['p'] - exact['p']) * 100:.2f} point)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--observations", help="Variables relevées, ex. F=1,H=0 (les autres sont inconnues)")
    parser.add_argument("--tours", type=int, default=20_000, help="Longueur de chaque chaîne de Gibbs")
    parser.add_argument("--graine", type=int, default=0, help="Graine des chaînes de Gibbs")
    parser.add_argument("--apprendre", type=int, metavar="N",
                        help="Utiliser les tables apprises par comptage sur N pièces générées")
    parser.add_argument("--comparer", action="store_true",
                        help="Afficher aussi le calcul exact (avec --observations)")
    args = parser.parse_args()
    if args.tours < 10:
        parser.error("--tours doit valoir au moins 10")
    if args.apprendre is not None and args.apprendre <= 0:
        parser.error("--apprendre doit être strictement positif")
    try:
        observations = None if args.observations is None else lire_observations(args.observations)
    except ValueError as erreur:
        parser.error(str(erreur))

    tables = TABLES_REFERENCE
    if args.apprendre:
        tables = apprendre_tables(list(generer_pieces(args.apprendre, args.graine)))
        print(decrire_tables(tables, args.apprendre))
        print()
    print(f"Probabilités estimées par Gibbs : {args.tours} tours par chaîne, graine {args.graine}.\n")

    proba = proba_gibbs(args.tours, args.graine, tables)
    if observations is not None and args.comparer:
        resultat = analyser(observations, proba)
        print(rapport(observations, resultat))
        print()
        print(comparaison(observations, resultat, tables))
        return
    lancer(proba, observations, "Aide à la décision (diamant, échantillonnage de Gibbs)")


if __name__ == "__main__":
    main()
