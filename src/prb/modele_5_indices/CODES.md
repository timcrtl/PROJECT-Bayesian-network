# Ce que fait chaque programme

Ce document explique simplement le rôle des programmes de ce dossier (`src/prb/modele_5_indices/`) :
`piece_generator.py`, `inference.py`, `gibbs_simplified.py` (avec ses études
de convergence) et `apprentissage.py` (avec son étude). Il s'adresse à
quelqu'un qui découvre les réseaux bayésiens. Mise à jour du 8 décembre 2026.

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

Les programmes jouent chacun un rôle différent :

| Programme | Rôle | Image |
| --- | --- | --- |
| `piece_generator.py` | Définit le réseau et fabrique des pièces fictives | Dessiner la carte et simuler des trajets |
| `inference.py` | Calcule exactement la probabilité du défaut vu les indices | Lire la carte pour répondre à une question |
| `gibbs_simplified.py` | Retrouve cette probabilité en tirant au sort | Une autre façon de lire la carte |
| `convergence_gibbs*.py` | Mesure la précision de Gibbs selon la longueur de la chaîne | Vérifier que la lecture approchée est fiable |
| `apprentissage.py` | Retrouve les tables à partir de pièces simulées | Redessiner la carte à partir des trajets |
| `etude_apprentissage.py` | Mesure la qualité des tables apprises selon le nombre de pièces | Combien de trajets faut-il pour une bonne carte ? |

Important : **`inference.py` et `gibbs_simplified.py` ne construisent pas le réseau, ils
s'en servent.** `apprentissage.py` en estime les tables à partir des données. Le réseau est écrit à la main dans `piece_generator.py`.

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
uv run python -m prb.modele_5_indices.piece_generator population --taille 1000 --graine 42 --taux-manquants 0.3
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
autres méthodes. Les tests de `tests/modele_5_indices/test_inference.py` le vérifient.

La fonction accepte aussi d'autres tables que celles du générateur : elle
pourra servir telle quelle avec des tables apprises à partir des données.

```bash
uv run python -m prb.modele_5_indices.inference
```

## 3. `gibbs_simplified.py` : retrouver la probabilité en tirant au sort

### Ce qu'il fait

Deux briques :

- `tirer_s` demande à `inference.py` la probabilité du défaut sachant les
  cinq indices, puis tire au sort « défaut » ou « pas de défaut » avec cette
  probabilité ;
- `tirer_indice` tire un indice inconnu sachant S, avec la probabilité lue
  dans `P_INDICE`.

La fonction `gibbs(requete, observations, ...)` les alterne : à chaque tour,
elle retire S, puis chaque indice inconnu. Les indices observés restent fixés.
Après un temps de chauffe (*burn-in*), elle compte la proportion des tours où
la requête est vraie. Cette proportion estime P(requête | observations).

Exemple : avec E = 1 et M = 1 observés, T, D et F inconnus, la chaîne
retrouve P(S = 1 | E = 1, M = 1) ≈ 86,7 %, la valeur du calcul exact. La
fonction accepte aussi des requêtes sur un indice (P(T = 1 | E = 1, M = 1))
ou sur plusieurs variables à la fois.

```bash
uv run python -m prb.modele_5_indices.gibbs_simplified
```

### Vérification de la convergence

`convergence_gibbs.py` (une requête) et `convergence_gibbs_general.py` (cinq
requêtes) lancent 40 chaînes de 1 000 à 100 000 tours et comparent chaque
estimation à la valeur exacte. L'erreur d'une chaîne diminue comme 1/√n :
environ 1,2 point pour 1 000 tours, trois fois moins pour dix fois plus de
tours. Les graphiques sont dans `figures/convergence_gibbs_*.png`.

```bash
uv run python -m prb.modele_5_indices.convergence_gibbs_general
```

### Vérification par comptage dans une population

`comptage.py` estime la même probabilité sans aucune méthode d'inférence. Il
génère 200 000 pièces, garde celles qui présentent les observations et compte
la part qui satisfait la requête. Le résultat ne dépend que du générateur,
d'où son rôle d'arbitre pour juger Gibbs sur les réseaux trop grands pour un
calcul à la main (diamant, X). Le prix à payer : toutes les pièces
incompatibles sont jetées. Avec les cinq indices observés, il n'en reste que
737 sur 200 000, et l'incertitude monte à ±1,6 point.

| Requête | Exact | Comptage | Pièces gardées | Gibbs (50 000 tours) |
| --- | ---: | ---: | ---: | ---: |
| P(S=1 \| E=1, M=1) | 86,71 % | 86,69 % | 11 066 | 86,96 % |
| P(S=1 \| aucune observation) | 8,00 % | 7,97 % | 200 000 | 7,60 % |
| P(S=1 \| 5 indices observés) | 76,43 % | 76,66 % | 737 | 76,54 % |
| P(T=1 \| E=1, M=1) | 57,95 % | 58,30 % | 11 066 | 58,43 % |
| P(S=1, T=1 \| F=1) | 21,88 % | 22,04 % | 33 049 | 22,59 % |

```bash
uv run python -m prb.modele_5_indices.comptage
```

`calculs.py` refait plusieurs de ces probabilités formule par formule, comme
on le ferait à la main ; `tests/modele_5_indices/test_calculs.py` vérifie chaque valeur contre
le calcul exact.

Ici, Gibbs n'apporte rien de plus que le calcul exact, qui est instantané sur
un si petit réseau. Son intérêt est pédagogique, et il servira pour
l'apprentissage quand S est caché.

## 4. `apprentissage.py` : retrouver les tables à partir des données

### Sur des pièces complètes (fait)

Quand S est connu (`verite.csv`), apprendre les tables revient à compter :

