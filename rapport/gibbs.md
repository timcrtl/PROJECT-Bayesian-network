# Estimer par simulation : l'échantillonnage de Gibbs

## L'idée

On part d'une configuration au hasard, puis on retire chaque variable
inconnue sachant les autres, encore et encore. Au bout d'un moment, la part
des tours où la variable vaut 1 approche la probabilité cherchée.

## Tirer une variable sachant les autres

Seuls les facteurs qui contiennent la variable comptent (sa couverture de
Markov). La même écriture sert au diamant et au X.

## Combien de tours faut-il ?

L'erreur diminue comme $1/\sqrt{n}$ : pour la diviser par deux, il faut
quatre fois plus de tours. Les premiers tours (la chauffe) sont écartés.

```{figure} ../src/prb/modele_5_indices/figures/convergence_gibbs_ecart.png
:width: 90%

Écart entre Gibbs et la valeur exacte selon la longueur de la chaîne
(modèle à cinq indices).
```

```{figure} ../src/prb/modele_5_indices/figures/convergence_gibbs_constante.png
:width: 90%

Écart multiplié par $\sqrt{n}$ : il reste à peu près constant, ce qui confirme
la décroissance en $1/\sqrt{n}$.
```

## Gibbs comparé au calcul exact et au comptage

Sur les trois modèles, Gibbs, le calcul exact et le comptage concordent.

## Effet sur les décisions

À 100 tours, quelques décisions changent par rapport au calcul exact ; à
1 000 tours, aucune sur les pièces de la démonstration (`demo_gibbs.py`). Sur
des réseaux aussi petits, le calcul exact reste le meilleur choix.
