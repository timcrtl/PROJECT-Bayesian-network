"""Aide à la décision du X, avec des tables apprises par comptage.

Le programme ne connaît pas les vraies tables. Il génère d'abord une
population de pièces complètes (B, V, P, M, E connus), puis il estime chaque
table en comptant :

    P(B=1)            = pièces à bobine défectueuse / toutes les pièces
    P(V=1)            = pièces imprimées avec vibrations / toutes les pièces
    P(P=1 | B=b, V=v) = pièces défectueuses parmi celles où B = b et V = v
    P(M=1 | P=p)      = pièces avec alerte parmi celles où P = p
    P(E=1 | P=p)      = essais anormaux parmi celles où P = p

Le lissage ajoute une pièce fictive de chaque valeur à chaque comptage, pour
qu'aucune probabilité ne vaille 0 quand un cas est rare (bobine défectueuse
et vibrations ensemble : 0,5 % des pièces). Avec ces tables, la probabilité
de défaut de la pièce contrôlée est ensuite calculée exactement, sur les 32
configurations du réseau.

Utilisation :
  uv run -m prb.modele_x.aide_decision_comptage                    # questions une à une
  uv run -m prb.modele_x.aide_decision_comptage --observations M=1,E=0
  uv run -m prb.modele_x.aide_decision_comptage --taille 500 --graine 3
"""
import argparse
from functools import partial
from .aide_decision_commune import lancer, lire_observations
from .x import TABLES_REFERENCE, generer_pieces, probabilite_exacte


def _frequence(pieces: list[dict[str, int]], nom: str, lissage: int) -> float:
    """Part des pièces où `nom` vaut 1, avec lissage."""
    if not pieces and lissage == 0:
        raise ValueError(f"Aucune pièce pour estimer {nom} dans ce cas : utiliser un lissage")
    return (sum(p[nom] for p in pieces) + lissage) / (len(pieces) + 2 * lissage)


def apprendre_tables(pieces: list[dict[str, int]], lissage: int = 1) -> dict:
    """Estime les cinq tables du X par comptage sur des pièces complètes.

    Renvoie un dictionnaire au même format que `TABLES_REFERENCE`.
    """
    selon_b_v = {(b, v): [p for p in pieces if p["B"] == b and p["V"] == v]
                 for b in (0, 1) for v in (0, 1)}
    selon_p = {d: [p for p in pieces if p["P"] == d] for d in (0, 1)}
    return {
        "B": _frequence(pieces, "B", lissage),
        "V": _frequence(pieces, "V", lissage),
        "P": {cle: _frequence(groupe, "P", lissage) for cle, groupe in selon_b_v.items()},
        "M": tuple(_frequence(selon_p[d], "M", lissage) for d in (0, 1)),
        "E": tuple(_frequence(selon_p[d], "E", lissage) for d in (0, 1)),
    }


def decrire_tables(apprises: dict, taille: int) -> str:
    """Tables apprises à côté des vraies, pour juger la qualité de l'apprentissage."""
    vraies = TABLES_REFERENCE
    lignes = [f"Tables apprises par comptage sur {taille} pièces (lissage 1) :"]
    for nom in ("B", "V"):
        lignes.append(f"  P({nom}=1)                 appris {apprises[nom]:6.1%}   vrai {vraies[nom]:6.1%}")
    for (b, v), p in apprises["P"].items():
        lignes.append(f"  P(P=1 | B={b}, V={v})     appris {p:6.1%}   vrai {vraies['P'][(b, v)]:6.1%}")
    for nom in ("M", "E"):
        for d in (0, 1):
            lignes.append(f"  P({nom}=1 | P={d})          appris {apprises[nom][d]:6.1%}   "
                          f"vrai {vraies[nom][d]:6.1%}")
    return "\n".join(lignes)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--observations", help="Variables relevées, ex. M=1,E=0 (les autres sont inconnues)")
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
           "Aide à la décision (X, tables apprises par comptage)")


if __name__ == "__main__":
    main()
