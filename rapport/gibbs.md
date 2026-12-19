# Estimer par simulation : l'échantillonnage de Gibbs

Le calcul exact parcourt toutes les configurations. L'échantillonnage de Gibbs
fait autrement : il **fabrique une longue suite de configurations
plausibles** et compte combien vérifient la requête. Il ne donne qu'une
approximation, mais son coût ne double pas à chaque variable ajoutée.

## L'idée

1. On fixe les variables observées à leur valeur. Elles ne bougent plus.
2. On donne une valeur arbitraire (ici 0) à chaque variable inconnue.
3. À chaque **tour**, on retire au sort chaque variable inconnue, **sachant
   la valeur actuelle de toutes les autres**.
4. Après assez de tours, la part des tours où la requête est vraie approche
   P(requête | observations).

Les premiers tours dépendent encore du départ arbitraire. On les écarte : c'est
la **chauffe** (`burn_in` dans le code).

## Tirer une valeur au sort : `rng.random() < p`

Tout le code repose sur une seule ligne :

```python
int(rng.random() < p)
```

`rng.random()` donne un nombre uniforme entre 0 et 1. Il est inférieur à `p`
avec une probabilité exactement égale à `p`. La ligne vaut donc 1 avec la
probabilité `p` et 0 sinon : c'est un tirage de Bernoulli. Le même tirage sert
au générateur de pièces.

## Gibbs sur le modèle à cinq indices

Dans le V inversé, chaque variable n'a qu'un voisin utile :

- S dépend des cinq indices : on le tire avec P(S = 1 | indices actuels),
  calculé par la règle de Bayes de la page {doc}`inference` ;
- chaque indice ne dépend que de S : on le tire avec P(X = 1 | S), lu dans
  la table.

```{literalinclude} ../src/prb/modele_5_indices/gibbs_simplified.py
:language: python
:pyobject: tirer_s
:lineno-match:
:caption: src/prb/modele_5_indices/gibbs_simplified.py
```

```{literalinclude} ../src/prb/modele_5_indices/gibbs_simplified.py
:language: python
:pyobject: tirer_indice
:lineno-match:
```

La boucle principale :

```{literalinclude} ../src/prb/modele_5_indices/gibbs_simplified.py
:language: python
:pyobject: gibbs
:lineno-match:
```

| Code | Rôle |
| --- | --- |
| `inconnus = [...]` | Les indices non observés : ce sont eux qu'on va tirer |
| `etat = {"S": 0, ..., **observations}` | Départ arbitraire ; les observations écrasent les 0 et restent fixes |
| `etat["S"] = tirer_s(...)` | Étape 1 : S sachant les cinq indices actuels (observés ou tirés) |
| `etat[nom] = tirer_indice(nom, etat["S"], ...)` | Étape 2 : chaque indice inconnu sachant le S qu'on vient de tirer |
| `if t >= burn_in and all(...)` | Après la chauffe, on compte les tours où la requête est vraie |
| `compteur / (n_iterations - burn_in)` | La fréquence observée, qui estime la probabilité |

Exemple : `gibbs({"S": 1}, {"E": 1, "M": 1}, 50000, 1000, Random(0))` estime
P(S = 1 | E = 1, M = 1). E et M restent à 1 ; S, T, D et F sont retirés à
chaque tour. La valeur exacte est 86,7 %.

## Le cas général : tirer une variable sachant toutes les autres

Dans le diamant et le X, une variable peut avoir des parents **et** des
enfants. La loi de X sachant toutes les autres variables (notées « reste »)
s'obtient à partir de la loi jointe :

$$
P(X=1 \mid \text{reste}) =
\frac{P(X=1, \text{reste})}{P(X=0, \text{reste}) + P(X=1, \text{reste})}
$$

Il suffit donc de calculer la loi jointe deux fois, avec X à 1 puis à 0, et de
normaliser. C'est ce que fait le Gibbs du diamant :

```{literalinclude} ../src/prb/modele_diamant/diamant.py
:language: python
:pyobject: gibbs
:lineno-match:
:caption: src/prb/modele_diamant/diamant.py
```

| Code | Mathématiques |
| --- | --- |
| `etat[nom] = 1` puis `p1 = proba_jointe(...)` | $p_1 = P(X=1, \text{reste})$ |
| `etat[nom] = 0` puis `p0 = proba_jointe(...)` | $p_0 = P(X=0, \text{reste})$ |
| `int(rng.random() * (p0 + p1) < p1)` | Vaut 1 avec la probabilité $p_1 / (p_0 + p_1)$ |

La dernière ligne évite une division : `u * (p0 + p1) < p1` équivaut à
`u < p1 / (p0 + p1)`.

**Pourquoi seuls quelques facteurs comptent.** La loi jointe est un produit de
tables. Les facteurs qui ne contiennent pas X sont les mêmes dans $p_0$ et
$p_1$ et se simplifient dans le rapport. Restent la table de X et celles de
ses enfants : c'est la **couverture de Markov** de X. Par exemple, pour S dans
le diamant :

$$
P(S=1 \mid h, a, f) =
\frac{P(S=1 \mid h)\,P(f \mid S=1, a)}
{P(S=0 \mid h)\,P(f \mid S=0, a) + P(S=1 \mid h)\,P(f \mid S=1, a)}
$$

Le code ne fait pas cette simplification lui-même : il recalcule toute la
loi jointe, ce qui reste rapide sur quatre ou cinq variables et marche sans
changement pour n'importe quel réseau. Le X utilise exactement la même
fonction (voir {doc}`modeles/x`).

Le Gibbs du modèle à cinq indices est le cas particulier où la couverture de
Markov de S est l'ensemble des cinq indices et celle de chaque indice est S
seul.

## Combien de tours faut-il ?

L'estimation est une fréquence sur $n$ tours. Son erreur diminue comme
$1/\sqrt{n}$ : pour la diviser par deux, il faut quatre fois plus de tours.

```{figure} ../src/prb/modele_5_indices/figures/convergence_gibbs_ecart.png
:width: 90%

Écart entre Gibbs et la valeur exacte selon la longueur de la chaîne
(modèle à cinq indices, `convergence_gibbs_general.py`).
```

```{figure} ../src/prb/modele_5_indices/figures/convergence_gibbs_constante.png
:width: 90%

Écart multiplié par $\sqrt{n}$ : il reste à peu près constant, ce qui confirme
la décroissance en $1/\sqrt{n}$.
```

## Gibbs comparé au calcul exact et au comptage

Pour chaque réseau, la fonction `comparer` calcule chaque configuration
remarquable des trois façons et les affiche côte à côte :

```{literalinclude} ../src/prb/modele_diamant/diamant.py
:language: python
:pyobject: comparer
:lineno-match:
```

Sur les trois modèles, les trois méthodes concordent à moins d'un point près (tableaux dans {doc}`modeles/diamant` et {doc}`modeles/x`).

## Effet sur les décisions

À 100 tours, quelques décisions changent par rapport au calcul exact ; à
1 000 tours, aucune sur les pièces de la démonstration (`demo_gibbs.py`). Sur
des réseaux aussi petits, le calcul exact reste le meilleur choix. Gibbs
devient utile quand le nombre de configurations est trop grand pour les
énumérer.
