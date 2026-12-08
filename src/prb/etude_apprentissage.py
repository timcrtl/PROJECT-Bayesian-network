
from pathlib import Path
from random import Random
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import ScalarFormatter
from .apprentissage import estimer_tables
from .piece_generator import P_INDICE, P_SOUS_EXTRUSION_A_PRIORI, generate_pieces

TAILLES = [50, 100, 200, 500, 1000, 2000, 5000, 10_000]
TAILLES_TABLEAU = [50, 100, 1000, 10_000]    # lignes affichées dans le terminal
TAILLES_NUAGE = [100, 1000]                  # tailles montrées dans la figure des valeurs apprises
LISSAGES = [0, 1]
REPETITIONS = 30
NOMS = ["S", *P_INDICE]
DOSSIER_FIGURES = Path(__file__).resolve().parents[2] / "figures"
COULEURS = {0: "#2a78d6", 1: "#eb6834"}      # bleu = sans lissage, orange = avec lissage


def tirer_pieces(taille: int, graine: int) -> list[dict[str, int]]:
    """Population complète (S connu), sous la forme attendue par estimer_tables."""
    return [dict(zip(NOMS, complete[1:])) for complete, _ in generate_pieces(taille, graine)]


def aplatir(p_s: float, p_indice: dict[str, tuple[float, float]]) -> list[float]:
    """Les 11 probabilités dans un ordre fixe : P(S=1), puis (S=0, S=1) pour E, M, T, D, F."""
    return [p_s, *(p for couple in p_indice.values() for p in couple)]


VRAIES = aplatir(P_SOUS_EXTRUSION_A_PRIORI, P_INDICE)
LIBELLES = ["P(S=1)", *(f"{nom} | S={s}" for nom in P_INDICE for s in (0, 1))]


def etudier() -> dict[tuple[int, int], dict]:
    """Pour chaque (taille, lissage) : tables apprises sur chaque population, et nombre d'échecs.

    Une même population (même graine) sert aux deux lissages : seule la façon de compter change.
    """
    resultats = {(t, l): {"tables": [], "echecs": 0} for t in TAILLES for l in LISSAGES}
    for taille in TAILLES:
        for graine in range(REPETITIONS):
            pieces = tirer_pieces(taille, graine)
            for lissage in LISSAGES:
                case = resultats[(taille, lissage)]
                try:
                    case["tables"].append(aplatir(*estimer_tables(pieces, lissage)))
                except ZeroDivisionError:   # aucune pièce avec défaut : P(X | S=1) incalculable
                    case["echecs"] += 1
    return resultats


def ecarts(tables: list[list[float]]) -> list[float]:
    """Tous les écarts |appris − vrai|, pour toutes les populations et les 11 probabilités."""
    return [abs(appris - vrai) for table in tables for appris, vrai in zip(table, VRAIES)]


def afficher(resultats: dict) -> None:
    print(f"{REPETITIONS} populations par taille ; écarts en points de pourcentage.\n")
    print(f"{'taille':>7} {'lissage':>8} {'écart moyen':>12} {'pire écart':>11} "
          f"{'tables avec 0 ou 1':>19} {'échecs':>7}")
    for taille in TAILLES_TABLEAU:
        for lissage in LISSAGES:
            case = resultats[(taille, lissage)]
            liste = ecarts(case["tables"])
            certitudes = sum(any(v in (0.0, 1.0) for v in t) for t in case["tables"])
            print(f"{taille:>7} {lissage:>8} {100 * sum(liste) / len(liste):>11.1f}  "
                  f"{100 * max(liste):>10.1f}  {certitudes:>11}/{len(case['tables'])} "
                  f"{case['echecs']:>7}")


def tracer_ecart(resultats: dict) -> Path:
    """Écart moyen selon la taille, avec et sans lissage, sur échelles log."""
    fig, ax = plt.subplots(figsize=(7, 5))
    for lissage in LISSAGES:
        moyennes = [100 * sum(e := ecarts(resultats[(t, lissage)]["tables"])) / len(e) for t in TAILLES]
        ax.plot(TAILLES, moyennes, marker="o", lw=2, color=COULEURS[lissage],
                label="avec lissage (α=1)" if lissage else "sans lissage (α=0)")
    # Droite de pente −1/2 : ce que prédit la loi en 1/√n, calée sur le dernier point.
    e_fin = 100 * sum(e := ecarts(resultats[(TAILLES[-1], 1)]["tables"])) / len(e)
    ax.plot(TAILLES, [e_fin * (TAILLES[-1] / n) ** 0.5 for n in TAILLES], "k--", lw=1,
            label="pente 1/√n (référence)")
    ax.set_xscale("log")
    ax.set_yscale("log")
    for axe in (ax.xaxis, ax.yaxis):
        axe.set_major_formatter(ScalarFormatter())
    ax.yaxis.set_minor_formatter(ScalarFormatter())
    ax.set_xlabel("Nombre de pièces pour apprendre")
    ax.set_ylabel("Écart moyen appris − vrai (points de %)")
    ax.set_title(f"Apprentissage des 11 probabilités ({REPETITIONS} populations par point)")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend()
    fig.tight_layout()
    chemin = DOSSIER_FIGURES / "apprentissage_ecart.png"
    fig.savefig(chemin, dpi=150)
    return chemin


def tracer_valeurs(resultats: dict, lissage: int = 1) -> Path:
    """Pour chaque probabilité : les valeurs apprises (un point par population) et la vraie valeur."""
    rng = Random(0)   # petit décalage horizontal pour que les points ne se superposent pas
    fig, axes = plt.subplots(1, len(TAILLES_NUAGE), figsize=(12, 5), sharey=True)
    for ax, taille in zip(axes, TAILLES_NUAGE):
        tables = resultats[(taille, lissage)]["tables"]
        for i, vrai in enumerate(VRAIES):
            xs = [i + rng.uniform(-0.25, 0.25) for _ in tables]
            ax.scatter(xs, [100 * t[i] for t in tables], s=14, alpha=0.5,
                       color=COULEURS[lissage], label="valeur apprise (une population)" if i == 0 else None)
            ax.hlines(100 * vrai, i - 0.4, i + 0.4, color="black", lw=2,
                      label="vraie valeur" if i == 0 else None)
        ax.set_xticks(range(len(LIBELLES)), LIBELLES, rotation=45, ha="right")
        ax.set_title(f"{taille} pièces")
        ax.set_ylim(-3, 103)   # un peu de marge pour voir en entier les points à 0 % ou 100 %
        ax.grid(True, axis="y", alpha=0.3)
    axes[0].set_ylabel("Probabilité (%)")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center", ncol=2, frameon=False)
    fig.suptitle(f"Valeurs apprises sur {REPETITIONS} populations "
                 f"({'avec' if lissage else 'sans'} lissage)")
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    chemin = DOSSIER_FIGURES / f"apprentissage_valeurs_lissage{lissage}.png"
    fig.savefig(chemin, dpi=150)
    return chemin


def main() -> None:
    resultats = etudier()
    afficher(resultats)
    DOSSIER_FIGURES.mkdir(exist_ok=True)
    print("\nFigures enregistrées :")
    for chemin in (tracer_ecart(resultats), tracer_valeurs(resultats, 0), tracer_valeurs(resultats, 1)):
        print(f"  {chemin}")


if __name__ == "__main__":
    main()
