# Apprendre les tables à partir de données

Jusqu'ici, les tables étaient données. En pratique, on ne les connaît pas : il
faut les **estimer** à partir de pièces déjà contrôlées. Pour le vérifier, le
projet génère des pièces avec des tables connues, oublie ces tables, puis
regarde si on les retrouve.

## D'où viennent les données : le générateur

Le générateur tire chaque pièce **en suivant le graphe, parents avant
enfants** : d'abord S, puis chaque indice sachant S. C'est le tirage
« ancestral ».

```{literalinclude} ../src/prb/modele_5_indices/piece_generator.py
:language: python
:pyobject: generate_pieces
:lines: 10-24
:caption: src/prb/modele_5_indices/piece_generator.py
```

| Code | Rôle |
| --- | --- |
| `defect = int(population_rng.random() < P_SOUS_EXTRUSION_A_PRIORI)` | Tire S : vaut 1 avec la probabilité 0,08 |
| `probabilities[defect]` | Lit P(X = 1 \| S = défaut tiré), grâce à l'ordre (S = 0, S = 1) |
| `observed = ["" if mask_rng.random() < missing_rate ...]` | Masque certains indices pour simuler des mesures manquantes |
| `yield [...], [...]` | Renvoie la pièce complète (avec S) et la pièce telle qu'observée (sans S) |

Le premier fichier (`verite.csv`) contient S : il sert à apprendre et à
vérifier. Le second (`observations.csv`) est ce que verrait un opérateur.

Dans le diamant, l'ordre H → S, A → F est écrit à la main :

```{literalinclude} ../src/prb/modele_diamant/diamant.py
:language: python
:pyobject: generer_pieces
:lines: 5-
:lineno-match:
:caption: src/prb/modele_diamant/diamant.py
```

F est tiré en dernier, avec la ligne de sa table qui correspond au couple
`(s, a)` déjà tiré.

## Le principe : compter

Sur des pièces complètes, chaque probabilité d'une table est une proportion.
Par exemple :

$$
P(E=1 \mid S=1) \approx
\frac{\text{nombre de pièces avec } S=1 \text{ et } E=1}
{\text{nombre de pièces avec } S=1}
$$

C'est l'estimateur du **maximum de vraisemblance** : la valeur de la table qui
rend les données observées les plus probables.

```{literalinclude} ../src/prb/modele_5_indices/apprentissage.py
:language: python
:pyobject: estimer_tables
:lineno-match:
:caption: src/prb/modele_5_indices/apprentissage.py
```

| Code | Mathématiques |
| --- | --- |
| `avec_defaut`, `sans_defaut` | On sépare les pièces selon la valeur du parent S |
| `p_s = (len(avec_defaut) + lissage) / (len(pieces) + 2 * lissage)` | P(S = 1) ≈ part des pièces sous-extrudées |
| `sum(p[nom] for p in sans_defaut)` | Nombre de bonnes pièces qui montrent l'indice |
| `p_x_s0 = (...) / (len(sans_defaut) + 2 * lissage)` | P(X = 1 \| S = 0) |
| `p_x_s1 = (...) / (len(avec_defaut) + 2 * lissage)` | P(X = 1 \| S = 1) |
| `p_indice[nom] = (p_x_s0, p_x_s1)` | Même rangement (S = 0, S = 1) que les vraies tables |

Les tables apprises ont exactement le format des vraies tables. On peut donc
les passer telles quelles à `p_sous_extrusion_sachant` ou à `gibbs`, qui
acceptent les paramètres `p_s` et `p_indice`.

## Le lissage

Sans lissage (`lissage = 0`), la formule est la proportion brute
$k / n$. Elle pose deux problèmes quand $n$ est petit :

- si aucune pièce ne montre l'indice, on obtient une probabilité de 0. Plus
  tard, une pièce qui le montre rendrait P(observations) nulle, et le calcul
  diviserait par zéro ;
- si aucune pièce n'a le parent dans cet état ($n = 0$), la proportion n'est
  pas définie.

Le lissage de Laplace ajoute `lissage` pièces fictives avec l'indice et
autant sans :

$$
P(X=1 \mid S=s) \approx \frac{k + \alpha}{n + 2\alpha}
$$

Avec $\alpha = 1$ et aucune donnée, on obtient 1/2 : on ne sait rien. Avec
beaucoup de données, $\alpha$ devient négligeable et on retrouve $k/n$.

## Plusieurs parents : une ligne de table par combinaison

Dans le diamant, F a deux parents. On sépare les pièces selon les quatre
couples $(s, a)$ et on compte dans chaque groupe :

```{literalinclude} ../src/prb/modele_diamant/aide_decision_comptage.py
:language: python
:pyobject: apprendre_tables
:lineno-match:
:caption: src/prb/modele_diamant/aide_decision_comptage.py
```

```{literalinclude} ../src/prb/modele_diamant/aide_decision_comptage.py
:language: python
:pyobject: _frequence
:lineno-match:
```

`selon_s_a[(1, 1)]` ne contient que les pièces qui ont **les deux** défauts,
environ 2 % des pièces. C'est donc la ligne la moins précise de la table : plus
un nœud a de parents, plus il faut de données pour remplir sa table.

## Combien de pièces faut-il ?

```{figure} ../src/prb/modele_5_indices/figures/apprentissage_ecart.png
:width: 90%

Écart entre les tables apprises et les vraies tables selon le nombre de
pièces (`etude_apprentissage.py`).
```

```{figure} ../src/prb/modele_5_indices/figures/apprentissage_posterieur_ecart.png
:width: 90%

Effet des tables apprises sur la probabilité de sous-extrusion calculée.
```

L'écart diminue avec le nombre de pièces, pour la même raison que l'erreur du
comptage : chaque probabilité est une proportion, d'écart-type
$\sqrt{p(1-p)/n}$ (voir {doc}`inference`).

## Ce qui reste à faire : les données manquantes

L'apprentissage par comptage suppose des pièces complètes. Avec des indices
manquants, on ne sait pas dans quelle case compter la pièce. Il faudrait une
autre méthode (EM ou Gibbs). Ce point n'a pas été traité.
