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

État au 8 décembre 2026 :

| Étape | État |
| --- | --- |
| 1. Inférence exacte | Faite et testée : concorde avec une énumération complète de la loi jointe sur les 243 combinaisons d’indices observés ou inconnus |
| 2. Échantillonnage de Gibbs | Fait : S et les indices inconnus sont retirés à tour de rôle. Sur 40 chaînes, l’erreur décroît en 1/√n (environ 1,2 point pour 1 000 tours) |
| 3. Population fictive | Faite (`population_3d/`, 1 000 pièces, 30 % d’indices masqués) |
| 4. Apprentissage | Fait sur pièces complètes (S connu), par comptage avec lissage de Laplace. Reste à faire sur `observations.csv`, où S est caché (EM ou Gibbs) |
| 5. Évaluation et décision | À faire. Les seuils de décision ne sont pas encore fixés |

Les 30 tests passent (`uv run pytest`).

### Utilisation

Le projet utilise [uv](https://docs.astral.sh/uv/) et Python 3.14.

```bash
# Exemples d’inférence exacte
uv run python -m prb.inference

# Gibbs comparé au calcul exact sur quelques requêtes
uv run python -m prb.gibbs_simplified

# Étude de convergence de Gibbs (tableau et graphiques dans figures/)
uv run python -m prb.convergence_gibbs_general

# Apprentissage des tables sur population_3d/verite.csv
uv run python -m prb.apprentissage

# Effet de la taille de la population et du lissage (tableau et graphiques)
uv run python -m prb.etude_apprentissage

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
| `src/prb/inference.py` | Inférence exacte : P(S \| indices) et toute probabilité du réseau |
| `src/prb/gibbs_simplified.py` | Échantillonnage de Gibbs |
| `src/prb/convergence_gibbs.py`, `convergence_gibbs_general.py` | Étude de convergence de Gibbs face au calcul exact |
| `src/prb/apprentissage.py` | Apprentissage des tables par comptage |
| `src/prb/etude_apprentissage.py` | Effet de la taille de la population et du lissage |
| `tests/` | Tests de l’inférence, de Gibbs et des études de convergence |
| `figures/` | Graphiques produits par les deux études |
| `population_3d/` | Exemple de population générée |
| `docs/pilotage/` | Graphe, tables de probabilités, rôle des programmes (`CODES.md`) et planning |
| `help/` | Glossaire des noms du code et aide-mémoire des commandes |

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
decision thresholds. Exact inference, Gibbs sampling (with a convergence
study), the generator and learning from complete data are implemented and
tested. Learning with the defect hidden, evaluation and decision thresholds
are still to do. See the French section above for commands.

The final submission will include this reproducible prototype and a
**report for non-specialists**.
