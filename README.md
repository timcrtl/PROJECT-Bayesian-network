# Comprendre les réseaux bayésiens, illustrés par l’impression 3D · Understanding Bayesian networks, illustrated with 3D printing

**Rapport en ligne · Online report :** https://timcrtl.github.io/PROJECT-Bayesian-network/

## Français

### But du projet

Ce projet a pour but de **comprendre comment fonctionne un réseau bayésien** :
- comment il représente des liens de cause à effet entre variables ;
- comment il calcule une probabilité à partir d’observations (**inférence**) ;
- comment on approche ce calcul par simulation (**échantillonnage de Gibbs**) ;
- comment on retrouve ses probabilités à partir de données (**apprentissage**).

Le contrôle qualité en impression 3D n’est qu’un **exemple pour illustrer**
ces notions. Il a été choisi parce qu’il est concret et assez petit pour tout
calculer et tout vérifier. Le projet ne cherche pas à produire un outil de
contrôle réel : toutes les données et toutes les probabilités sont fictives.

### L’exemple

Un opérateur contrôle une pièce imprimée en 3D terminée. À partir de ce qu’il
relève sur la pièce, le réseau estime la probabilité qu’elle soit
défectueuse. Cette probabilité oriente ensuite trois actions : **accepter** la
pièce, **approfondir le contrôle** ou l’**écarter** du lot. La règle est la
même pour les trois modèles : accepter sous 5 %, écarter à partir de 80 %,
approfondir entre les deux. Les deux seuils découlent de coûts d’erreur
fictifs ([détail](src/prb/modele_5_indices/README.md)).

### Trois modèles, trois structures

Un réseau bayésien se construit avec quelques formes de base. Chacune produit
un raisonnement différent. Le projet en illustre trois, du plus simple au plus
riche. Chaque modèle a son dossier dans `src/prb/`, avec son code, ses
explications (`README.md`) et ses tables de probabilités (`CPT.md`). Ses tests
sont dans le dossier de même nom sous `tests/`. Toutes les variables sont
binaires (0 = non, 1 = oui).

#### 1. Le V inversé : cinq indices d’un même défaut

```mermaid
flowchart TD
    S["S · Sous-extrusion"]
    S --> E["E · Espaces visibles entre les lignes"]
    S --> M["M · Masse sous la limite basse"]
    S --> T["T · Paroi trop mince"]
    S --> D["D · Détail imprimé trop étroit"]
    S --> F["F · Fléchissement excessif sous charge"]
```

**L’histoire.** Une pièce peut manquer de matière (sous-extrusion). Ce défaut
laisse plusieurs traces que l’opérateur peut relever : des espaces entre les
lignes, une masse trop faible, une paroi ou un détail trop minces, un
fléchissement sous charge.

**Ce qu’il montre.** Des indices concordants renforcent l’hypothèse. Avec des
espaces visibles, la probabilité de sous-extrusion passe de 8 % à 44,9 %. Si
la masse est aussi trop faible, elle monte à 86,7 %. Les cinq indices sont
supposés indépendants une fois que l’on sait si le défaut est présent. Un
indice non mesuré est simplement laissé inconnu.

**Ce qui est fait.** C’est le modèle le plus complet : calcul à la main et
calcul exact, Gibbs avec une étude de convergence, générateur de population
(avec indices masqués), apprentissage des tables, règle de décision,
démonstration de bout en bout et aide à la décision pour l’opérateur.
[Explications](src/prb/modele_5_indices/README.md) ·
[tables](src/prb/modele_5_indices/CPT.md) ·
[rôle de chaque programme](src/prb/modele_5_indices/CODES.md).

#### 2. Le diamant : une cause commune et un effet commun

```mermaid
flowchart TD
    H["H · Filament humide"] --> S["S · Sous-extrusion"]
    H --> A["A · Mauvaise adhésion entre couches"]
    S --> F["F · Fléchissement excessif sous charge"]
    A --> F
```

**L’histoire.** Un filament humide extrude mal (S) et colle mal d’une couche à
l’autre (A). Chacun de ces deux défauts fait fléchir la pièce sous charge (F).

**Ce qu’il montre.** L’**explication concurrente** : si la pièce fléchit, la
mauvaise adhésion devient probable (10,3 % → 48,4 %). Apprendre ensuite qu’il
y a sous-extrusion la rend moins nécessaire (48,4 % → 32,1 %), car S suffit à
expliquer le fléchissement. Si l’on sait que le filament est sec, la baisse
est bien plus forte (32,6 % → 7,7 %). La pièce est jugée défectueuse si elle a
au moins un des deux défauts : on décide sur P(S ou A).

**Ce qui est fait.** Calcul exact, Gibbs, vérification par comptage sur une
population générée, apprentissage des tables et deux aides à la décision
(l’une avec des tables apprises par comptage, l’autre avec Gibbs).
[Explications](src/prb/modele_diamant/README.md) ·
[tables](src/prb/modele_diamant/CPT.md).

