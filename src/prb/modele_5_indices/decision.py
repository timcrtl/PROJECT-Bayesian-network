"""Transforme la probabilité de sous-extrusion en action : accepter, approfondir, écarter.

Les deux seuils viennent de trois coûts fictifs, exprimés en multiples du coût
d'un contrôle de confirmation. On suppose que ce contrôle révèle le défaut à
coup sûr (S connu), puis qu'on garde ou écarte la pièce en conséquence.

Coût moyen de chaque action, pour une pièce défectueuse avec probabilité p :
    accepter    : p × coût d'une pièce défectueuse acceptée
    écarter     : (1 − p) × coût d'une bonne pièce écartée
    approfondir : coût du contrôle de confirmation
On choisit l'action la moins coûteuse. Les égalités donnent les seuils :
    seuil bas  = coût contrôle / coût pièce défectueuse acceptée
    seuil haut = 1 − coût contrôle / coût bonne pièce écartée
"""

from itertools import product
from .inference import p_sous_extrusion_sachant
from .piece_generator import P_INDICE, P_SOUS_EXTRUSION_A_PRIORI

ACCEPTER, APPROFONDIR, ECARTER = "accepter", "approfondir", "écarter"

# Coûts fictifs (unité : un contrôle de confirmation).
COUT_CONTROLE = 1
COUT_BONNE_ECARTEE = 5            # pièce réimprimée pour rien
COUT_DEFECTUEUSE_ACCEPTEE = 20    # pièce fragile livrée, retour client


def seuils_depuis_couts(
    cout_controle: float = COUT_CONTROLE,
    cout_bonne_ecartee: float = COUT_BONNE_ECARTEE,
    cout_defectueuse_acceptee: float = COUT_DEFECTUEUSE_ACCEPTEE,
) -> tuple[float, float]:
    """Renvoie (seuil bas, seuil haut) qui minimisent le coût moyen."""
    if min(cout_controle, cout_bonne_ecartee, cout_defectueuse_acceptee) <= 0:
        raise ValueError("Les coûts doivent être strictement positifs")
    seuil_bas = cout_controle / cout_defectueuse_acceptee
    seuil_haut = 1 - cout_controle / cout_bonne_ecartee
    if not seuil_bas < seuil_haut:
        # Le contrôle coûte trop cher : il n'est jamais le meilleur choix.
        raise ValueError(
            f"Contrôle trop coûteux : seuil bas {seuil_bas:.3f} ≥ seuil haut {seuil_haut:.3f}"
        )
    return seuil_bas, seuil_haut


SEUIL_BAS, SEUIL_HAUT = seuils_depuis_couts()   # 5 % et 80 %


def decider(p: float, seuil_bas: float = SEUIL_BAS, seuil_haut: float = SEUIL_HAUT) -> str:
    """Applique la règle à deux seuils du README.md de ce dossier à p = P(S=1 | observations)."""
    if not 0 <= p <= 1:
        raise ValueError(f"p doit être entre 0 et 1, mais a été {p}")
    if not 0 <= seuil_bas < seuil_haut <= 1:
        raise ValueError(f"Seuils invalides : bas {seuil_bas}, haut {seuil_haut}")
    if p < seuil_bas:
        return ACCEPTER
    if p < seuil_haut:
        return APPROFONDIR
    return ECARTER


def decider_piece(
    observations: dict[str, int],
    seuil_bas: float = SEUIL_BAS,
    seuil_haut: float = SEUIL_HAUT,
    p_s: float = P_SOUS_EXTRUSION_A_PRIORI,
    p_indice: dict[str, tuple[float, float]] = P_INDICE,
) -> tuple[float, str]:
    """Calcule P(S=1 | observations) puis l'action. Les tables apprises peuvent être passées."""
    p = p_sous_extrusion_sachant(observations, p_s, p_indice)
    return p, decider(p, seuil_bas, seuil_haut)


def bilan_production(seuil_bas: float = SEUIL_BAS, seuil_haut: float = SEUIL_HAUT) -> dict[str, dict[str, float]]:
    """Part de la production dans chaque action, avec les vraies tables et les 5 indices mesurés.

    Calcul exact sur les 32 combinaisons d'indices. Pour chaque action :
    "part" = P(action), "defectueuses" = P(action et S=1), "bonnes" = P(action et S=0).
    """
    bilan = {a: {"part": 0.0, "defectueuses": 0.0, "bonnes": 0.0} for a in (ACCEPTER, APPROFONDIR, ECARTER)}
    for valeurs in product((0, 1), repeat=len(P_INDICE)):
        obs = dict(zip(P_INDICE, valeurs))
        p_s1 = P_SOUS_EXTRUSION_A_PRIORI
        p_s0 = 1 - P_SOUS_EXTRUSION_A_PRIORI
        for nom, x in obs.items():
            q0, q1 = P_INDICE[nom]
            p_s0 *= q0 if x else 1 - q0
            p_s1 *= q1 if x else 1 - q1
        action = decider(p_s1 / (p_s0 + p_s1), seuil_bas, seuil_haut)
        bilan[action]["part"] += p_s0 + p_s1
        bilan[action]["defectueuses"] += p_s1
        bilan[action]["bonnes"] += p_s0
    return bilan


if __name__ == "__main__":
    print(f"Seuil bas {SEUIL_BAS:.0%}, seuil haut {SEUIL_HAUT:.0%} "
          f"(coûts : contrôle {COUT_CONTROLE}, bonne écartée {COUT_BONNE_ECARTEE}, "
          f"défectueuse acceptée {COUT_DEFECTUEUSE_ACCEPTEE})\n")

    for obs in ({}, {"E": 1}, {"E": 0, "M": 1}, {"E": 1, "M": 1},
                {"E": 0, "M": 0, "T": 0, "D": 0, "F": 0}, {"E": 1, "M": 1, "T": 1}):
        p, action = decider_piece(obs)
        texte = ", ".join(f"{k}={v}" for k, v in obs.items()) or "aucun indice"
        print(f"{texte:<28} P(S=1) = {p:6.1%}  -> {action}")

    print("\nProduction avec les 5 indices mesurés (vraies tables) :")
    for action, b in bilan_production().items():
        print(f"  {action:<12} {b['part']:6.1%} des pièces "
              f"(défectueuses {b['defectueuses']:.2%}, bonnes {b['bonnes']:.2%} de la production)")
