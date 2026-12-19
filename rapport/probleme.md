# Le problème : faut-il garder cette pièce ?

## La situation

Un opérateur contrôle une pièce imprimée en 3D, une fois terminée. Le défaut
qui l'intéresse, la sous-extrusion (la buse a déposé trop peu de matière), ne
se voit pas directement. Il ne relève que des indices sur la pièce.

## Trois actions possibles

Avec ces indices, l'opérateur doit choisir : **accepter** la pièce,
**approfondir le contrôle** ou l'**écarter** du lot. Chaque erreur a un coût :
garder une pièce défectueuse, jeter une bonne pièce, contrôler pour rien.

## Pourquoi raisonner en probabilités

Aucun indice n'est certain : un indice peut apparaître sur une bonne pièce ou
manquer sur une mauvaise. On cherche donc la probabilité que la pièce soit
défectueuse, sachant ce qu'on a relevé. Un réseau bayésien fait ce calcul.

## Ce que le projet ne fait pas

Le projet ne produit pas un outil de contrôle réel. Les probabilités sont
fictives, choisies pour être plausibles et faire apparaître les raisonnements.
