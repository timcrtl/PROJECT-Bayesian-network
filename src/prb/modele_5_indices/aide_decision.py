"""Aide à la décision pour une pièce imprimée en 3D.

L'opérateur indique ce qu'il a relevé sur la pièce : pour chaque indice,
oui, non ou inconnu (non mesuré). Le programme répond :

  - la probabilité de sous-extrusion P(S=1 | indices relevés) ;
  - l'action conseillée (accepter, approfondir le contrôle, écarter) ;
  - le poids de chaque indice relevé dans ce résultat ;
  - pour chaque indice non mesuré, ce que deviendrait la décision s'il était
    mesuré, afin de savoir quelle mesure faire en priorité.

Utilisation ::

  uv run -m prb.modele_5_indices.aide_decision                    # questions une à une
  uv run -m prb.modele_5_indices.aide_decision --indices E=1,M=0  # réponse directe
  uv run -m prb.modele_5_indices.aide_decision --tables src/prb/modele_5_indices/population_3d/verite.csv
                                                 # tables apprises sur des pièces
"""
import argparse
import sys
from .apprentissage import apprendre_tables
from .decision import SEUIL_BAS, SEUIL_HAUT, decider
from .inference import p_sous_extrusion_sachant
from .piece_generator import P_INDICE, P_SOUS_EXTRUSION_A_PRIORI

LIBELLES = {
    "E": "Espaces visibles entre les lignes",
    "M": "Masse sous la limite basse",
    "T": "Paroi trop mince",
    "D": "Détail imprimé trop étroit",
    "F": "Fléchissement excessif sous charge",
}

CONSEILS = {
    "accepter": "Accepter la pièce au titre de ce contrôle.",
    "approfondir": "Approfondir le contrôle avant de décider.",
    "écarter": "Écarter la pièce du lot.",
}


def facteur(nom: str, valeur: int, p_indice: dict[str, tuple[float, float]]) -> float:
    """Rapport de vraisemblance P(X=valeur | S=1) / P(X=valeur | S=0).

    C'est le nombre par lequel l'indice multiplie les chances de défaut
    (rapport « défectueuse contre bonne »), quel que soit le reste.
    """
    q0, q1 = p_indice[nom]
    return q1 / q0 if valeur == 1 else (1 - q1) / (1 - q0)


def analyser(
    observations: dict[str, int],
    p_s: float = P_SOUS_EXTRUSION_A_PRIORI,
    p_indice: dict[str, tuple[float, float]] = P_INDICE,
    seuil_bas: float = SEUIL_BAS,
    seuil_haut: float = SEUIL_HAUT,
) -> dict:
    """Calcule tout ce qu'affiche le programme pour une pièce.

    Renvoie un dictionnaire ::

      "p", "action" : probabilité de défaut et action conseillée ;
      "facteurs"    : {indice relevé: rapport de vraisemblance} ;
      "a_mesurer"   : liste, pour chaque indice inconnu, de
                      {"indice", "p_oui", "action_oui", "p_non", "action_non",
                       "proba_changement"}, triée du plus au moins utile.
    """
    p = p_sous_extrusion_sachant(observations, p_s, p_indice)
    action = decider(p, seuil_bas, seuil_haut)

    a_mesurer = []
    for nom in p_indice:
        if nom in observations:
            continue
        q0, q1 = p_indice[nom]
        p_x_oui = p * q1 + (1 - p) * q0     # P(X=1 | ce qui est déjà relevé)
        p_oui = p_sous_extrusion_sachant({**observations, nom: 1}, p_s, p_indice)
        p_non = p_sous_extrusion_sachant({**observations, nom: 0}, p_s, p_indice)
        action_oui = decider(p_oui, seuil_bas, seuil_haut)
        action_non = decider(p_non, seuil_bas, seuil_haut)
        # Probabilité que la mesure fasse changer l'action conseillée.
        changement = (p_x_oui if action_oui != action else 0) + (1 - p_x_oui if action_non != action else 0)
        a_mesurer.append({"indice": nom, "p_oui": p_oui, "action_oui": action_oui,
                          "p_non": p_non, "action_non": action_non,
                          "proba_changement": changement})
    a_mesurer.sort(key=lambda m: m["proba_changement"], reverse=True)

    return {"p": p, "action": action,
            "facteurs": {nom: facteur(nom, v, p_indice) for nom, v in observations.items()},
            "a_mesurer": a_mesurer}


def lire_indices(texte: str) -> dict[str, int]:
    """Lit « E=1,M=0 » en {"E": 1, "M": 0}. Les indices non cités restent inconnus."""
    observations = {}
    for morceau in filter(None, (m.strip() for m in texte.split(","))):
        nom, _, valeur = morceau.partition("=")
        nom = nom.strip().upper()
        if nom not in LIBELLES or valeur.strip() not in ("0", "1"):
            raise ValueError(f"« {morceau} » : attendu par exemple E=1 ou M=0 (indices {', '.join(LIBELLES)})")
        observations[nom] = int(valeur)
    return observations


