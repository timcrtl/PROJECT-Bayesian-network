# Calculer une probabilité : l'inférence exacte

Inférer, c'est répondre à une question du type « quelle est la probabilité
que la pièce soit sous-extrudée, **sachant** ce que j'ai relevé ? ». Cette
page montre le calcul sur le papier, puis les lignes de code qui le font.

:::{tip}
Les extraits de code de cette page sont lus directement dans les fichiers du
projet, avec leurs vrais numéros de ligne. On peut donc ouvrir le fichier et
suivre en parallèle.
:::

## Comment les tables sont rangées dans le code

Le modèle à cinq indices a une probabilité *a priori* P(S = 1) = 8 % et, pour
chaque indice, deux nombres : sa probabilité d'apparaître sur une bonne pièce
et sur une pièce sous-extrudée.

```{literalinclude} ../src/prb/modele_5_indices/piece_generator.py
:language: python
:lines: 16-23
:lineno-match:
:caption: src/prb/modele_5_indices/piece_generator.py
```

Chaque couple est rangé dans l'ordre **(S = 0, S = 1)**. Ce choix permet
d'écrire `P_INDICE[nom][s]` pour lire directement P(nom = 1 | S = s) : l'indice
du tuple *est* la valeur de S. On retrouvera cette astuce partout.

Seule la probabilité de la valeur 1 est stockée. Celle de la valeur 0 s'en
déduit : P(X = 0 | S = s) = 1 − P(X = 1 | S = s).

## La règle de Bayes sur un exemple à la main

On relève des espaces visibles (E = 1). La règle de Bayes s'écrit :

$$
P(S=1 \mid E=1) = \frac{P(S=1)\,P(E=1 \mid S=1)}
{P(S=1)\,P(E=1 \mid S=1) + P(S=0)\,P(E=1 \mid S=0)}
$$

- Numérateur : P(S = 1 et E = 1) = 0,08 × 0,75 = 0,0600.
- Autre terme : P(S = 0 et E = 1) = 0,92 × 0,08 = 0,0736.
- Résultat : 0,0600 / (0,0600 + 0,0736) = **44,9 %**.

Le dénominateur est simplement P(E = 1) : on additionne les deux façons
d'observer E = 1, avec ou sans défaut.

Si on relève aussi une masse trop faible (M = 1), les indices étant
indépendants **sachant S**, il suffit de multiplier chaque terme par la
probabilité du nouvel indice :

- P(S = 1, E = 1, M = 1) = 0,0600 × 0,80 = 0,0480 ;
- P(S = 0, E = 1, M = 1) = 0,0736 × 0,10 = 0,00736 ;
- P(S = 1 | E = 1, M = 1) = 0,0480 / (0,0480 + 0,00736) = **86,7 %**.

Avec $n$ indices observés $x_1, \dots, x_n$, la formule générale est :

$$
P(S=1 \mid x_1,\dots,x_n) =
\frac{P(S=1)\prod_i P(x_i \mid S=1)}
{P(S=1)\prod_i P(x_i \mid S=1) + P(S=0)\prod_i P(x_i \mid S=0)}
$$

## La même chose en code : `p_sous_extrusion_sachant`

La fonction fait exactement le calcul à la main ci-dessus. Les lignes de
vérification des entrées sont omises.

```{literalinclude} ../src/prb/modele_5_indices/inference.py
:language: python
:pyobject: p_sous_extrusion_sachant
:lines: 13-16,22-39
:caption: src/prb/modele_5_indices/inference.py
```

Lecture ligne à ligne :

| Code | Mathématiques |
| --- | --- |
| `p_s_et_observations = p_s` | On part de P(S = 1) = 0,08 |
| `p_non_s_et_observations = 1 - p_s` | On part de P(S = 0) = 0,92 |
| `for indice, valeur in observations.items()` | Un tour de boucle par indice relevé |
| `p_s_et_observations *= p_x_sachant_s` | On multiplie par P(x \| S = 1) : c'est le produit $\prod_i$ du numérateur |
| `p_non_s_et_observations *= p_x_sachant_non_s` | Même chose avec P(x \| S = 0) |
| branche `if valeur == 0` | On utilise 1 − P(X = 1 \| S) car l'indice est absent |
| `p_observations = ... + ...` | P(observations), le dénominateur |
| `p_s_et_observations /= p_observations` | Division finale : on obtient P(S = 1 \| observations) |

Après la boucle, les deux variables valent P(S = 1, observations) et
P(S = 0, observations). Sur l'exemple E = 1 puis M = 1, elles passent par :

| Étape | `p_s_et_observations` | `p_non_s_et_observations` |
| --- | ---: | ---: |
| Départ | 0,08 | 0,92 |
| Après E = 1 | 0,0600 | 0,0736 |
| Après M = 1 | 0,0480 | 0,00736 |
| Division par la somme | **0,867** | |

