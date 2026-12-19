# Calculer une probabilité : l'inférence exacte

## La règle de Bayes sur un exemple à la main

Avec le modèle à cinq indices : sans rien relever, la probabilité de
sous-extrusion vaut 8 %. Avec des espaces visibles entre les lignes (E), elle
passe à 44,9 %. Si la masse est aussi trop faible (M), elle monte à 86,7 %.
Le calcul se fait à la main, ligne par ligne (`calculs.py`).

## Les indices non relevés : la marginalisation

Un indice qu'on n'a pas mesuré est laissé inconnu. On additionne sur ses
valeurs possibles, ce qui revient ici à l'ignorer.

## Le calcul général : additionner la loi jointe

Pour n'importe quelle question, on parcourt toutes les configurations
compatibles avec les observations et on additionne leurs probabilités
(64 configurations pour le modèle à cinq indices, 16 pour le diamant, 32 pour
le X).

## La vérification par comptage

On génère une grande population de pièces et on compte celles qui présentent
les observations. Moins efficace, mais juste à coup sûr : c'est la référence
demandée par l'encadrant pour juger les autres méthodes.

## Limite : le nombre de configurations double à chaque variable

Le calcul exact devient trop long sur un grand réseau. D'où les méthodes
approchées, comme Gibbs.
