```{include} ../../src/prb/modele_diamant/README.md
:relative-docs: ../
:relative-images:
```

```{include} ../../src/prb/modele_diamant/CPT.md
:relative-docs: ../
:relative-images:
:heading-offset: 1
```

## Dans le code

Tout le réseau tient dans `diamant.py` : les tables, la loi jointe, le
générateur, le calcul exact et Gibbs.

### Les tables

```{literalinclude} ../../src/prb/modele_diamant/diamant.py
:language: python
:lines: 25-39
:lineno-match:
:caption: src/prb/modele_diamant/diamant.py
```

- Les nœuds à un parent (S et A) ont un couple rangé dans l'ordre (H = 0,
  H = 1) : `P_S_SACHANT_H[h]` se lit P(S = 1 | H = h).
- F a deux parents : sa table est un dictionnaire indexé par le couple
  `(s, a)`, une ligne par combinaison des parents.
- `VARIABLES` est rangé **parents avant enfants**. Le générateur et la loi
  jointe suivent cet ordre.

### La loi jointe

```{literalinclude} ../../src/prb/modele_diamant/diamant.py
:language: python
:pyobject: proba_jointe
:lineno-match:
```

Chaque facteur correspond à une flèche du graphe :

$$
P(h, s, a, f) = P(h)\,P(s \mid h)\,P(a \mid h)\,P(f \mid s, a)
$$

Toutes les autres fonctions (`probabilite_exacte`, `gibbs`) n'utilisent les
tables qu'à travers `proba_jointe`. Changer de réseau, c'est essentiellement
réécrire cette fonction (comparer avec {doc}`x`).

### Les propriétés du graphe, vérifiées par les tests

Les tests ne vérifient pas seulement que le code tourne : ils vérifient les
propriétés mathématiques annoncées.

```{literalinclude} ../../tests/modele_diamant/test_diamant.py
:language: python
:pyobject: test_loi_jointe_somme_a_un
:caption: tests/modele_diamant/test_diamant.py
```

La loi jointe est bien une loi de probabilité : la somme sur les 16
configurations vaut 1.

```{literalinclude} ../../tests/modele_diamant/test_diamant.py
:language: python
:pyobject: test_s_et_a_independants_sachant_h
```

Une fois la cause commune H connue, apprendre S ne change rien sur A : le
chemin S ← H → A est coupé. C'est ce qui explique la forte baisse de A dans
la dernière configuration remarquable.

```{literalinclude} ../../tests/modele_diamant/test_diamant.py
:language: python
:pyobject: test_configurations_remarquables
```

Ces lignes reprennent le tableau des configurations remarquables. Si une
modification du code changeait l'un de ces résultats, le test échouerait.

### Calcul exact, Gibbs et apprentissage

- `probabilite_exacte` additionne la loi jointe sur les 16 configurations,
  comme expliqué dans {doc}`../inference`.
- `gibbs` tire chaque variable inconnue sachant toutes les autres, en
  comparant la loi jointe avec la variable à 0 puis à 1 : voir {doc}`../gibbs`.
- `apprendre_tables` (dans `aide_decision_comptage.py`) compte une ligne de
  table par combinaison de parents : voir {doc}`../apprentissage`.
- `p_defaut` calcule P(S = 1 ou A = 1) = 1 − P(S = 0, A = 0) : voir
  {doc}`../decision`.
