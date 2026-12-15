# Comprendre les réseaux bayésiens, illustrés par l’impression 3D · Understanding Bayesian networks, illustrated with 3D printing

## Français

### But du projet

Ce projet a pour but de **comprendre comment fonctionne un réseau bayésien** :
comment il représente des liens de cause à effet entre variables, comment il
calcule une probabilité à partir d’observations (inférence), comment on
l’approche par simulation (échantillonnage de Gibbs) et comment on retrouve
ses probabilités à partir de données (apprentissage).

Le contrôle qualité en impression 3D n’est qu’un **exemple pour illustrer**
ces notions. Il a été choisi parce qu’il est concret et assez petit pour tout
calculer et tout vérifier. Le projet ne cherche pas à produire un outil de
contrôle réel : toutes les données et toutes les probabilités sont fictives.

### L’exemple

Un opérateur contrôle une pièce imprimée en 3D terminée. À partir d’indices
relevés sur la pièce, le réseau estime la probabilité qu’elle présente une
**sous-extrusion** (pas assez de matière déposée). Cette probabilité peut
ensuite orienter trois actions : **accepter** la pièce, **approfondir le
contrôle** ou l’**écarter** du lot.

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

État au 15 décembre 2026 (modèle à cinq indices terminé) :

| Étape | État |
| --- | --- |
| 1. Inférence exacte | Faite et testée : concorde avec une énumération complète de la loi jointe sur les 243 combinaisons d’indices observés ou inconnus |
| 2. Échantillonnage de Gibbs | Fait : S et les indices inconnus sont retirés à tour de rôle. Sur 40 chaînes, l’erreur décroît en 1/√n (environ 1,2 point pour 1 000 tours). Validé aussi par comptage dans une population de 200 000 pièces (`comptage.py`) |
| 3. Population fictive | Faite (`population_3d/`, 1 000 pièces, 30 % d’indices masqués) |
| 4. Apprentissage | Fait sur pièces complètes (S connu), par comptage avec lissage de Laplace. Reste à faire sur `observations.csv`, où S est caché (EM ou Gibbs) |
| 5. Évaluation et décision | Décision faite (`decision.py`) : seuils 5 % et 80 %, tirés de coûts fictifs. Démonstration de bout en bout (`demo.py`) : apprentissage sur une population, décision sur une population de contrôle indépendante. Programme d'aide à la décision pour l'opérateur (`aide_decision.py`) |

Les 90 tests passent (`uv run pytest`).

### Utilisation

Le projet utilise [uv](https://docs.astral.sh/uv/) et Python 3.14.

```bash
# Aide à la décision : l'opérateur indique les indices relevés sur sa pièce
uv run python -m prb.aide_decision
uv run python -m prb.aide_decision --indices E=1,M=0
uv run python -m prb.aide_decision --tables population_3d/verite.csv   # tables apprises

# Exemples d’inférence exacte
uv run python -m prb.inference

# Gibbs comparé au calcul exact sur quelques requêtes
uv run python -m prb.gibbs_simplified

# Calcul exact, comptage dans une population générée et Gibbs, côte à côte
uv run python -m prb.comptage

# Étude de convergence de Gibbs (tableau et graphiques dans figures/)
uv run python -m prb.convergence_gibbs_general

# Apprentissage des tables sur population_3d/verite.csv
uv run python -m prb.apprentissage

# Effet de la taille de la population et du lissage (tableau et graphiques)
uv run python -m prb.etude_apprentissage

# Règle de décision : seuils, exemples et bilan sur la production
uv run python -m prb.decision

# Démonstration de bout en bout : apprendre, inférer, décider, compter les erreurs
uv run python -m prb.demo
uv run python -m prb.demo --apprentissage 100 --taux-manquants 0.2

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

The goal of this project is to **understand how a Bayesian network works**:
how it represents cause-and-effect links between variables, how it computes a
probability from observations (inference), how it can be approximated by
simulation (Gibbs sampling) and how its probabilities can be recovered from
data (learning).

Quality control in 3D printing is only an **illustrative example**, chosen
because it is concrete and small enough to compute and check everything. The
project does not aim at a real inspection tool: all data and probabilities
are synthetic.

In the example, the network estimates the probability that a finished part
shows **under-extrusion**, from clues measured on it. That probability can
then drive three actions: **accept** the part, **inspect further** or
**reject** it from the batch.

The network has one hidden defect `S` and five binary clues (`E` visible gaps
between lines, `M` low mass, `T` thin wall, `D` narrow detail, `F` excessive
deflection under load), assumed conditionally independent given `S`.

The work proceeds from exact inference, to Gibbs sampling compared against it,
to a synthetic population drawn from a generator network, to learning the
conditional probability tables by counting, and finally to evaluation and
decision thresholds. Exact inference, Gibbs sampling (with a convergence
study), the generator and learning from complete data are implemented and
tested, as are the decision thresholds, an end-to-end demo (`prb.demo`) and
an interactive decision aid for the operator (`prb.aide_decision`).
Learning with the defect hidden is still to do. See the French section above for commands.

The final submission will include this reproducible prototype and a
**report for non-specialists**.
