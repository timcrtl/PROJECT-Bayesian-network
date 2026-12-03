# Ce que fait chaque programme

Ce document explique simplement le rôle des trois programmes de `src/prb/` :
`piece_generator.py`, `inference.py` et `gibbs_simplified.py`. Il s'adresse à quelqu'un
qui découvre les réseaux bayésiens.

## Vue d'ensemble

Un réseau bayésien est formé de deux ingrédients :

1. **un graphe**, qui dit quelle variable influence quelle autre ;
2. **des tables de probabilités**, qui chiffrent ces influences.

Dans ce projet, le graphe est le suivant :

```mermaid
flowchart TD
    S["S · Sous-extrusion (défaut caché)"]
    S --> E["E · Espaces visibles entre les lignes"]
    S --> M["M · Masse trop faible"]
    S --> T["T · Paroi trop mince"]
    S --> D["D · Détail trop étroit"]
    S --> F["F · Fléchissement excessif"]
```

Le défaut S *cause* les indices : une pièce sous-extrudée montre plus souvent
des espaces, une masse trop faible, etc. On ne voit jamais S directement, seuls
les indices sont observables.

Les trois programmes jouent chacun un rôle différent :

| Programme | Rôle | Image |
| --- | --- | --- |
| `piece_generator.py` | Définit le réseau et fabrique des pièces fictives | Dessiner la carte et simuler des trajets |
| `inference.py` | Calcule exactement la probabilité du défaut vu les indices | Lire la carte pour répondre à une question |
| `gibbs_simplified.py` | Retrouve cette probabilité en tirant au sort | Une autre façon de lire la carte, qui servira plus tard à la redessiner |

Important : **`inference.py` et `gibbs_simplified.py` ne construisent pas le réseau, ils
s'en servent.** Le réseau est écrit à la main dans `piece_generator.py`.

## 1. `piece_generator.py` : le réseau et le simulateur

### Ce qu'il contient : le réseau

Les tables de probabilités sont écrites au début du fichier :

```python
P_SOUS_EXTRUSION_A_PRIORI = 0.08
P_INDICE = {
    "E": (0.08, 0.75),
    "M": (0.10, 0.80),
    ...
}
```

- `P_SOUS_EXTRUSION_A_PRIORI = 0.08` : 8 % des pièces ont le défaut. C'est la probabilité *a priori*, avant toute observation ; ne pas la confondre avec la fonction `p_sous_extrusion_sachant(observations)`, qui donne la probabilité *a posteriori*, une fois les indices connus.
- Pour chaque indice, deux nombres : la probabilité de voir l'indice **si la
  pièce est saine**, puis **si elle a le défaut**. Pour E : 8 % des pièces
  saines montrent des espaces, contre 75 % des pièces défectueuses.

Le graphe n'est pas dessiné dans le code, il est caché dans la forme des
tables : chaque indice ne dépend que de S, d'où ses deux nombres (un par
valeur de S).

### Ce qu'il fait : fabriquer des pièces fictives

Pour chaque pièce, il « lance des dés » en suivant le graphe :

1. il tire si la pièce a le défaut (8 % de chances) ;
2. selon le résultat, il tire chacun des cinq indices avec la bonne probabilité.

Il écrit deux fichiers CSV, reliés par un identifiant de pièce
(`PIECE-000001`, …) :

| Fichier | Contenu | Rôle |
| --- | --- | --- |
| `verite.csv` | S et les cinq indices | La vérité, que seul le simulateur connaît |
| `observations.csv` | Les cinq indices seulement | Ce qu'on verrait en réalité |

L'option `--taux-manquants` vide au hasard certaines cases de
`observations.csv`, pour imiter des indices qu'on n'a pas pu mesurer.
L'option `--graine` rend le tirage reproductible : la même graine redonne
exactement la même population.

```bash
uv run python -m prb.piece_generator population --taille 1000 --graine 42 --taux-manquants 0.3
```

## 2. `inference.py` : calculer la probabilité du défaut

### La question posée

> J'observe ces indices sur une pièce. Quelle est la probabilité qu'elle ait
> une sous-extrusion ?

C'est la quantité notée P(S = 1 | indices), qu'on lit « probabilité de S = 1
sachant les indices ».

### Le calcul (règle de Bayes)

