```{include} ../../src/prb/modele_x/README.md
:relative-docs: ../
:relative-images:
```

```{include} ../../src/prb/modele_x/CPT.md
:relative-docs: ../
:relative-images:
:heading-offset: 1
```

## Dans le code

`x.py` a exactement la même organisation que `diamant.py`. Seules changent
les tables et la loi jointe : c'est l'intérêt d'avoir tout fait passer par
`proba_jointe`.

### Les tables

```{literalinclude} ../../src/prb/modele_x/x.py
:language: python
:lines: 26-37
:lineno-match:
:caption: src/prb/modele_x/x.py
```

B et V n'ont pas de parent : un seul nombre chacun. P a deux parents : une
table indexée par `(b, v)`. M et E n'ont que P pour parent : un couple
(P = 0, P = 1). La différence de fiabilité des deux détecteurs se lit
directement : l'essai E se déclenche à tort sur 2 % des bonnes pièces,
l'alerte M sur 10 %.

### La loi jointe

```{literalinclude} ../../src/prb/modele_x/x.py
:language: python
:pyobject: proba_jointe
:lineno-match:
```

$$
P(b, v, p, m, e) = P(b)\,P(v)\,P(p \mid b, v)\,P(m \mid p)\,P(e \mid p)
$$

Le reste du fichier (`probabilite_exacte`, `generer_pieces`, `gibbs`,
`comparer`) est le même que pour le diamant, sur 32 configurations.

### Les propriétés du graphe, vérifiées par les tests

```{literalinclude} ../../tests/modele_x/test_x.py
:language: python
:pyobject: test_marginale_de_p_a_la_main
:caption: tests/modele_x/test_x.py
```

Le commentaire donne le calcul à la main : on additionne P(P = 1 | b, v) sur
les quatre couples de causes, pondérés par leur probabilité.

```{literalinclude} ../../tests/modele_x/test_x.py
:language: python
:pyobject: test_causes_independantes_tant_que_rien_n_est_observe
```

Tant qu'on n'observe ni P ni ses détecteurs, les deux causes sont
indépendantes : savoir qu'il y a des vibrations ne dit rien sur la bobine.

```{literalinclude} ../../tests/modele_x/test_x.py
:language: python
:pyobject: test_le_defaut_fait_ecran
```

Une fois P connu, les détecteurs n'apprennent plus rien sur les causes : P
« fait écran ». C'est la propriété de la chaîne B → P → E.

```{literalinclude} ../../tests/modele_x/test_x.py
:language: python
:pyobject: test_configurations_remarquables
```

Les trois dernières lignes montrent l'**explication concurrente** du V
B → P ← V. Sachant que l'essai est anormal (E = 1), la bobine est suspecte
(27,8 %). Si on apprend en plus qu'il y avait des vibrations, elles suffisent
à expliquer le défaut, et la bobine est en partie innocentée (9,8 %). Si au
contraire il n'y avait pas de vibrations, la bobine devient plus suspecte
(38,8 %).

### Le défaut jugé

Dans le X, le défaut est un nœud du réseau :

```{literalinclude} ../../src/prb/modele_x/aide_decision_commune.py
:language: python
:pyobject: p_defaut
:lineno-match:
:caption: src/prb/modele_x/aide_decision_commune.py
```

P n'est jamais demandé à l'opérateur : le connaître réglerait la question.
