from random import Random
from .gibbs_simplified import gibbs
from .inference import probabilite_exacte
from statistics import mean, stdev

REQUETE = {"S": 1}
OBSERVATIONS = {"E": 1, "M": 1}


def estimations(n_iterations: int, graines: list[int], burn_in: int) -> list[float]:
    """Lance une chaîne de Gibbs par graine et renvoie la liste des estimations."""
    resultats = []
    for graine in graines:
        rng = Random(graine)
        estimation = gibbs(REQUETE, OBSERVATIONS, n_iterations=n_iterations, burn_in=burn_in, rng=rng)
        resultats.append(estimation)
    return resultats


if __name__ == "__main__":
    exact = probabilite_exacte(REQUETE, OBSERVATIONS)
    liste = estimations(n_iterations=1000, graines=list(range(10)), burn_in=100)
    for graine, e in enumerate(liste):
        ecart = e - exact
        print(f"graine {graine} : {e:.2%}   (écart {ecart:+.2%})")

    moyenne = mean(liste)
    ecart_type = stdev(liste)
    erreur_moyenne = mean(abs(e - exact) for e in liste)
    print(f"moyenne {moyenne:.2%}   erreur moyenne {erreur_moyenne:.2%}   écart-type {ecart_type:.2%}   exact {exact:.2%}")