## Les indices non relevés : la marginalisation

Un indice non mesuré n'apparaît pas dans le dictionnaire `observations` : la
boucle ne le voit pas, il ne multiplie rien. Ce n'est pas un oubli, c'est le
bon calcul. En toute rigueur, on devrait additionner sur ses deux valeurs
possibles, par exemple pour T :

$$
P(T=0 \mid S) + P(T=1 \mid S) = 1
$$

La somme vaut 1, elle ne change donc pas le produit. C'est l'indépendance des
indices sachant S qui permet ce raccourci.

## Le calcul général : additionner la loi jointe

La fonction précédente ne sait répondre qu'à une question : P(S = 1 | indices).
Pour une question quelconque, par exemple P(T = 1 | E = 1, M = 1), on revient
à la définition :

$$
P(\text{requête} \mid \text{observations}) =
\frac{\sum_{\text{configurations compatibles avec les deux}} P(\text{configuration})}
{\sum_{\text{configurations compatibles avec les observations}} P(\text{configuration})}
$$

La probabilité d'une configuration complète (la **loi jointe**) est le
produit des tables, en suivant le graphe :

$$
P(s, e, m, t, d, f) = P(s)\,P(e \mid s)\,P(m \mid s)\,P(t \mid s)\,P(d \mid s)\,P(f \mid s)
$$

```{literalinclude} ../src/prb/modele_5_indices/inference.py
:language: python
:pyobject: probabilite_exacte
:lineno-match:
:caption: src/prb/modele_5_indices/inference.py
```

| Code | Rôle |
| --- | --- |
| `product((0, 1), repeat=len(noms))` | Énumère les $2^6 = 64$ configurations de (S, E, M, T, D, F) |
| `if any(config[v] != x ...): continue` | Écarte les configurations qui contredisent les observations |
| `p = P_SOUS_EXTRUSION_A_PRIORI if s else 1 - ...` | Premier facteur : P(s) |
| `p *= q if config[nom] else 1 - q` | Un facteur par indice : P(x \| s), avec `q = P_INDICE[nom][s]` |
| `denominateur += p` | Somme sur les configurations compatibles avec les observations |
| `numerateur += p` | Somme sur celles qui vérifient aussi la requête |

Cette fonction est plus lente que la précédente, mais elle répond à toutes les
questions. Les tests vérifient que les deux donnent le même P(S = 1 | ...).

## Le même calcul sur les autres réseaux

Pour le diamant et le X, seule la loi jointe change. Dans le diamant, F a deux
parents, et sa table est un dictionnaire indexé par le couple `(s, a)` :

```{literalinclude} ../src/prb/modele_diamant/diamant.py
:language: python
:pyobject: proba_jointe
:lineno-match:
:caption: src/prb/modele_diamant/diamant.py
```

La fonction `_bernoulli(p_un, valeur)` renvoie `p_un` si la valeur est 1 et
`1 - p_un` sinon : c'est la même astuce que `q if config[nom] else 1 - q`. Le
reste de `probabilite_exacte` est identique à celui du modèle à cinq indices,
sur 16 configurations au lieu de 64. Le X fait de même sur 32 configurations
(voir {doc}`modeles/x`).

## La vérification par comptage

Pour s'assurer que le calcul est juste sans refaire les sommes, on génère une
grande population de pièces et on **compte** :

$$
P(\text{requête} \mid \text{observations}) \approx
\frac{\text{nombre de pièces qui vérifient les observations et la requête}}
{\text{nombre de pièces qui vérifient les observations}}
$$

```{literalinclude} ../src/prb/commun.py
:language: python
:pyobject: estimer_par_comptage
:lineno-match:
:caption: src/prb/commun.py
```

`compatibles` garde les pièces qui présentent les observations, `favorables`
compte parmi elles celles qui vérifient la requête. Le résultat est une
proportion, donc entachée d'une erreur due au hasard du tirage. Son ordre de
grandeur est l'écart-type d'une proportion :

```{literalinclude} ../src/prb/commun.py
:language: python
:pyobject: erreur_type
:lineno-match:
```

$$
\sigma = \sqrt{\frac{p\,(1-p)}{n}}
$$

où $n$ est le nombre de pièces compatibles. Quand les observations sont rares,
$n$ est petit et l'estimation peu précise : c'est pourquoi on génère 200 000
pièces. On considère que le calcul exact est confirmé quand il tombe à moins
de deux ou trois écarts-types du comptage.

## Limite : le nombre de configurations double à chaque variable

Avec $n$ variables binaires, il y a $2^n$ configurations. 64 se calculent
instantanément ; avec 40 variables, il y en aurait plus de mille milliards.
D'où les méthodes approchées, comme {doc}`gibbs`.
