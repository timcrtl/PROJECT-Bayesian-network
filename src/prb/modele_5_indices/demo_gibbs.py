"""Démonstration de bout en bout avec l'échantillonnage de Gibbs à la place du calcul exact.

Même chaîne que demo.py : apprendre les tables sur une population, puis
contrôler une population indépendante. Chaque pièce de contrôle est jugée
deux fois avec les mêmes tables apprises :

  - par le calcul exact (règle de Bayes), comme dans demo.py ;
  - par une chaîne de Gibbs propre à la pièce, pour plusieurs longueurs.

On mesure ce que l'approximation de Gibbs change : l'écart de probabilité,
le nombre de décisions différentes, le coût moyen et le temps de calcul.
Sur ce petit réseau, le calcul exact est instantané et sans erreur ; cette
démonstration montre le prix de Gibbs là où l'on n'en a pas besoin, avant de
s'en servir sur des réseaux où le calcul exact devient pénible.
"""

import argparse
from random import Random
from time import perf_counter
from .apprentissage import estimer_tables
from .decision import decider
from .demo import ACTIONS, cout_piece, population_apprentissage, population_controle
from .gibbs_simplified import gibbs
from .inference import p_sous_extrusion_sachant

LONGUEURS = (100, 1_000, 5_000)


def juger_par_gibbs(
    pieces: list[tuple[int, dict[str, int]]],
    p_s: float,
    p_indice: dict[str, tuple[float, float]],
    n_tours: int,
    graine: int,
) -> dict:
    """Juge chaque pièce avec une chaîne de Gibbs de n_tours, et compare au calcul exact.

    Le préchauffage (burn-in) écarte le premier dixième de la chaîne.
    """
    rng = Random(graine)
    burn_in = n_tours // 10
    ecarts, cout_gibbs, cout_exact = [], 0.0, 0.0
    changements: dict[tuple[str, str], int] = {}
    debut = perf_counter()
    for s, observations in pieces:
        p_exact = p_sous_extrusion_sachant(observations, p_s, p_indice)
        p_gibbs = gibbs({"S": 1}, observations, n_tours, burn_in, rng, p_s, p_indice)
        action_exacte, action_gibbs = decider(p_exact), decider(p_gibbs)
        ecarts.append(abs(p_gibbs - p_exact))
        cout_exact += cout_piece(action_exacte, s)
        cout_gibbs += cout_piece(action_gibbs, s)
        if action_gibbs != action_exacte:
            cle = (action_exacte, action_gibbs)
            changements[cle] = changements.get(cle, 0) + 1
    n = len(pieces)
    return {
        "n_tours": n_tours,
        "ecart_moyen": sum(ecarts) / n,
        "ecart_max": max(ecarts),
        "decisions_changees": sum(changements.values()),
        "changements": changements,
        "cout_moyen_gibbs": cout_gibbs / n,
        "cout_moyen_exact": cout_exact / n,
        "secondes": perf_counter() - debut,
    }


def executer_demo_gibbs(
    taille_apprentissage: int = 1000,
    taille_controle: int = 2000,
    graine: int = 42,
    taux_manquants: float = 0.0,
    lissage: int = 1,
    longueurs: tuple[int, ...] = LONGUEURS,
) -> dict:
    """Apprend les tables, puis compare Gibbs et calcul exact pour chaque longueur de chaîne."""
    p_s, p_indice = estimer_tables(population_apprentissage(taille_apprentissage, graine), lissage)
    controle = population_controle(taille_controle, graine + 1, taux_manquants)
    return {
        "n_controle": len(controle),
        "resultats": [juger_par_gibbs(controle, p_s, p_indice, n, graine + 2) for n in longueurs],
    }


def afficher(r: dict, taux_manquants: float) -> None:
    n = r["n_controle"]
    print(f"{n} pièces contrôlées ({taux_manquants:.0%} des indices masqués), tables apprises.")
    print("Chaque pièce : calcul exact, puis une chaîne de Gibbs.\n")
    print(f"{'tours':>6} {'écart moyen':>12} {'écart max':>10} {'décisions changées':>19} "
          f"{'coût Gibbs':>11} {'coût exact':>11} {'durée':>8}")
    for l in r["resultats"]:
        print(f"{l['n_tours']:>6} {l['ecart_moyen']:>12.2%} {l['ecart_max']:>10.2%} "
              f"{l['decisions_changees']:>8} ({l['decisions_changees'] / n:5.1%})  "
              f"{l['cout_moyen_gibbs']:>11.3f} {l['cout_moyen_exact']:>11.3f} {l['secondes']:>7.1f}s")

    print("\nDécisions changées par Gibbs (exact → Gibbs) :")
    for l in r["resultats"]:
        detail = ", ".join(f"{a} → {b} : {k}" for (a, b), k in sorted(l["changements"].items())) or "aucune"
        print(f"  {l['n_tours']:>6} tours : {detail}")
    print("\nLes écarts se concentrent sur les pièces dont la probabilité est proche "
          "d'un seuil (5 % ou 80 %).")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--apprentissage", type=int, default=1000, help="Pièces pour apprendre (défaut 1000)")
    parser.add_argument("--controle", type=int, default=2000, help="Pièces à contrôler (défaut 2000)")
    parser.add_argument("--graine", type=int, default=42, help="Graine des tirages (défaut 42)")
    parser.add_argument("--taux-manquants", type=float, default=0.0,
                        help="Part des indices non mesurés au contrôle, entre 0 et 1 (défaut 0)")
    parser.add_argument("--lissage", type=int, default=1, help="Lissage de Laplace (défaut 1)")
    parser.add_argument("--tours", type=int, nargs="+", default=list(LONGUEURS),
                        help="Longueurs de chaîne à comparer (défaut 100 1000 5000)")
    args = parser.parse_args()
    if args.apprentissage <= 0 or args.controle <= 0:
        parser.error("les tailles doivent être strictement positives")
    if not 0 <= args.taux_manquants <= 1:
        parser.error("--taux-manquants doit être compris entre 0 et 1")
    if min(args.tours) < 10:
        parser.error("--tours : au moins 10 tours par chaîne")

    resultats = executer_demo_gibbs(args.apprentissage, args.controle, args.graine,
                                    args.taux_manquants, args.lissage, tuple(args.tours))
    afficher(resultats, args.taux_manquants)


if __name__ == "__main__":
    main()
