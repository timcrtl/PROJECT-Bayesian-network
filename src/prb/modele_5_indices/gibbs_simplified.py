from random import Random
from .inference import p_sous_extrusion_sachant, probabilite_exacte
from .piece_generator import P_INDICE, P_SOUS_EXTRUSION_A_PRIORI


def tirer_s(indices: dict[str, int], rng: Random,
            p_s: float = P_SOUS_EXTRUSION_A_PRIORI,
            p_indice: dict[str, tuple[float, float]] = P_INDICE) -> int:
    p = p_sous_extrusion_sachant(indices, p_s, p_indice)  # P(S=1 | valeur actuelle des 5 indices)
    return int(rng.random() < p)


def tirer_indice(nom: str, s: int, rng: Random,
                 p_indice: dict[str, tuple[float, float]] = P_INDICE) -> int:
    p = p_indice[nom][s]  # P(nom = 1 | S = s), lu dans P_INDICE[nom] par défaut
    return int(rng.random() < p)  # 1 si rng.random() < p, sinon 0


def gibbs(
    requete: dict[str, int],
    observations: dict[str, int],
    n_iterations: int,
    burn_in: int,
    rng: Random,
    p_s: float = P_SOUS_EXTRUSION_A_PRIORI,
    p_indice: dict[str, tuple[float, float]] = P_INDICE,
) -> float:
    """Estime P(requete | observations) par échantillonnage de Gibbs.

    requete et observations peuvent porter sur S et sur les indices.
    Exemple : gibbs({"T": 1}, {"E": 1, "M": 1}, ...) estime P(T=1 | E=1, M=1).
    Par défaut les tables sont celles du générateur ; on peut passer des tables
    apprises (même format que dans inference.p_sous_extrusion_sachant).
    """
    inconnus = [nom for nom in P_INDICE if nom not in observations]  # ex. T, D, F
    etat = {"S": 0, **{nom: 0 for nom in inconnus}, **observations}  # départ arbitraire

    compteur = 0
    for t in range(n_iterations):
        if "S" not in observations:  # 1) S sachant les 5 indices actuels
            etat["S"] = tirer_s({nom: etat[nom] for nom in P_INDICE}, rng, p_s, p_indice)
        for nom in inconnus:  # 2) chaque indice inconnu sachant ce S
            etat[nom] = tirer_indice(nom, etat["S"], rng, p_indice)
        if t >= burn_in and all(etat[v] == x for v, x in requete.items()):
            compteur += 1  # 3) l'état actuel satisfait la requête
    return compteur / (n_iterations - burn_in)


if __name__ == "__main__":
    exemples = [
        ({"S": 1}, {"E": 1, "M": 1}),  # défaut sachant deux indices
        ({"T": 1}, {"E": 1, "M": 1}),  # un indice non mesuré sachant deux autres
        ({"F": 1}, {"S": 1}),          # indice sachant le défaut : 70 % (CPT)
        ({"S": 1, "T": 1}, {"F": 1}),  # probabilité jointe sachant un indice
    ]
    for requete, obs in exemples:
        estimation = gibbs(requete, obs, n_iterations=50000, burn_in=1000, rng=Random(0))
        exact = probabilite_exacte(requete, obs)
        print(f"P({requete} | {obs}) : Gibbs {estimation:.2%}   Exact {exact:.2%}")
