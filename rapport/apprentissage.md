# Apprendre les tables à partir de données

## Le principe : compter

Sur des pièces dont on connaît toutes les variables, chaque probabilité
d'une table est une proportion. Par exemple, P(E = 1 | S = 1) est la part des
pièces sous-extrudées qui montrent des espaces visibles.

## Le lissage

Quand une situation est rare, on a peu de pièces pour l'estimer, parfois
aucune. Le lissage ajoute des pièces fictives pour éviter les probabilités
de 0 ou de 1.

## Combien de pièces faut-il ?

```{figure} ../src/prb/modele_5_indices/figures/apprentissage_ecart.png
:width: 90%

Écart entre les tables apprises et les vraies tables selon le nombre de
pièces.
```

```{figure} ../src/prb/modele_5_indices/figures/apprentissage_posterieur_ecart.png
:width: 90%

Effet des tables apprises sur la probabilité de sous-extrusion calculée.
```

## Ce qui reste à faire : les données manquantes

L'apprentissage suppose des pièces complètes. Avec des indices manquants, il
faudrait une autre méthode (EM ou Gibbs). Ce point n'a pas été traité.
