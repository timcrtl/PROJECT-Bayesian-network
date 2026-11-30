# Réseaux bayésiens pour le contrôle qualité en impression 3D · Bayesian networks for 3D-printing quality control

## Français

Ce projet de recherche étudie comment un réseau bayésien peut aider à décider
du sort d’une pièce imprimée en 3D. À partir d’indices relevés sur une pièce
terminée, le réseau estime la probabilité qu’elle présente une
**sous-extrusion**. Cette probabilité oriente ensuite trois actions :
**accepter** la pièce, **approfondir le contrôle** ou l’**écarter** du lot.
Toutes les données sont fictives.

### Le modèle

```mermaid
flowchart TD
    S["S · Sous-extrusion"]
    S --> E["E · Espaces visibles entre les lignes"]
    S --> M["M · Masse sous la limite basse"]
    S --> T["T · Paroi trop mince"]
    S --> D["D · Détail imprimé trop étroit"]
    S --> F["F · Fléchissement excessif sous charge"]
```

Les six variables sont binaires (0 = non, 1 = oui). Le modèle suppose que les
cinq indices sont indépendants les uns des autres une fois que l’on sait si le
défaut est présent. Un indice non mesuré est simplement laissé inconnu.
Le [graphe](docs/pilotage/GRAPH.md) et les
[tables de probabilités](docs/pilotage/CPT.md) détaillent le modèle.

### Démarche

1. **Inférence exacte** : calculer P(S | indices observés) avec la règle de Bayes.
2. **Échantillonnage de Gibbs** : estimer la même probabilité par simulation
   et la comparer au calcul exact.
3. **Population fictive** : un réseau générateur tire des pièces complètes
   (`verite.csv`) et leurs observations partielles (`observations.csv`).
4. **Apprentissage** : estimer les tables de probabilités par comptage sur les
   pièces simulées, puis les comparer à celles du générateur.
5. **Évaluation et décision** : mesurer la qualité des probabilités prédites
   sur une population indépendante et fixer les seuils de décision.

État actuel : les étapes 1 et 3 sont implémentées. L’inférence exacte est
vérifiée par des tests : elle concorde avec une énumération complète de la loi
jointe sur les 243 combinaisons d’indices observés ou inconnus. Les étapes 2,
4 et 5 sont à réaliser. Les seuils de décision ne sont pas encore fixés.

### Utilisation

Le projet utilise [uv](https://docs.astral.sh/uv/) et Python 3.14.

```bash
# Exemples d’inférence exacte
uv run python -m prb.inference

# Lancer les tests
uv run pytest

# Générer 1 000 pièces dont chaque indice est masqué avec une probabilité de 30 %
uv run python -m prb.piece_generator population --taille 1000 --graine 42 --taux-manquants 0.3
```

Le dossier de sortie ne doit pas exister. Il contient `verite.csv` (défaut et
indices) et `observations.csv` (indices seulement, valeurs manquantes vides).

### Contenu du dépôt

| Chemin | Rôle |
| --- | --- |
| `src/prb/piece_generator.py` | Réseau générateur de la population fictive |
| `src/prb/inference.py` | Inférence exacte de la probabilité de sous-extrusion |
| `tests/` | Tests de l’inférence exacte (`uv run pytest`) |
| `population_3d/` | Exemple de population générée |
| `docs/pilotage/` | Graphe, tables de probabilités et planning |
| `src/prb/__init__.py`, `10v.py`, `joint_distribution.py` | Exercices antérieurs sur un exemple en maternité, conservés pour mémoire |

Le rendu final comprendra ce prototype reproductible et un **rapport
pédagogique** destiné aux non-spécialistes.

## English

This research project studies how a Bayesian network can support the decision
on a 3D-printed part. From clues measured on a finished part, the network
estimates the probability of **under-extrusion**. That probability drives
three actions: **accept** the part, **inspect further** or **reject** it from
the batch. All data is synthetic.

The network has one hidden defect `S` and five binary clues (`E` visible gaps
between lines, `M` low mass, `T` thin wall, `D` narrow detail, `F` excessive
deflection under load), assumed conditionally independent given `S`.

The work proceeds from exact inference, to Gibbs sampling compared against it,
to a synthetic population drawn from a generator network, to learning the
conditional probability tables by counting, and finally to evaluation and
decision thresholds. Exact inference and the generator are implemented; the
other steps are in progress. See the French section above for commands.

The final submission will include this reproducible prototype and a
**report for non-specialists**.
