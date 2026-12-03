from random import Random
from .inference import p_sous_extrusion_sachant
from .piece_generator import P_INDICE


def tirer_s(indices: dict[str, int], rng: Random) -> int:
    p = p_sous_extrusion_sachant(indices)  # P(S=1 | valeur actuelle des 5 indices)
    return int(rng.random() < p)


def tirer_indice(nom: str, s: int, rng: Random) -> int:
    p = P_INDICE[nom][s]  # P(nom = 1 | S = s), lu dans P_INDICE[nom]
    return int(rng.random() < p)  # 1 si rng.random() < p, sinon 0

if __name__ == "__main__":
    rng = Random(42)
    n = 100_000
    etat = {"E": 1, "M": 1, "T": 1, "D": 1, "F": 1}

    print("Un tirage de S :", tirer_s(etat, rng))
    print("Un tirage de T :", tirer_indice("T", 1, rng))

    print(f"Moyenne de tirer_s      : {sum(tirer_s(etat, rng) for _ in range(n)) / n:.2%}   (exact : {p_sous_extrusion_sachant(etat):.2%})")
    print(f"Moyenne de tirer_indice P(T∣S=1): {sum(tirer_indice('T', 1, rng) for _ in range(n)) / n:.2%}   (attendu : 65 %)")
    print(f"Moyenne de tirer_indice P(E∣S=1): {sum(tirer_indice('E', 1, rng) for _ in range(n)) / n:.2%}   (attendu : 75 %)")
    print(f"Moyenne de tirer_indice P(M∣S=1): {sum(tirer_indice('M', 1, rng) for _ in range(n)) / n:.2%}   (attendu : 80 %)")
    print(f"Moyenne de tirer_indice P(D∣S=1): {sum(tirer_indice('D', 1, rng) for _ in range(n)) / n:.2%}   (attendu : 55 %)")
    print(f"Moyenne de tirer_indice P(F∣S=1): {sum(tirer_indice('F', 1, rng) for _ in range(n)) / n:.2%}   (attendu : 70 %)")