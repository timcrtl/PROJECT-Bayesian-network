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
    graines = list(range(40))
    print(f"Valeur exacte : {exact:.2%}")
    burn_in = 100
    print(f"{'longueur':>8} {'moyenne':>13}  {'écart moyen à l’exact':>21}   {'écart-type':>10}   {'écart x racine(n)':>17}")

    for n_iterations in [1_000, 3_000, 10_000, 30_000, 100_000]:
        liste = estimations(n_iterations=n_iterations, graines=graines, burn_in=burn_in)
        ecart_moyen_a_l_exact = mean(abs(e - exact) for e in liste)
        n_comptes = n_iterations - burn_in
        produit = ecart_moyen_a_l_exact * (n_comptes ** 0.5)
        ecart_type = stdev(liste)
        moyenne = mean(liste)
        print(f"{n_iterations:>8} {moyenne:>13.2%}  {ecart_moyen_a_l_exact:>21.2%}   {ecart_type:>10.2%}   {produit:>17.3f}")