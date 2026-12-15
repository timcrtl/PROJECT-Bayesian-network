from itertools import product

from .piece_generator import P_INDICE, P_SOUS_EXTRUSION_A_PRIORI

def p_sous_extrusion_sachant(
    observations: dict[str, int],
    p_s: float = P_SOUS_EXTRUSION_A_PRIORI,
    p_indice: dict[str, tuple[float, float]] = P_INDICE,
) -> float:
    """Calcule P(S=1 | observations) par la règle de Bayes.

    Les indices absents de `observations` sont inconnus : ils sont marginalisés,
    ce qui revient à les ignorer grâce à l'indépendance conditionnelle sachant S.
    Par défaut, les tables sont celles du générateur ; on peut passer des tables
    apprises (même format que P_INDICE : (P(X=1|S=0), P(X=1|S=1))).
    """
    p_s_et_observations = p_s
    p_non_s_et_observations = 1 - p_s

    for indice, valeur in observations.items():
        if indice not in p_indice:
            raise ValueError(f"Indice inconnu : {indice} (attendus : {', '.join(p_indice)})")
        if valeur not in (0,1):
            raise ValueError(f"Valeur de l'indice {indice} doit être 0 ou 1, mais a été {valeur}")

        p_x_sachant_non_s, p_x_sachant_s = p_indice[indice] #cette ligne récupère les probabilités conditionnelles de l'indice donné en fonction de la présence ou de l'absence de sous-extrusion.
        if valeur == 0: 
            p_non_x_sachant_non_s = 1 - p_x_sachant_non_s
            p_non_x_sachant_s = 1 - p_x_sachant_s
            p_s_et_observations *= p_non_x_sachant_s
            p_non_s_et_observations *= p_non_x_sachant_non_s
            #ces lignes mettent à jour les probabilités jointes en multipliant par la probabilité de l'indice donné étant absent, conditionnellement à la présence ou à l'absence de sous-extrusion. 

        else: 
            p_s_et_observations *= p_x_sachant_s
            p_non_s_et_observations *= p_x_sachant_non_s
            #ces lignes mettent à jour les probabilités jointes en multipliant par la probabilité de l'indice donné étant présent, conditionnellement à la présence ou à l'absence de sous-extrusion.

    p_observations = p_s_et_observations + p_non_s_et_observations
    if p_observations == 0:
        raise ValueError("Observations impossibles avec ces tables : P(observations) = 0")
    p_s_et_observations /= p_observations
    return p_s_et_observations

def probabilite_exacte(requete: dict[str, int], observations: dict[str, int]) -> float:
    """Calcule P(requete | observations) pour n'importe quelles variables (S compris).

    Exemple : probabilite_exacte({"T": 1}, {"E": 1, "M": 1}) = P(T=1 | E=1, M=1).
    Méthode : on additionne la loi jointe sur les 2^6 = 64 configurations.
    """
    noms = ["S", *P_INDICE]
    numerateur = denominateur = 0.0
    for valeurs in product((0, 1), repeat=len(noms)):
        config = dict(zip(noms, valeurs))
        if any(config[v] != x for v, x in observations.items()):
            continue  # incompatible avec ce qu'on sait
        s = config["S"]
        p = P_SOUS_EXTRUSION_A_PRIORI if s else 1 - P_SOUS_EXTRUSION_A_PRIORI
        for nom in P_INDICE:
            q = P_INDICE[nom][s]
            p *= q if config[nom] else 1 - q
        denominateur += p
        if all(config[v] == x for v, x in requete.items()):
            numerateur += p
    return numerateur / denominateur


if __name__ == "__main__":

    print(f"P(S=1) = {P_SOUS_EXTRUSION_A_PRIORI:.2%}")
    print(f"P(S=0) = {1 - P_SOUS_EXTRUSION_A_PRIORI:.2%}")
    
    observations = {"E": 1, "M": 1, "T": 1, "D": 1, "F": 1}
    p_s_sachant_observations = p_sous_extrusion_sachant(observations)
    print(f"P(S=1 | E=1, M=1, T=1, D=1, F=1) = {p_s_sachant_observations:.2%}")

    observations = {"E": 0, "M": 0, "T": 0, "D": 0, "F": 0}
    p_s_sachant_observations = p_sous_extrusion_sachant(observations)
    print(f"P(S=1 | E=0, M=0, T=0 , D=0, F=0) = {p_s_sachant_observations:.2%}")

    observations = {"E": 1, "M": 1}
    p_s_sachant_observations = p_sous_extrusion_sachant(observations)
    print(f"P(S=1 | E=1, M=1) = {p_s_sachant_observations:.2%}")

    print(f"P(S=1) = {P_SOUS_EXTRUSION_A_PRIORI:.2%}")