#### 3. Le X : deux causes, un défaut, deux détecteurs

```mermaid
flowchart TD
    B["B · Bobine de filament défectueuse"] --> P["P · Pièce défectueuse"]
    V["V · Vibrations de la structure"] --> P
    P --> M["M · Alerte de la machine (peu fiable)"]
    P --> E["E · Essai sous charge anormal (fiable)"]
```

**L’histoire.** Exemple proposé par l’encadrant, adapté de l’exemple
« cambriolage ou séisme → alarme » des cours de Stanford. Une bobine
défectueuse ou des vibrations rendent la pièce défectueuse. Deux contrôles le
signalent : l’alerte de la machine, peu fiable, et un essai sous charge,
fiable.

**Ce qu’il montre.** Un détecteur fiable pèse bien plus qu’un détecteur peu
fiable : l’alerte seule donne 38,6 % de risque de défaut, l’essai seul 83,3 %.
En cas de désaccord, c’est l’essai qui l’emporte. Une fois le défaut connu,
les détecteurs n’apprennent plus rien sur les causes : P fait écran entre le
haut et le bas du X. On décide directement sur P(P = oui), et P n’est jamais
demandé à l’opérateur : le connaître réglerait la question.

**Ce qui est fait.** Comme pour le diamant : calcul exact, Gibbs,
vérification par comptage, apprentissage et deux aides à la décision.
[Explications](src/prb/modele_x/README.md) · [tables](src/prb/modele_x/CPT.md).

> **Attention aux lettres.** Elles ne sont pas partagées entre les modèles :
> E veut dire « espaces visibles » dans le V inversé et « essai sous charge »
> dans le X ; M veut dire « masse » dans le premier et « alerte de la
> machine » dans le second. Dans le X, P est le nom d’une variable (pièce
> défectueuse) : P(P = 1) se lit « probabilité que la pièce soit
> défectueuse ».

### Démarche

Les mêmes étapes s’appliquent à chaque modèle :

1. **Inférence exacte** : calculer P(défaut | observations) en additionnant
   la loi jointe sur toutes les configurations possibles.
2. **Échantillonnage de Gibbs** : estimer la même probabilité par simulation
   et la comparer au calcul exact.
3. **Population fictive** : un réseau générateur tire des pièces complètes en
   suivant le graphe, des causes vers les effets.
4. **Vérification par comptage** : dans une grande population générée, garder
   les pièces qui présentent les observations et compter celles qui ont le
   défaut. C’est l’arbitre qui juge Gibbs quand le calcul à la main devient
   trop long (`src/prb/commun.py`).
5. **Apprentissage** : estimer les tables de probabilités par comptage sur les
   pièces simulées, puis les comparer à celles du générateur.
6. **Décision** : appliquer la règle à deux seuils à la probabilité obtenue.

État au 15 décembre 2026 :

| Étape | V inversé (5 indices) | Diamant | X |
| --- | --- | --- | --- |
| 1. Inférence exacte | Faite, plus calculs à la main (`calculs.py`) | Faite | Faite |
| 2. Gibbs | Fait, avec étude de convergence (erreur en 1/√n) | Fait | Fait |
| 3. Population fictive | Faite, avec indices masqués et fichiers CSV | Faite, sans masquage | Faite, sans masquage |
| 4. Vérification par comptage | Faite | Faite | Faite |
| 5. Apprentissage, pièces complètes | Fait, avec étude de la taille et du lissage | Fait | Fait |
| 5. Apprentissage, données manquantes | À faire | À faire | À faire |
| 6. Décision et aide à l’opérateur | Faites, plus démonstrations de bout en bout (`demo.py`, `demo_gibbs.py`) | Faites (comptage et Gibbs) | Faites (comptage et Gibbs) |

Les 154 tests passent (`uv run pytest`).

### Utilisation