- P(S = 1) ≈ nombre de pièces défectueuses / nombre de pièces ;
- P(E = 1 | S = 1) ≈ nombre de pièces défectueuses avec E / nombre de pièces
  défectueuses, et de même pour chaque indice et chaque valeur de S.

Le **lissage de Laplace** ajoute une pièce fictive dans chaque case. Il évite
qu'une probabilité apprise vaille exactement 0 % ou 100 % sur un petit
échantillon, ce qui rendrait un indice « impossible ».

`etude_apprentissage.py` répète l'apprentissage sur 30 populations de 50 à
10 000 pièces. L'écart moyen aux vraies tables passe d'environ 12 points
(50 pièces) à moins de 1 point (10 000 pièces), toujours en 1/√n. Le lissage
n'est utile qu'en dessous d'environ 500 pièces. Les graphiques sont dans
`figures/apprentissage_*.png` et le détail dans `help/glossaire.md` (à la racine de `PROJECT`).

```bash
uv run python -m prb.modele_5_indices.apprentissage
uv run python -m prb.modele_5_indices.etude_apprentissage
```

### Quand S est caché (à faire)

Dans `observations.csv`, **S n'est jamais visible**. On tombe alors sur un
problème de poule et d'œuf :

- pour estimer les tables, il faudrait savoir quelles pièces ont le défaut ;
- pour savoir quelles pièces ont le défaut, il faudrait connaître les tables.

Deux méthodes alternent les deux étapes jusqu'à stabilisation :

1. avec les tables actuelles, **deviner** S pour chaque pièce, soit en le
   tirant au sort (Gibbs, rôle de `tirer_s`), soit en gardant sa probabilité
   (algorithme EM) ;
2. avec ces S, **réestimer** les tables en comptant ;
3. recommencer.

Comme le générateur connaît les vraies tables, on pourra mesurer l'écart et
vérifier que la méthode fonctionne.

## Comment les programmes s'enchaînent

```mermaid
flowchart LR
    G["piece_generator.py<br/>réseau + population fictive"] -->|tables| I["inference.py<br/>P(défaut | indices), exact"]
    G -->|verite.csv| A["apprentissage.py<br/>comptage (fait)"]
    G -->|observations.csv| H["Apprentissage S caché<br/>(à faire : EM ou Gibbs)"]
    I -->|tirer_s| Gi["gibbs_simplified.py<br/>P(requête | observations), approché"]
    Gi --> H
    H -->|tables apprises| I
    A -->|tables apprises| I
    I --> Dec["Décision : accepter,<br/>approfondir, écarter<br/>decision.py : seuils 5 % / 80 %"]
```

`decision.py` transforme la probabilité en action : accepter sous 5 %,
écarter à partir de 80 %, approfondir le contrôle entre les deux. Les seuils
sont calculés à partir de coûts fictifs (`seuils_depuis_couts`) ; voir le
glossaire, section 11.

## 5. `aide_decision.py` : le programme pour l'opérateur

C'est le programme d'aide à la décision proprement dit. L'opérateur répond,
pour chaque indice, oui, non ou « non mesuré ». Le programme affiche la
probabilité de sous-extrusion et l'action conseillée. Pour chaque indice
relevé, il donne le facteur par lequel cet indice multiplie ou divise les
chances de défaut. Pour chaque indice non mesuré, il montre la décision qu'on
prendrait s'il était mesuré, et la probabilité que cette mesure change la
décision, ce qui indique la mesure à faire en priorité.

```bash
uv run python -m prb.modele_5_indices.aide_decision                    # questions une à une
uv run python -m prb.modele_5_indices.aide_decision --indices E=1,M=0  # réponse directe
uv run python -m prb.modele_5_indices.aide_decision --tables src/prb/modele_5_indices/population_3d/verite.csv
```

## 6. `demo.py` : la chaîne complète sur des populations

`demo.py` évalue tout le prototype. Il apprend les tables sur une
population, contrôle 10 000 autres pièces et compare les actions au vrai
état. Avec les tables apprises sur 1 000 pièces, le coût moyen est de
0,189 contrôle par pièce, contre 0,177 avec les vraies tables.

```bash
uv run python -m prb.modele_5_indices.demo
uv run python -m prb.modele_5_indices.demo --apprentissage 100 --taux-manquants 0.2
```

`demo.py` juge les pièces par le **calcul exact** (règle de Bayes), pas par
Gibbs. `demo_gibbs.py` refait la même chaîne, mais juge chaque pièce deux
fois avec les mêmes tables apprises : par le calcul exact, puis par une
chaîne de Gibbs propre à la pièce. Il compare plusieurs longueurs de chaîne
(2 000 pièces, graine 42) :

| Tours | Écart moyen | Écart max | Décisions changées | Coût Gibbs | Coût exact | Durée |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 100 | 0,63 % | 14,7 % | 15 (0,8 %) | 0,166 | 0,175 | 0,4 s |
| 1 000 | 0,20 % | 3,9 % | 0 | 0,175 | 0,175 | 3,5 s |
| 5 000 | 0,09 % | 1,6 % | 0 | 0,175 | 0,175 | 17,6 s |

Avec 100 tours, Gibbs change 15 décisions, autant vers « accepter » que vers
« approfondir », sur des pièces proches d'un seuil. Le coût un peu plus bas
de cette ligne vient du hasard, pas d'une meilleure méthode. Avec 20 %
d'indices masqués, les pièces ambiguës sont plus nombreuses : 67 décisions
changent à 100 tours, et encore 15 à 1 000 tours. Sur ce petit réseau, le
calcul exact reste le bon choix pour l'outil : il est instantané et sans
erreur.

```bash
uv run python -m prb.modele_5_indices.demo_gibbs
uv run python -m prb.modele_5_indices.demo_gibbs --taux-manquants 0.2 --tours 100 1000
```