def rapport(observations: dict[str, int], resultat: dict) -> str:
    """Met le résultat de `analyser` en phrases pour l'opérateur."""
    lignes = []
    if observations:
        lignes.append("Indices relevés :")
        for nom, valeur in observations.items():
            f = resultat["facteurs"][nom]
            effet = (f"multiplie les chances de défaut par {f:.1f}" if f >= 1
                     else f"divise les chances de défaut par {1 / f:.1f}")
            lignes.append(f"  {nom} · {LIBELLES[nom]:<36} {'oui' if valeur else 'non':<4} → {effet}")
    else:
        lignes.append("Aucun indice relevé : seule la fréquence habituelle du défaut est connue.")

    lignes.append("")
    lignes.append(f"Probabilité de sous-extrusion : {resultat['p']:.1%}")
    lignes.append(f"Décision conseillée : {resultat['action'].upper()}. {CONSEILS[resultat['action']]}")
    lignes.append(f"(règle : accepter sous {SEUIL_BAS:.0%}, écarter à partir de {SEUIL_HAUT:.0%}, "
                  "approfondir entre les deux)")

    utiles = [m for m in resultat["a_mesurer"] if m["proba_changement"] > 0]
    if utiles:
        lignes.append("")
        lignes.append("Mesures qui pourraient changer la décision (la plus utile d'abord) :")
        for m in utiles:
            lignes.append(
                f"  {m['indice']} · {LIBELLES[m['indice']]:<36} "
                f"si oui {m['p_oui']:6.1%} → {m['action_oui']:<11} "
                f"si non {m['p_non']:6.1%} → {m['action_non']:<11} "
                f"(change la décision {m['proba_changement']:.0%} du temps)")
    elif resultat["a_mesurer"]:
        lignes.append("")
        lignes.append("Aucun indice manquant, mesuré seul, ne ferait changer la décision.")
    return "\n".join(lignes)


def demander(question: str) -> str:
    try:
        return input(question).strip().lower()
    except EOFError:
        print()
        sys.exit(0)


def questionner() -> dict[str, int]:
    """Pose une question par indice : o (oui), n (non) ou Entrée (inconnu)."""
    observations = {}
    for nom, libelle in LIBELLES.items():
        while True:
            reponse = demander(f"  {nom} · {libelle} ? [o/n, Entrée = non mesuré] ")
            if reponse in ("", "?"):
                break
            if reponse in ("o", "oui", "1"):
                observations[nom] = 1
                break
            if reponse in ("n", "non", "0"):
                observations[nom] = 0
                break
            print("    Répondre o, n ou Entrée.")
    return observations


def session(p_s: float, p_indice: dict[str, tuple[float, float]]) -> None:
    """Boucle interactive : une pièce après l'autre, avec mesures complémentaires possibles."""
    numero = 1
    while True:
        print(f"\n=== Pièce {numero} ===")
        observations = questionner()
        while True:
            resultat = analyser(observations, p_s, p_indice)
            print()
            print(rapport(observations, resultat))
            utiles = [m["indice"] for m in resultat["a_mesurer"] if m["proba_changement"] > 0]
            if not utiles:
                break
            reponse = demander(f"\nAjouter une mesure ? (indice et résultat, ex. « {utiles[0]}=1 », "
                               "Entrée pour terminer la pièce) ").upper()
            if not reponse:
                break
            try:
                observations.update(lire_indices(reponse))
            except ValueError as erreur:
                print(f"  {erreur}")
        if demander("\nContrôler une autre pièce ? [o/n] ") not in ("o", "oui"):
            return
        numero += 1


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--indices", help="Indices relevés, ex. E=1,M=0 (les autres sont inconnus)")
    parser.add_argument("--tables", help="Fichier verite.csv : utiliser des tables apprises "
                                         "plutôt que les tables de référence")
    args = parser.parse_args()

    p_s, p_indice = P_SOUS_EXTRUSION_A_PRIORI, P_INDICE
    if args.tables:
        p_s, p_indice = apprendre_tables(args.tables)
        print(f"Tables apprises sur {args.tables} (lissage 1).")

    if args.indices is not None:
        try:
            observations = lire_indices(args.indices)
        except ValueError as erreur:
            parser.error(str(erreur))
        print(rapport(observations, analyser(observations, p_s, p_indice)))
        return

    print("Aide à la décision : sous-extrusion d'une pièce imprimée en 3D")
    print("Pour chaque indice, répondre o (oui), n (non) ou Entrée s'il n'a pas été mesuré.")
    session(p_s, p_indice)


if __name__ == "__main__":
    main()
