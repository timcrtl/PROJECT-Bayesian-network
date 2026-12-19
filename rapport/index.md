# Comprendre les réseaux bayésiens, illustrés par l'impression 3D

Ce site est le rapport du projet. Il s'adresse à des lecteurs qui ne
connaissent pas les réseaux bayésiens. Il explique, sur un exemple concret,
comment un réseau bayésien :

- représente des liens de cause à effet entre des variables ;
- calcule une probabilité à partir d'observations (**inférence**) ;
- approche ce calcul par simulation (**échantillonnage de Gibbs**) ;
- retrouve ses probabilités à partir de données (**apprentissage**) ;
- aide à prendre une décision.

L'exemple est le contrôle qualité de pièces imprimées en 3D. Il a été choisi
parce qu'il est concret et assez petit pour tout calculer et tout vérifier.
**Toutes les données et toutes les probabilités sont fictives.**

:::{note}
Version de travail. Les pages de méthode (inférence, Gibbs, apprentissage,
décision) et les sections « Dans le code » des modèles sont rédigées, avec les
lignes de code qui font chaque calcul. Les autres pages ne donnent encore que
leur plan ; elles seront rédigées avant la version préliminaire du 7 janvier
2027.
:::

```{toctree}
:maxdepth: 2
:caption: Le rapport

probleme
reseaux_bayesiens
modeles/index
inference
gibbs
apprentissage
decision
limites
```

```{toctree}
:maxdepth: 1
:caption: Pour aller plus loin

utiliser
glossaire
reference/index
```
