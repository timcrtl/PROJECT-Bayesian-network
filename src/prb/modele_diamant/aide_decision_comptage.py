"""Aide à la décision du diamant, avec des tables apprises par comptage.

Le programme ne connaît pas les vraies tables. Il génère d'abord une
population de pièces complètes (H, S, A, F connus), puis il estime chaque
table en comptant :

    P(H=1)            = pièces au filament humide / toutes les pièces
    P(S=1 | H=h)      = pièces avec S parmi celles où H = h
    P(A=1 | H=h)      = pièces avec A parmi celles où H = h
    P(F=1 | S=s, A=a) = pièces qui fléchissent parmi celles où S = s et A = a

Le lissage ajoute une pièce fictive de chaque valeur à chaque comptage, pour
qu'aucune probabilité ne vaille 0 quand un cas est rare (S et A ensemble
arrivent dans environ 2 % des pièces). Avec ces tables, la probabilité de
défaut de la pièce contrôlée est ensuite calculée exactement, sur les 16
configurations du réseau.

Utilisation :
  uv run -m prb.modele_diamant.aide_decision_comptage                    # questions une à une
  uv run -m prb.modele_diamant.aide_decision_comptage --observations F=1,H=0
  uv run -m prb.modele_diamant.aide_decision_comptage --taille 500 --graine 3
"""
import argparse
from functools import partial
from .aide_decision_commune import lancer, lire_observations
from .diamant import TABLES_REFERENCE, generer_pieces, probabilite_exacte


def _frequence(pieces: list[dict[str, int]], nom: str, lissage: int) -> float:
    """Part des pièces où `nom` vaut 1, avec lissage."""
    if not pieces and lissage == 0:
        raise ValueError(f"Aucune pièce pour estimer {nom} dans ce cas : utiliser un lissage")
    return (sum(p[nom] for p in pieces) + lissage) / (len(pieces) + 2 * lissage)


def apprendre_tables(pieces: list[dict[str, int]], lissage: int = 1) -> dict:
    """Estime les quatre tables du diamant par comptage sur des pièces complètes.

    Renvoie un dictionnaire au même format que `TABLES_REFERENCE`.
    """
    selon_h = {h: [p for p in pieces if p["H"] == h] for h in (0, 1)}
    selon_s_a = {(s, a): [p for p in pieces if p["S"] == s and p["A"] == a]
                 for s in (0, 1) for a in (0, 1)}
    return {
        "H": _frequence(pieces, "H", lissage),
        "S": tuple(_frequence(selon_h[h], "S", lissage) for h in (0, 1)),
        "A": tuple(_frequence(selon_h[h], "A", lissage) for h in (0, 1)),
        "F": {cle: _frequence(groupe, "F", lissage) for cle, groupe in selon_s_a.items()},
    }


def decrire_tables(apprises: dict, taille: int) -> str:
    """Tables apprises à côté des vraies, pour juger la qualité de l'apprentissage."""
    vraies = TABLES_REFERENCE
    lignes = [f"Tables apprises par comptage sur {taille} pièces (lissage 1) :",
              f"  P(H=1)                 appris {apprises['H']:6.1%}   vrai {vraies['H']:6.1%}"]
    for nom in ("S", "A"):
        for h in (0, 1):
            lignes.append(f"  P({nom}=1 | H={h})          appris {apprises[nom][h]:6.1%}   "
                          f"vrai {vraies[nom][h]:6.1%}")
    for (s, a), p in apprises["F"].items():
        lignes.append(f"  P(F=1 | S={s}, A={a})     appris {p:6.1%}   vrai {vraies['F'][(s, a)]:6.1%}")
    return "\n".join(lignes)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--observations", help="Variables relevées, ex. F=1,H=0 (les autres sont inconnues)")
    parser.add_argument("--taille", type=int, default=5_000, help="Pièces générées pour l'apprentissage")
    parser.add_argument("--graine", type=int, default=0, help="Graine de la population générée")
    args = parser.parse_args()
    if args.taille <= 0:
        parser.error("--taille doit être strictement positive")
    try:
        observations = None if args.observations is None else lire_observations(args.observations)
    except ValueError as erreur:
        parser.error(str(erreur))

    tables = apprendre_tables(list(generer_pieces(args.taille, args.graine)))
    print(decrire_tables(tables, args.taille))
    print()
    lancer(partial(probabilite_exacte, tables=tables), observations,
           "Aide à la décision (diamant, tables apprises par comptage)")


if __name__ == "__main__":
    main()
