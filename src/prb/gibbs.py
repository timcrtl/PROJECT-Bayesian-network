from random import Random

from .inference import probabilite_sous_extrusion


def tirer_s(indices: dict[str, int], rng: Random) -> int:
    p = probabilite_sous_extrusion(indices)  # P(S=1 | valeur actuelle des 5 indices)
    if rng.random() < p:  # vrai dans une proportion p des tirages
        return 1
    return 0

if __name__ == "__main__":
    etat ={"E": 1, "M": 1, "T": 0, "D": 1, "F": 0}
    rng = Random(0)
    n = 100000

    nombre_de_1 = 0
    for _ in range(n):
        nombre_de_1 += tirer_s(etat, rng)

    print(f"Proportion de S=1 : {nombre_de_1 / n:.2%}  (attendu environ 76,4 %)")