La fonction `p_sous_extrusion_sachant` procède en trois temps :

1. **Point de départ** : deux hypothèses, « défaut » avec un poids de 8 % et
   « pas de défaut » avec un poids de 92 %.
2. **Pour chaque indice observé**, on multiplie chaque poids par la chance de
   voir cet indice sous cette hypothèse. Un indice qui apparaît surtout en
   cas de défaut fait grossir le poids « défaut ».
3. **Normalisation** : on divise les deux poids par leur somme pour qu'ils
   totalisent 100 %. Le poids « défaut » devient la probabilité cherchée.

Un indice absent du dictionnaire `observations` est considéré comme inconnu :
il est simplement ignoré, ce qui est correct grâce au graphe (les indices sont
indépendants une fois S connu).

### Exemples (tables du générateur)

| Indices observés | P(défaut) |
| --- | --- |
| Aucun | 8 % (le point de départ) |
| E = 1, M = 1 | environ 87 % |
| E = 1, M = 1, T = 0, D = 1, F = 0 | environ 76 % |
| Les cinq à 1 | environ 99,9 % |
| Les cinq à 0 | environ 0,04 % |

Le résultat est **exact** : c'est la référence à laquelle on compare les
autres méthodes. Les tests de `tests/test_inference.py` le vérifient.

La fonction accepte aussi d'autres tables que celles du générateur : elle
pourra servir telle quelle avec des tables apprises à partir des données.

```bash
uv run python -m prb.inference
```

## 3. `gibbs_simplified.py` : retrouver la probabilité en tirant au sort

### Ce qu'il fait aujourd'hui

Deux briques sont écrites :

- `tirer_s` demande à `inference.py` la probabilité du défaut sachant les
  cinq indices, puis tire au sort « défaut » ou « pas de défaut » avec cette
  probabilité ;
- `tirer_indice` tire un indice inconnu sachant S, avec la probabilité lue
  dans `P_INDICE`.

Vérification : sur 100 000 tirages avec E = 1, M = 1, T = 0, D = 1, F = 0,
`tirer_s` donne environ 76 %, comme le calcul exact pour ces cinq valeurs.
Ce test valide la brique, pas la méthode : la boucle de Gibbs, qui alterne
les deux tirages, devra retrouver P(S = 1 | E = 1, M = 1) ≈ 86,7 % quand
T, D et F sont inconnus.

À ce stade, c'est donc **une vérification et une première brique** : on
retombe sur le résultat d'`inference.py` par une autre méthode.

### À quoi il servira : apprendre le réseau à partir des données

Dans `observations.csv`, **S n'est jamais visible**. Si l'on veut retrouver
les tables de probabilités à partir des données, au lieu de les écrire à la
main, on tombe sur un problème de poule et d'œuf :

- pour estimer les tables, il faudrait savoir quelles pièces ont le défaut ;
- pour savoir quelles pièces ont le défaut, il faudrait connaître les tables.

L'échantillonnage de Gibbs résout ce problème en alternant de nombreuses fois :

1. avec les tables actuelles, **tirer au sort** S pour chaque pièce (c'est le
   rôle de `tirer_s`) ;
2. avec ces S tirés, **réestimer** les tables en comptant ;
3. recommencer.

Après de nombreux tours, les tables se stabilisent près des vraies valeurs.
Comme le générateur connaît les vraies tables, on peut mesurer l'écart et
vérifier que la méthode fonctionne.

```bash
uv run python -m prb.gibbs_simplified
```

## Comment les trois programmes s'enchaînent

```mermaid
flowchart LR
    G["piece_generator.py<br/>réseau + population fictive"] -->|tables| I["inference.py<br/>P(défaut | indices), exact"]
    G -->|observations.csv| A["Apprentissage des tables<br/>(à faire, avec Gibbs)"]
    I -->|tirer_s| Gi["gibbs_simplified.py<br/>tirage au sort de S"]
    Gi --> A
    A -->|tables apprises| I
    I --> Dec["Décision : accepter,<br/>approfondir, écarter<br/>(seuils à fixer)"]
```

Pour devenir une **aide à la décision**, il restera à transformer la
probabilité en action : par exemple accepter la pièce sous un certain seuil,
l'écarter au-dessus d'un autre, et approfondir le contrôle entre les deux.
