import csv
from pathlib import Path
from .piece_generator import P_INDICE, P_SOUS_EXTRUSION_A_PRIORI


def estimer_tables(pieces: list[dict[str, int]], lissage: int = 1) -> tuple[float, dict[str, tuple[float, float]]]:
    """Estime P(S=1) et P(X=1 | S) pour chaque indice, par comptage sur des pièces complètes."""
    avec_defaut = [p for p in pieces if p["S"] == 1]
    sans_defaut = [p for p in pieces if p["S"] == 0]

    p_s = (len(avec_defaut) + lissage) / (len(pieces) + 2 * lissage)

    p_indice = {}
    for nom in P_INDICE:
        p_x_s0 = (sum(p[nom] for p in sans_defaut) + lissage) / (len(sans_defaut) + 2 * lissage)
        p_x_s1 = (sum(p[nom] for p in avec_defaut) + lissage) / (len(avec_defaut) + 2 * lissage)
        p_indice[nom] = (p_x_s0, p_x_s1)       # même ordre que P_INDICE : (S=0, S=1)
    return p_s, p_indice


def apprendre_tables(chemin: str, lissage: int = 1) -> tuple[float, dict[str, tuple[float, float]]]:
    """Lit verite.csv puis estime les tables par comptage."""
    with open(chemin, encoding="utf-8") as f:
        pieces = [{nom: int(v) for nom, v in ligne.items() if nom != "id_piece"}
                  for ligne in csv.DictReader(f)]
    return estimer_tables(pieces, lissage)


if __name__ == "__main__":
    p_s, p_indice = apprendre_tables(Path(__file__).parent / "population_3d" / "verite.csv", lissage=0)
    print(f"P(S=1) : appris {p_s:.1%}   vrai {P_SOUS_EXTRUSION_A_PRIORI:.1%}")
    for nom in P_INDICE:
        appris, vrai = p_indice[nom], P_INDICE[nom]
        print(f"{nom} | S=0 : appris {appris[0]:.1%}  vrai {vrai[0]:.1%}    "
              f"S=1 : appris {appris[1]:.1%}  vrai {vrai[1]:.1%}")
