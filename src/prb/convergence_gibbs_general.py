"""Étude de convergence de Gibbs pour plusieurs requêtes, avec graphiques.

Version généralisée de convergence_gibbs.py : même démarche (plusieurs chaînes
par longueur, écart moyen à l'exact), mais pour une liste de requêtes, et
avec deux figures enregistrées dans PROJECT/figures/.

Lancer depuis PROJECT :  uv run python -m prb.convergence_gibbs_general
"""

from pathlib import Path
from random import Random
from statistics import mean
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import ScalarFormatter
from .gibbs_simplified import gibbs
from .inference import probabilite_exacte

# (libellé du graphique, requête, observations)
CAS = [
    ("P(S=1 | E=1, M=1)", {"S": 1}, {"E": 1, "M": 1}),
    ("P(S=1 | aucune observation)", {"S": 1}, {}),
    ("P(S=1 | 5 indices observés)", {"S": 1}, {"E": 1, "M": 1, "T": 0, "D": 1, "F": 0}),
    ("P(T=1 | E=1, M=1)", {"T": 1}, {"E": 1, "M": 1}),
    ("P(S=1, T=1 | F=1)", {"S": 1, "T": 1}, {"F": 1}),
]
LONGUEURS = [1_000, 3_000, 10_000, 30_000, 100_000]
GRAINES = list(range(40))
BURN_IN = 100
DOSSIER_FIGURES = Path(__file__).resolve().parents[2] / "figures"


def estimations(requete, observations, n_iterations, graines, burn_in):
    """Une chaîne de Gibbs par graine ; renvoie la liste des estimations."""
    return [
        gibbs(requete, observations, n_iterations=n_iterations, burn_in=burn_in, rng=Random(g))
        for g in graines
    ]


def etudier(requete, observations):
    """Pour chaque longueur, renvoie (longueur, moyenne, écart moyen à l'exact, écart × racine(n))."""
    exact = probabilite_exacte(requete, observations)
    lignes = []
    for n in LONGUEURS:
        liste = estimations(requete, observations, n, GRAINES, BURN_IN)
        ecart_moyen_a_l_exact = mean(abs(e - exact) for e in liste)
        lignes.append((n, mean(liste), ecart_moyen_a_l_exact, ecart_moyen_a_l_exact * (n - BURN_IN) ** 0.5))
    return exact, lignes


def tracer(resultats):
    """Figure 1 : écart moyen selon la longueur (échelles log). Figure 2 : écart × racine(n)."""
    DOSSIER_FIGURES.mkdir(exist_ok=True)

    fig, ax = plt.subplots(figsize=(7, 5))
    for libelle, (_, lignes) in resultats.items():
        ax.plot([l[0] for l in lignes], [l[2] * 100 for l in lignes], marker="o", label=libelle)
    # Droite de référence de pente -1/2 : ce que prédit la loi en 1/racine(n).
    n0, e0 = LONGUEURS[0], next(iter(resultats.values()))[1][0][2] * 100
    ax.plot(LONGUEURS, [e0 * (n0 / n) ** 0.5 for n in LONGUEURS], "k--", label="pente 1/√n (référence)")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.yaxis.set_major_formatter(ScalarFormatter())  # « 2 » plutôt que « 2×10⁰ »
    ax.yaxis.set_minor_formatter(ScalarFormatter())
    ax.set_xlabel("Longueur de la chaîne (tours)")
    ax.set_ylabel("Écart moyen à l'exact (points de %)")
    ax.set_title(f"Convergence de Gibbs ({len(GRAINES)} chaînes par point)")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(DOSSIER_FIGURES / "convergence_gibbs_ecart.png", dpi=150)

    fig, ax = plt.subplots(figsize=(7, 5))
    for libelle, (_, lignes) in resultats.items():
        ax.plot([l[0] for l in lignes], [l[3] for l in lignes], marker="o", label=libelle)
    ax.set_xscale("log")
    ax.set_ylim(bottom=0)
    ax.set_xlabel("Longueur de la chaîne (tours)")
    ax.set_ylabel("Écart moyen × √n")
    ax.set_title("Une courbe plate confirme la loi en 1/√n")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(DOSSIER_FIGURES / "convergence_gibbs_constante.png", dpi=150)


if __name__ == "__main__":
    resultats = {}
    for libelle, requete, observations in CAS:
        exact, lignes = etudier(requete, observations)
        resultats[libelle] = (exact, lignes)
        print(f"\n{libelle}   exact : {exact:.2%}")
        print(f"{'longueur':>8} {'moyenne':>9} {'écart moyen':>12} {'écart x racine(n)':>18}")
        for n, moyenne, ecart, produit in lignes:
            print(f"{n:>8} {moyenne:>9.2%} {ecart:>12.2%} {produit:>18.3f}")

    tracer(resultats)
    print(f"\nFigures enregistrées dans {DOSSIER_FIGURES}")
