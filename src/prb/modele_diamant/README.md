# Structure en diamant : filament humide et fléchissement

Deuxième structure demandée à la réunion du 14 décembre 2026, après le
V inversé à cinq indices. Elle sert surtout à **vérifier le code** : les
résultats sont trop pénibles à calculer à la main et difficiles à deviner.
Code : `diamant.py` (ce dossier). Tables : [CPT.md](CPT.md). Tests : `PROJECT/tests/modele_diamant/test_diamant.py`.

## L'histoire en trois lignes

Un filament qui a pris l'humidité extrude mal et colle mal d'une couche à
l'autre. Chacun de ces deux défauts affaiblit la pièce, qui fléchit trop sous
charge. On observe le fléchissement et on cherche le défaut en cause, puis on
remonte jusqu'au filament.

```mermaid
flowchart TD
    H["H · Filament humide"] --> S["S · Sous-extrusion"]
    H --> A["A · Mauvaise adhésion entre couches"]
    S --> F["F · Fléchissement excessif sous charge"]
    A --> F
```

| Nœud | États | Rôle |
| --- | --- | --- |
| H — Filament humide | Oui / non | Cause commune, en amont |
| S — Sous-extrusion | Présente / absente | Premier défaut, déjà présent dans le modèle à cinq indices |
| A — Mauvaise adhésion entre couches | Oui / non | Second défaut |
| F — Fléchissement excessif sous charge | Oui / non | Effet commun, l'indice le plus facile à observer |

La loi jointe se factorise en `P(H) × P(S | H) × P(A | H) × P(F | S, A)`.
Le diamant combine deux structures déjà rencontrées : un V inversé en haut
(H cause S et A) et un V en bas (S et A causent F).

## Tables de probabilités (fictives)

Elles sont dans [CPT.md](CPT.md) : P(H), P(S | H), P(A | H) et P(F | S, A).
Avec ces tables, P(S = présente) vaut 8,75 %, proche des 8 % du modèle à cinq indices.

## Configurations remarquables

On ajoute une observation à la fois et on regarde ce qui bouge. Valeurs
exactes, obtenues en sommant la loi jointe sur les 16 configurations.

| Observations | Requête | Résultat | Lecture |
| --- | --- | ---: | --- |
| aucune → F = oui | P(A) | 10,3 % → 48,4 % | On remonte de l'effet vers une cause |
| F = oui, puis S = présente | P(A) | 48,4 % → 32,1 % | S explique déjà le fléchissement : A devient moins nécessaire |
| F = oui et H = non, puis S = présente | P(A) | 32,6 % → 7,7 % | Même effet, mais bien plus fort une fois H connu |
| S = présente, puis A = oui | P(H) | 51,4 % → 89,4 % | Deux défauts concordants désignent leur cause commune |

**Ce que le diamant apprend en plus du V.** Apprendre que la sous-extrusion
est présente agit sur A par deux chemins qui tirent en sens contraire :

- par le bas (S → F ← A), S suffit à expliquer le fléchissement, donc A
  devient moins probable : c'est l'« explication concurrente » du V ;
- par le haut (S ← H → A), S laisse penser que le filament est humide, donc A
  devient plus probable.

Les deux effets se compensent en partie : A ne baisse que de 16 points.
Quand on sait que le filament est sec (H = non), le chemin du haut est coupé
et A chute de 25 points, jusqu'à 7,7 %. Observer la cause commune rend S et A
indépendants : c'est ce que vérifie `test_s_et_a_independants_sachant_h`.

## Vérification : exact, comptage et Gibbs

Commande : `uv run python -m prb.modele_diamant.diamant` depuis `PROJECT` (sous Windows, définir
`PYTHONIOENCODING=utf-8` pour l'affichage des flèches). Population de
200 000 pièces, Gibbs sur 50 000 tours après 1 000 tours de chauffe.

| Requête | Exact | Comptage | ± 1 σ | Pièces gardées | Gibbs |
| --- | ---: | ---: | ---: | ---: | ---: |
| P(A=1 \| rien) | 10,25 % | 10,35 % | 0,07 % | 200 000 | 10,26 % |
| P(A=1 \| F=1) | 48,38 % | 48,81 % | 0,28 % | 31 858 | 48,84 % |
| P(A=1 \| F=1, S=1) | 32,11 % | 32,51 % | 0,43 % | 11 999 | 32,22 % |
| P(A=1 \| F=1, H=0) | 32,61 % | 32,82 % | 0,34 % | 18 572 | 32,80 % |
| P(A=1 \| F=1, H=0, S=1) | 7,69 % | 7,59 % | 0,36 % | 5 334 | 7,75 % |
| P(H=1 \| S=1) | 51,43 % | 51,13 % | 0,38 % | 17 645 | 51,54 % |
| P(H=1 \| S=1, A=1) | 89,44 % | 89,68 % | 0,48 % | 4 097 | 89,40 % |
| P(H=1 \| F=1) | 41,49 % | 41,70 % | 0,28 % | 31 858 | 41,87 % |

Les trois méthodes concordent à moins de deux écarts-types du comptage.

## Différence avec le Gibbs du modèle à cinq indices

Dans le V inversé, `gibbs_simplified.py` tire S sachant les indices, puis
chaque indice sachant S. Ici, chaque variable a des parents et des enfants.
Le Gibbs du diamant tire donc chaque variable inconnue sachant **toutes** les
autres, en calculant la loi jointe avec cette variable à 0, puis à 1, et en
normalisant. Seuls les facteurs qui contiennent la variable (sa couverture
de Markov) changent d'un cas à l'autre. Cette écriture marche pour n'importe
quel réseau et pourra resservir pour la structure en X.

## Limites et suites

- Probabilités fictives, choisies pour être plausibles et faire apparaître
  les effets ci-dessus. Elles ne viennent pas de mesures.
- L'apprentissage des tables par comptage n'est pas encore branché sur ce
  réseau : il faudra estimer une table à deux parents pour F.
- Prochaine structure : le X proposé par l'encadrant (bobine défectueuse et
  vibrations → défaut → alerte machine et essai sous charge).
