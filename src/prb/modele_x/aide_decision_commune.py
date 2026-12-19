"""Partie commune aux deux aides à la décision du X.

Les deux programmes ne diffèrent que par la façon d'obtenir une probabilité :

  - `aide_decision_comptage.py` apprend les tables par comptage sur des pièces,
    puis calcule exactement avec ces tables ;
  - `aide_decision_gibbs.py` estime chaque probabilité par une chaîne de Gibbs.

Tout le reste (questions, analyse, règle de décision, affichage) est ici. Une
méthode de calcul est une fonction `proba(requete, observations) -> float`.

Dans le X, le défaut est un nœud du réseau : P. On calcule donc directement
P(défaut | observations) = P(P=1 | observations), puis on applique la même
règle à deux seuils que les autres modèles (5 % et 80 %).
"""
import sys
from collections.abc import Callable
from ..modele_5_indices.decision import SEUIL_BAS, SEUIL_HAUT, decider

Proba = Callable[[dict[str, int], dict[str, int]], float]

# Variables que l'opérateur peut relever. P n'y figure pas : c'est le défaut
# que l'on cherche, pas une mesure. Le connaître réglerait la question.
LIBELLES = {
    "B": "Bobine de filament défectueuse",
    "V": "Vibrations de la structure",
    "M": "Alerte de la machine",
    "E": "Essai sous charge anormal",
}

CONSEILS = {
    "accepter": "Accepter la pièce au titre de ce contrôle.",
    "approfondir": "Approfondir le contrôle avant de décider.",
    "écarter": "Écarter la pièce du lot.",
}


def p_defaut(proba: Proba, observations: dict[str, int]) -> float:
    """P(P=1 | observations) : le défaut est le nœud P du réseau."""
    return proba({"P": 1}, observations)


def analyser(
    observations: dict[str, int],
    proba: Proba,
    seuil_bas: float = SEUIL_BAS,
    seuil_haut: float = SEUIL_HAUT,
) -> dict:
    """Calcule tout ce qu'affiche le programme pour une pièce.

    Renvoie un dictionnaire ::

      "p", "action" : probabilité de défaut et action conseillée ;
      "detail"      : {variable non relevée: P(variable = oui | observations)} ;
      "a_mesurer"   : pour chaque variable non relevée (hors P), {"variable", "p_oui",
                      "action_oui", "p_non", "action_non", "proba_changement"},
                      triée de la mesure la plus utile à la moins utile.
    """
    p = p_defaut(proba, observations)
    action = decider(p, seuil_bas, seuil_haut)
    inconnues = [v for v in LIBELLES if v not in observations]

    detail = {v: proba({v: 1}, observations) for v in inconnues}
    a_mesurer = []
    for nom in inconnues:
        p_oui = p_defaut(proba, {**observations, nom: 1})
        p_non = p_defaut(proba, {**observations, nom: 0})
        action_oui = decider(p_oui, seuil_bas, seuil_haut)
        action_non = decider(p_non, seuil_bas, seuil_haut)
        # Probabilité que la mesure fasse changer l'action conseillée.
        changement = ((detail[nom] if action_oui != action else 0)
                      + (1 - detail[nom] if action_non != action else 0))
        a_mesurer.append({"variable": nom, "p_oui": p_oui, "action_oui": action_oui,
                          "p_non": p_non, "action_non": action_non,
                          "proba_changement": changement})
    a_mesurer.sort(key=lambda m: m["proba_changement"], reverse=True)
    return {"p": p, "action": action, "detail": detail, "a_mesurer": a_mesurer}


def lire_observations(texte: str) -> dict[str, int]:
    """Lit « M=1,E=0 » en {"M": 1, "E": 0}. Les variables non citées restent inconnues."""
    observations = {}
    for morceau in filter(None, (m.strip() for m in texte.split(","))):
        nom, _, valeur = morceau.partition("=")
        nom = nom.strip().upper()
        if nom not in LIBELLES or valeur.strip() not in ("0", "1"):
            raise ValueError(f"« {morceau} » : attendu par exemple E=1 ou V=0 "
                             f"(variables {', '.join(LIBELLES)})")
        observations[nom] = int(valeur)
    return observations


def rapport(observations: dict[str, int], resultat: dict) -> str:
    """Met le résultat de `analyser` en phrases pour l'opérateur."""
    lignes = []
    if observations:
        lignes.append("Relevé sur la pièce :")
        for nom, valeur in observations.items():
            lignes.append(f"  {nom} · {LIBELLES[nom]:<36} {'oui' if valeur else 'non'}")
    else:
        lignes.append("Rien n'a été relevé : seules les fréquences habituelles sont connues.")

    if resultat["detail"]:
        lignes.append("")
        lignes.append("Ce que le réseau en déduit :")
        for nom, p in resultat["detail"].items():
            lignes.append(f"  {nom} · {LIBELLES[nom]:<36} {p:6.1%}")

    lignes.append("")
    lignes.append(f"Probabilité de défaut (P) : {resultat['p']:.1%}")
    lignes.append(f"Décision conseillée : {resultat['action'].upper()}. {CONSEILS[resultat['action']]}")
    lignes.append(f"(règle : accepter sous {SEUIL_BAS:.0%}, écarter à partir de {SEUIL_HAUT:.0%}, "
                  "approfondir entre les deux)")

    utiles = [m for m in resultat["a_mesurer"] if m["proba_changement"] > 0]
    if utiles:
        lignes.append("")
        lignes.append("Mesures qui pourraient changer la décision (la plus utile d'abord) :")
        for m in utiles:
            lignes.append(
                f"  {m['variable']} · {LIBELLES[m['variable']]:<36} "
                f"si oui {m['p_oui']:6.1%} → {m['action_oui']:<11} "
                f"si non {m['p_non']:6.1%} → {m['action_non']:<11} "
                f"(change la décision {m['proba_changement']:.0%} du temps)")
    elif resultat["a_mesurer"]:
        lignes.append("")
        lignes.append("Aucune mesure supplémentaire, faite seule, ne changerait la décision.")
    return "\n".join(lignes)


def demander(question: str) -> str:
    try:
        return input(question).strip().lower()
    except EOFError:
        print()
        sys.exit(0)


def questionner() -> dict[str, int]:
    """Pose une question par variable : o (oui), n (non) ou Entrée (inconnu)."""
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


def session(proba: Proba) -> None:
    """Boucle interactive : une pièce après l'autre, avec mesures complémentaires possibles."""
    numero = 1
    while True:
        print(f"\n=== Pièce {numero} ===")
        observations = questionner()
        while True:
            resultat = analyser(observations, proba)
            print()
            print(rapport(observations, resultat))
            utiles = [m["variable"] for m in resultat["a_mesurer"] if m["proba_changement"] > 0]
            if not utiles:
                break
            reponse = demander(f"\nAjouter une mesure ? (variable et résultat, ex. « {utiles[0]}=1 », "
                               "Entrée pour terminer la pièce) ").upper()
            if not reponse:
                break
            try:
                observations.update(lire_observations(reponse))
            except ValueError as erreur:
                print(f"  {erreur}")
        if demander("\nContrôler une autre pièce ? [o/n] ") not in ("o", "oui"):
            return
        numero += 1


def lancer(proba: Proba, observations: dict[str, int] | None, titre: str) -> None:
    """Réponse directe si des observations sont données, sinon session interactive."""
    if observations is not None:
        print(rapport(observations, analyser(observations, proba)))
        return
    print(titre)
    print("Pour chaque variable, répondre o (oui), n (non) ou Entrée si elle n'a pas été mesurée.")
    session(proba)
