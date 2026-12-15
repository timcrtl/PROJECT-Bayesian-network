"""Démonstration de bout en bout du modèle à cinq indices.

Étapes :
  1. générer une population d'apprentissage (pièces complètes, S connu) ;
  2. apprendre les tables par comptage ;
  3. générer une population de contrôle indépendante, dont on ne garde que
     les indices observés (une partie peut être masquée) ;
  4. pour chaque pièce, calculer P(S=1 | indices observés) puis l'action ;
  5. comparer les actions au vrai état S et chiffrer le coût moyen.

Les mêmes pièces de contrôle sont aussi jugées avec les vraies tables :
l'écart entre les deux montre ce que coûte l'apprentissage.
"""
import argparse
from .apprentissage import estimer_tables
from .decision import (
    ACCEPTER, APPROFONDIR, ECARTER,
    COUT_BONNE_ECARTEE, COUT_CONTROLE, COUT_DEFECTUEUSE_ACCEPTEE,
    bilan_production, decider_piece,
)
from .piece_generator import P_INDICE, P_SOUS_EXTRUSION_A_PRIORI, generate_pieces

ACTIONS = (ACCEPTER, APPROFONDIR, ECARTER)


def population_apprentissage(taille: int, graine: int) -> list[dict[str, int]]:
    """Pièces complètes : S et les cinq indices, comme dans verite.csv."""
    return [dict(zip(("S", *P_INDICE), complete[1:]))
            for complete, _ in generate_pieces(taille, graine)]


def population_controle(taille: int, graine: int, taux_manquants: float) -> list[tuple[int, dict[str, int]]]:
    """Pièces de contrôle : (vrai S, indices observés). Un indice masqué est absent du dictionnaire."""
    pieces = []
    for complete, observee in generate_pieces(taille, graine, taux_manquants):
        observations = {nom: v for nom, v in zip(P_INDICE, observee[1:]) if v != ""}
        pieces.append((complete[1], observations))
    return pieces


def evaluer(
    pieces: list[tuple[int, dict[str, int]]],
    p_s: float = P_SOUS_EXTRUSION_A_PRIORI,
    p_indice: dict[str, tuple[float, float]] = P_INDICE,
) -> dict:
    """Décide pour chaque pièce et compte les actions selon le vrai état S.

    Renvoie {"actions": {action: {"bonnes": n, "defectueuses": n}}, "cout_moyen": c}.
    Coût d'une pièce : contrôle si « approfondir », sinon coût de l'erreur éventuelle.
    """
    actions = {a: {"bonnes": 0, "defectueuses": 0} for a in ACTIONS}
    cout = 0.0
    for s, observations in pieces:
        _, action = decider_piece(observations, p_s=p_s, p_indice=p_indice)
        actions[action]["defectueuses" if s else "bonnes"] += 1
        cout += cout_piece(action, s)
    return {"actions": actions, "cout_moyen": cout / len(pieces) if pieces else 0.0}


def cout_piece(action: str, s: int) -> float:
    """Coût d'une décision pour une pièce de vrai état s (unité : un contrôle)."""
    if action == APPROFONDIR:
        return COUT_CONTROLE
    if action == ACCEPTER and s == 1:
        return COUT_DEFECTUEUSE_ACCEPTEE
    if action == ECARTER and s == 0:
        return COUT_BONNE_ECARTEE
    return 0.0


def executer_demo(
    taille_apprentissage: int = 1000,
    taille_controle: int = 10_000,
    graine: int = 42,
    taux_manquants: float = 0.0,
    lissage: int = 1,
) -> dict:
    """Enchaîne génération, apprentissage, inférence et décision. Renvoie tous les résultats."""
    apprentissage = population_apprentissage(taille_apprentissage, graine)
    p_s_appris, p_indice_appris = estimer_tables(apprentissage, lissage)
    # Graine différente : la population de contrôle est indépendante de celle d'apprentissage.
    controle = population_controle(taille_controle, graine + 1, taux_manquants)
    return {
        "p_s_appris": p_s_appris,
        "p_indice_appris": p_indice_appris,
        "tables_apprises": evaluer(controle, p_s_appris, p_indice_appris),
        "vraies_tables": evaluer(controle),
        "n_controle": len(controle),
        "n_defectueuses": sum(s for s, _ in controle),
    }


def afficher(resultats: dict, taux_manquants: float) -> None:
    n = resultats["n_controle"]
    print("1. Tables apprises (comparées aux vraies)")
    print(f"   P(S=1)      appris {resultats['p_s_appris']:6.1%}   vrai {P_SOUS_EXTRUSION_A_PRIORI:6.1%}")
    for nom, (q0, q1) in resultats["p_indice_appris"].items():
        v0, v1 = P_INDICE[nom]
        print(f"   P({nom}=1|S=0) appris {q0:6.1%}   vrai {v0:6.1%}    "
              f"P({nom}=1|S=1) appris {q1:6.1%}   vrai {v1:6.1%}")

    print(f"\n2. Contrôle de {n} nouvelles pièces ({resultats['n_defectueuses']} défectueuses, "
          f"{taux_manquants:.0%} des indices masqués)")
    print(f"   {'':<12} {'tables apprises':>28}   {'vraies tables':>28}")
    for action in ACTIONS:
        lignes = []
        for cle in ("tables_apprises", "vraies_tables"):
            a = resultats[cle]["actions"][action]
            total = a["bonnes"] + a["defectueuses"]
            lignes.append(f"{total / n:6.1%} ({a['defectueuses']:4d} déf., {a['bonnes']:5d} bonnes)")
        print(f"   {action:<12} {lignes[0]:>28}   {lignes[1]:>28}")

    print("\n3. Erreurs et coût moyen par pièce (unité : un contrôle)")
    for cle, libelle in (("tables_apprises", "tables apprises"), ("vraies_tables", "vraies tables")):
        r = resultats[cle]
        print(f"   {libelle:<16} défectueuses acceptées {r['actions'][ACCEPTER]['defectueuses']:4d}, "
              f"bonnes écartées {r['actions'][ECARTER]['bonnes']:4d}, coût moyen {r['cout_moyen']:.3f}")

    if taux_manquants == 0:
        exact = bilan_production()
        print("\n   Référence exacte (vraies tables, population infinie) : "
              + ", ".join(f"{a} {exact[a]['part']:.1%}" for a in ACTIONS))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--apprentissage", type=int, default=1000, help="Pièces pour apprendre (défaut 1000)")
    parser.add_argument("--controle", type=int, default=10_000, help="Pièces à contrôler (défaut 10000)")
    parser.add_argument("--graine", type=int, default=42, help="Graine des tirages (défaut 42)")
    parser.add_argument("--taux-manquants", type=float, default=0.0,
                        help="Part des indices non mesurés au contrôle, entre 0 et 1 (défaut 0)")
    parser.add_argument("--lissage", type=int, default=1, help="Lissage de Laplace (défaut 1)")
    args = parser.parse_args()
    if args.apprentissage <= 0 or args.controle <= 0:
        parser.error("les tailles doivent être strictement positives")
    if not 0 <= args.taux_manquants <= 1:
        parser.error("--taux-manquants doit être compris entre 0 et 1")

    resultats = executer_demo(args.apprentissage, args.controle, args.graine,
                              args.taux_manquants, args.lissage)
    afficher(resultats, args.taux_manquants)


if __name__ == "__main__":
    main()