Le projet utilise [uv](https://docs.astral.sh/uv/) et Python 3.14. Toutes les
commandes se lancent depuis ce dossier. Sous Windows, définir
`PYTHONIOENCODING=utf-8` si les flèches s’affichent mal. L’aide-mémoire
complet est dans [`help/commandes.txt`](help/commandes.txt).

**V inversé (modèle à cinq indices)**

```bash
# Aide à la décision : l'opérateur indique les indices relevés sur sa pièce
uv run python -m prb.modele_5_indices.aide_decision
uv run python -m prb.modele_5_indices.aide_decision --indices E=1,M=0
uv run python -m prb.modele_5_indices.aide_decision --tables src/prb/modele_5_indices/population_3d/verite.csv   # tables apprises

# Inférence exacte, puis calculs à la main formule par formule
uv run python -m prb.modele_5_indices.inference
uv run python -m prb.modele_5_indices.calculs

# Gibbs comparé au calcul exact, puis exact, comptage et Gibbs côte à côte
uv run python -m prb.modele_5_indices.gibbs_simplified
uv run python -m prb.modele_5_indices.comptage

# Étude de convergence de Gibbs (tableau et graphiques dans src/prb/modele_5_indices/figures/)
uv run python -m prb.modele_5_indices.convergence_gibbs_general

# Apprentissage des tables, puis effet de la taille de la population et du lissage
uv run python -m prb.modele_5_indices.apprentissage
uv run python -m prb.modele_5_indices.etude_apprentissage

# Règle de décision : seuils, exemples et bilan sur la production
uv run python -m prb.modele_5_indices.decision

# Démonstration de bout en bout : apprendre, inférer, décider, compter les erreurs
uv run python -m prb.modele_5_indices.demo
uv run python -m prb.modele_5_indices.demo --apprentissage 100 --taux-manquants 0.2
uv run python -m prb.modele_5_indices.demo_gibbs     # mêmes pièces jugées aussi par Gibbs

# Générer 1 000 pièces dont chaque indice est masqué avec une probabilité de 30 %
uv run python -m prb.modele_5_indices.piece_generator population --taille 1000 --graine 42 --taux-manquants 0.3
```

Le dossier de sortie du générateur ne doit pas exister. Il contient
`verite.csv` (défaut et indices) et `observations.csv` (indices seulement,
valeurs manquantes vides).

**Diamant**

```bash
# Exact, comptage et Gibbs côte à côte sur les configurations remarquables
uv run python -m prb.modele_diamant.diamant

# Aide à la décision : tables apprises par comptage, ou probabilités estimées par Gibbs
uv run python -m prb.modele_diamant.aide_decision_comptage --observations F=1
uv run python -m prb.modele_diamant.aide_decision_gibbs --observations F=1,H=0 --comparer
```

**X**

```bash
# Exact, comptage et Gibbs côte à côte sur les configurations remarquables
uv run python -m prb.modele_x.x

# Aide à la décision : tables apprises par comptage, ou probabilités estimées par Gibbs
uv run python -m prb.modele_x.aide_decision_comptage --observations M=1
uv run python -m prb.modele_x.aide_decision_gibbs --observations M=1,V=1 --comparer
```

Sans `--observations` (ou `--indices`), les aides à la décision posent leurs
questions une à une.

```bash
# Lancer tous les tests
uv run pytest
```

### Contenu du dépôt

| Chemin | Rôle |
| --- | --- |
| `src/prb/modele_5_indices/` | V inversé : code, `README.md` (graphe et décision), `CPT.md`, `CODES.md` (rôle de chaque programme), `figures/`, `population_3d/` |
| `src/prb/modele_diamant/` | Diamant : `diamant.py`, aides à la décision (`aide_decision_comptage.py`, `aide_decision_gibbs.py`, `aide_decision_commune.py`), `README.md`, `CPT.md` |
| `src/prb/modele_x/` | X : `x.py`, aides à la décision (`aide_decision_comptage.py`, `aide_decision_gibbs.py`, `aide_decision_commune.py`), `README.md`, `CPT.md` |
| `src/prb/commun.py` | Estimation par comptage, commune aux trois modèles |
| `tests/` | Un dossier de tests par modèle |
| `docs/pilotage/` | Planning |
| `help/` | Glossaire des noms du code et aide-mémoire des commandes |
| `archives_maternite/` | Anciens scripts du cadrage maternité, non suivis par Git |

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
are synthetic. For each part, the network estimates the probability that it
is defective. That probability then drives three actions: **accept** the part
(below 5 %), **inspect further**, or **reject** it from the batch (80 % or
above).

Three models illustrate three basic network shapes:

- **Inverted V** (`src/prb/modele_5_indices/`): one hidden defect `S`
  (under-extrusion) and five binary clues (`E` visible gaps, `M` low mass,
  `T` thin wall, `D` narrow detail, `F` excessive deflection), conditionally
  independent given `S`. Concordant clues reinforce the hypothesis. This is
  the most complete model: hand calculations, exact inference, Gibbs sampling
  with a convergence study, a generator with masked clues, learning, decision
  thresholds, end-to-end demos and an interactive decision aid.
- **Diamond** (`src/prb/modele_diamant/`): wet filament `H` causes
  under-extrusion `S` and poor layer adhesion `A`, which both cause deflection
  `F`. It shows *explaining away*: once deflection is seen, learning about one
  defect makes the other less likely. The decision uses P(S or A).
- **X** (`src/prb/modele_x/`), suggested by the supervisor: a faulty spool `B`
  and frame vibrations `V` cause a defective part `P`, detected by an
  unreliable machine alert `M` and a reliable load test `E`. The decision uses
  P(P = 1).

Letters are not shared between models (`E` and `M` mean different things in
the inverted V and in the X).

For every model, exact inference, Gibbs sampling, a population generator,
checking by counting in a large generated population, learning from complete
data and a decision aid are implemented and tested. Learning with missing
data is still to do. See the French section above for commands.

The final submission will include this reproducible prototype and a report for non-specialists.
