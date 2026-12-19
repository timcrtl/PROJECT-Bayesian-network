# De la probabilité à la décision

Une probabilité ne dit pas quoi faire. Avec P(défaut) = 30 %, faut-il garder
la pièce ? Cela dépend de ce que coûte chaque erreur. Cette page montre comment
les coûts donnent une règle simple à deux seuils.

## Trois actions, trois coûts

Les coûts sont fictifs et exprimés en multiples du coût d'un contrôle de
confirmation :

```{literalinclude} ../src/prb/modele_5_indices/decision.py
:language: python
:lines: 22-25
:lineno-match:
:caption: src/prb/modele_5_indices/decision.py
```

On suppose que le contrôle approfondi révèle le défaut à coup sûr. Pour une
pièce défectueuse avec la probabilité $p$, le coût moyen de chaque action est :

| Action | Coût moyen |
| --- | --- |
| Accepter | $20\,p$ : on paie 20 si la pièce était défectueuse |
| Écarter | $5\,(1-p)$ : on paie 5 si la pièce était bonne |
| Approfondir | $1$, quel que soit l'état de la pièce |

La démonstration utilise exactement ces coûts pour faire le bilan d'une
population :

```{literalinclude} ../src/prb/modele_5_indices/demo.py
:language: python
:pyobject: cout_piece
:lineno-match:
:caption: src/prb/modele_5_indices/demo.py
```

## D'où viennent les seuils

On choisit l'action la moins coûteuse. Accepter coûte moins qu'approfondir
tant que $20\,p < 1$, c'est-à-dire $p < 1/20 = 5\,\%$. Écarter coûte moins
qu'approfondir dès que $5\,(1-p) < 1$, c'est-à-dire $p > 1 - 1/5 = 80\,\%$.

```{literalinclude} ../src/prb/modele_5_indices/decision.py
:language: python
:pyobject: seuils_depuis_couts
:lineno-match:
```

Si le contrôle coûtait trop cher, le seuil bas dépasserait le seuil haut :
approfondir ne serait jamais le meilleur choix, et la fonction le signale.

## La règle

```{literalinclude} ../src/prb/modele_5_indices/decision.py
:language: python
:pyobject: decider
:lineno-match:
```

On accepte sous 5 %, on écarte à partir de 80 %, on approfondit entre les
deux. La même fonction `decider` sert aux trois modèles. Seule change la
probabilité qu'on lui donne :

| Modèle | Probabilité de défaut |
| --- | --- |
| Cinq indices | P(S = 1 \| observations) |
| Diamant | P(S = 1 ou A = 1 \| observations) = 1 − P(S = 0, A = 0 \| observations) |
| X | P(P = 1 \| observations) |

```{literalinclude} ../src/prb/modele_diamant/aide_decision_commune.py
:language: python
:pyobject: p_defaut
:lineno-match:
:caption: src/prb/modele_diamant/aide_decision_commune.py
```

## Le poids de chaque indice : le rapport de vraisemblance

La règle de Bayes s'écrit plus simplement avec les **chances** (*odds*),
c'est-à-dire le rapport $P(S=1)/P(S=0)$ :

$$
\frac{P(S=1 \mid x_1,\dots,x_n)}{P(S=0 \mid x_1,\dots,x_n)}
= \frac{P(S=1)}{P(S=0)} \times \prod_i \frac{P(x_i \mid S=1)}{P(x_i \mid S=0)}
$$

Chaque indice **multiplie** les chances de défaut par son rapport de
vraisemblance, indépendamment des autres. L'aide à la décision l'affiche pour
montrer à l'opérateur ce qui a pesé :

```{literalinclude} ../src/prb/modele_5_indices/aide_decision.py
:language: python
:pyobject: facteur
:lineno-match:
:caption: src/prb/modele_5_indices/aide_decision.py
```

Exemple : des espaces visibles multiplient les chances par
0,75 / 0,08 ≈ 9,4. Les chances *a priori* valent 0,08 / 0,92 ≈ 0,087 ; elles
passent à 0,087 × 9,4 ≈ 0,815, soit une probabilité de
0,815 / 1,815 = 44,9 %. On retrouve le résultat de la page {doc}`inference`.

## Que mesurer ensuite ?

Pour chaque indice non relevé, l'aide à la décision calcule ce que deviendrait
la décision s'il était mesuré :

```{literalinclude} ../src/prb/modele_5_indices/aide_decision.py
:language: python
:start-at: a_mesurer = []
:end-at: a_mesurer.sort
:lineno-match:
```

| Code | Mathématiques |
| --- | --- |
| `p_x_oui = p * q1 + (1 - p) * q0` | P(X = 1 \| déjà relevé) = P(S=1 \| …) P(X=1 \| S=1) + P(S=0 \| …) P(X=1 \| S=0) |
| `p_oui`, `p_non` | P(S = 1) si la mesure donnait 1, ou 0 |
| `action_oui`, `action_non` | La décision dans chacun des deux cas |
| `changement` | Probabilité que la mesure change l'action : on additionne les probabilités des résultats qui la changent |

Une mesure qui ne peut changer la décision dans aucun cas est inutile, même si
elle modifie la probabilité. Le tri place en tête la mesure la plus
susceptible de faire changer d'avis.

## La démonstration de bout en bout

`demo.py` enchaîne tout : générer des pièces, apprendre les tables, juger une
nouvelle population avec `decider`, puis compter les erreurs et leur coût avec
`cout_piece`. `demo_gibbs.py` refait la même chose en remplaçant le calcul
exact par Gibbs (voir {doc}`gibbs`).
