# Glossaire du projet

Ce fichier explique chaque nom qu’on rencontre dans le code de `src/prb/` (surtout `src/prb/modele_5_indices/`).
Les commandes pour lancer les programmes sont dans [`commandes.txt`](commandes.txt).

---

## 1. Les variables du réseau

Toutes valent **0 = non** ou **1 = oui**.

| Variable | Signification | Rôle |
| :---: | --- | --- |
| **S** | Sous-extrusion | Le défaut à estimer. **Jamais visible** au contrôle |
| **E** | Espaces visibles entre les lignes | Indice |
| **M** | Masse trop faible (sous la limite basse) | Indice |
| **T** | Paroi trop mince | Indice |
| **D** | Détail imprimé trop étroit | Indice |
| **F** | Fléchissement excessif sous charge | Indice |

```mermaid
flowchart TD
    S["S · Sous-extrusion"] --> E["E"]
    S --> M["M"]
    S --> T["T"]
    S --> D["D"]
    S --> F["F"]
```

S est le parent des 5 indices. **Une fois S connu, les 5 indices sont indépendants entre eux.**

---

## 2. Notation des probabilités

| Écriture | Se lit |
| --- | --- |
| `P(S=1)` | Probabilité qu'une pièce ait le défaut, sans rien savoir d'autre |
| `P(E=1 \| S=1)` | Parmi les pièces **avec** défaut, proportion qui montre des espaces visibles |
| `P(S=1 \| E=1, M=1)` | Probabilité du défaut **sachant** qu'on a vu E=1 et M=1 |

> **Règle :** à gauche de la barre `|`, ce qu'on cherche ; à droite, ce qu'on sait.
> `P(A | B)` et `P(B | A)` sont deux probabilités différentes : on passe de l'une à l'autre avec la règle de Bayes.

---

## 3. Les tables de probabilités — `piece_generator.py`

### `P_SOUS_EXTRUSION_A_PRIORI = 0.08`
`P(S=1)` : 8 % des pièces ont le défaut. *A priori* = avant toute observation.

### `P_INDICE`
Pour chaque indice X, un couple **`(P(X=1 | S=0), P(X=1 | S=1))`** :

| Indice | Position 0 : pièce **sans** défaut | Position 1 : pièce **avec** défaut |
| :---: | ---: | ---: |
| E | 0,08 | 0,75 |
| M | 0,10 | 0,80 |
| T | 0,12 | 0,65 |
| D | 0,15 | 0,55 |
| F | 0,12 | 0,70 |

- `P_INDICE["E"][1]` = P(E=1 | S=1) = 0,75
- En général : **`P_INDICE[nom][s]` = P(nom=1 | S=s)**
- La probabilité de « non » s'obtient par `1 - valeur`.

Ces deux constantes sont les **vraies tables**, écrites à la main. Ce sont elles que l'apprentissage doit retrouver à partir des données.

---

## 4. Les dictionnaires échangés entre fonctions

| Nom | Contenu | Exemple |
| --- | --- | --- |
| `observations` | Ce qu'on sait d'une pièce. Un indice absent = inconnu (non mesuré). Dans `gibbs` et `probabilite_exacte`, S peut aussi y figurer | `{"E": 1, "M": 1}` |
| `requete` | Ce dont on veut la probabilité | `{"S": 1}` ou `{"S": 1, "T": 1}` |
| `indices` | Les 5 indices, chacun avec une valeur (utilisé par `tirer_s`) | `{"E": 1, "M": 1, "T": 0, "D": 1, "F": 0}` |
| `etat` | Dans `gibbs` : la valeur actuelle de **toutes** les variables. Les observées restent figées, les inconnues changent à chaque tour | `{"S": 1, "E": 1, "M": 1, "T": 0, …}` |
| `inconnus` | Dans `gibbs` : les indices absents des observations | `["T", "D", "F"]` |

---

## 5. Génération des données — `piece_generator.py`

### `generate_pieces(size, seed, missing_rate)`
Tire des pièces fictives selon les vraies tables : d'abord S, puis chaque indice sachant S.
Renvoie, pour chaque pièce, sa ligne complète et sa ligne observée.

| Paramètre | Rôle |
| --- | --- |
| `size` | Nombre de pièces |
| `seed` | Graine du hasard (même graine = mêmes pièces) |
| `missing_rate` | Probabilité de masquer chaque indice dans `observations.csv` |

### Fichiers produits (exemple : `src/prb/modele_5_indices/population_3d/`)

| Fichier | Colonnes | Sert à |
| --- | --- | --- |
| `verite.csv` | `id_piece, S, E, M, T, D, F` — tout est connu | **Apprendre** les tables |
| `observations.csv` | `id_piece, E, M, T, D, F` — **pas de S**, cases vides = indice manquant. C'est ce que voit l'opérateur | **Tester** le réseau |

---

## 6. Inférence exacte — `inference.py`

| Fonction | Ce qu'elle calcule | Remarques |
| --- | --- | --- |
| `p_sous_extrusion_sachant(observations, p_s, p_indice)` | `P(S=1 \| observations)` par la règle de Bayes | **Rapide.** `p_s` et `p_indice` : tables à utiliser (par défaut les vraies, on pourra passer les apprises). Refuse un indice inconnu ou une valeur autre que 0/1 |
| `probabilite_exacte(requete, observations)` | **N'importe quelle** probabilité `P(requete \| observations)` | Additionne la loi jointe sur les 2⁶ = 64 configurations. Sert de **référence** pour vérifier Gibbs. Utilise les vraies tables |

---

## 7. Échantillonnage de Gibbs — `gibbs_simplified.py`

| Fonction | Ce qu'elle fait |
| --- | --- |
| `tirer_s(indices, rng)` | Tire S (0 ou 1) avec la probabilité `P(S=1 \| les 5 indices)` |
| `tirer_indice(nom, s, rng)` | Tire un indice (0 ou 1) avec la probabilité `P(nom=1 \| S=s)` = `P_INDICE[nom][s]` |
| `gibbs(requete, observations, n_iterations, burn_in, rng)` | Estime `P(requete \| observations)` par simulation : à chaque tour, retire S puis chaque indice inconnu, et compte les tours où l'état satisfait la requête |

| Paramètre / variable | Rôle |
| --- | --- |
| `rng` | Générateur de hasard (`random.Random`). Passé en paramètre pour pouvoir fixer la graine et reproduire les résultats |
| `graine` | Nombre qui initialise `rng` : `Random(0)`, `Random(1)`… Même graine = même chaîne |
| `n_iterations` | Nombre total de tours de la chaîne |
| `burn_in` | Nombre de premiers tours jetés, le temps que la chaîne oublie sa valeur de départ arbitraire |
| `compteur` | Nombre de tours comptés où la requête est vraie |

---

## 8. Étude de convergence — `convergence_gibbs.py` et `convergence_gibbs_general.py`

### Réglages de l'étude

| Nom | Contenu |
| --- | --- |
| `REQUETE`, `OBSERVATIONS` | La requête étudiée dans `convergence_gibbs.py` : P(S=1 \| E=1, M=1) |
| `CAS` | Liste des requêtes de la version générale : `(libellé, requête, observations)` |
| `LONGUEURS` | Longueurs de chaîne testées (1 000 à 100 000 tours) |
| `GRAINES` | Graines utilisées : une chaîne par graine (40 chaînes) |
| `BURN_IN` | Burn-in commun à toutes les chaînes (100) |
| `DOSSIER_FIGURES` | Dossier où sont enregistrés les graphiques (`PROJECT/figures`) |

### Fonctions

| Fonction | Ce qu'elle fait |
| --- | --- |
| `estimations(...)` | Lance une chaîne par graine, renvoie la liste des estimations |
| `etudier(requete, observations)` | Pour chaque longueur : moyenne, écart moyen, écart × √n |
| `tracer(resultats)` | Dessine et enregistre les deux graphiques |

### Mesures

| Nom | Signification |
| --- | --- |
| `exact` | Valeur exacte de la probabilité (par `probabilite_exacte`) |
| `moyenne` | Moyenne des estimations des différentes chaînes |
| `ecart_moyen_a_l_exact` | Moyenne des `\|estimation − exact\|` : l'erreur d'**une** chaîne typique, en valeur absolue |
| `ecart_type` | Dispersion des estimations entre les chaînes |
| `n_comptes` | Tours réellement comptés = `n_iterations − burn_in` |
| `produit` | `ecart_moyen_a_l_exact × √n_comptes` : constant si l'erreur suit la loi en 1/√n (vérifié : environ 0,35 à 0,84 selon la requête) |

> ⚠️ Ne pas confondre `ecart_moyen_a_l_exact` (erreur d'**une** chaîne, ≈ 1,2 % pour 1 000 tours)
> avec `|moyenne − exact|` (erreur de la **moyenne** de toutes les chaînes, bien plus petite car les écarts se compensent).

---

## 9. Apprentissage des tables — `apprentissage.py` *(pièces complètes ; S caché à faire)*

### `estimer_tables(pieces, lissage)`
Estime P(S=1) et P(X=1 | S) **par comptage** sur une liste de pièces complètes (S connu).
Renvoie `(p_s, p_indice)`, au **même format** que `P_SOUS_EXTRUSION_A_PRIORI` et `P_INDICE`.

### `apprendre_tables(chemin, lissage)`
Lit `verite.csv`, puis appelle `estimer_tables`.

| Nom | Signification |
| --- | --- |
| `pieces` | Liste de toutes les pièces lues dans le fichier |
| `avec_defaut` | Les pièces où S = 1 |
| `sans_defaut` | Les pièces où S = 0 |
| `p_s` | P(S=1) appris = pièces avec défaut / toutes les pièces |
| `p_indice` | Tables apprises : `{"E": (P(E=1\|S=0), P(E=1\|S=1)), …}` |
| `p_x_s0` | P(X=1 \| S=0) appris = (nombre de X=1 parmi `sans_defaut`) / `len(sans_defaut)` |
| `p_x_s1` | P(X=1 \| S=1) appris = (nombre de X=1 parmi `avec_defaut`) / `len(avec_defaut)` |
| `lissage` | Lissage de Laplace (voir ci-dessous) |

### Le lissage de Laplace

$$
P(X=1 \mid S=s) \approx \frac{\text{compte} + \text{lissage}}{\text{total} + 2 \times \text{lissage}}
$$

On ajoute une pièce fictive dans chaque case. Ça **évite un 0 % appris sur trop peu de pièces**.
Avec `lissage=0`, on obtient la fréquence brute.

Exemple : 3 pièces défectueuses sur 4 montrent E.
Sans lissage : 3/4 = 75 %. Avec `lissage=1` : (3+1)/(4+2) ≈ 67 %.
Si **aucune** des 4 ne montre E : sans lissage 0/4 = 0 %, avec lissage (0+1)/(4+2) ≈ 17 %.

#### Pourquoi ça protège les petits lots (version simple)

Avec peu de pièces, le hasard peut faire qu'un cas **n'apparaisse jamais**. Le comptage
brut en conclut que ce cas est **impossible**. Le lissage empêche cette conclusion.

**Image.** On lance une pièce de monnaie 2 fois et on obtient 2 fois « face ».
- Comptage brut : « face » sort 2 fois sur 2, donc 100 %. « Pile » sort 0 fois sur 2, donc 0 % :
  pile est impossible.
- Bon sens : 2 lancers, c'est trop peu pour affirmer qu'une chose est impossible.

Le lissage applique ce bon sens. Avant de compter, on fait comme si on avait déjà vu une fois
« face » et une fois « pile ». On obtient alors 3/4 pour face et 1/4 pour pile : ça penche vers
face, mais pile reste possible.

**Pourquoi un 0 % est grave ici.** Pour juger une pièce, le réseau **multiplie** les
probabilités de chaque indice. Si l'une vaut 0, tout le produit vaut 0, quels que soient les
autres indices. Un seul 0 % appris par malchance rend le réseau aveugle aux autres indices.

**Pourquoi seulement les petits lots.**

| lot | ce qui se passe |
| --- | --- |
| **petit** (2 pièces défectueuses) | Ajouter 1 pièce fictive pèse lourd : 0/2 devient 1/4. Ça évite le 0 %. |
| **grand** (200 pièces défectueuses) | Ajouter 1 pièce fictive ne pèse presque rien : 150/200 = 75 % devient 151/202 ≈ 74,8 %. Et un 0 % par hasard n'arrive de toute façon pas avec autant de pièces. |

Le lissage s'efface donc tout seul quand les données sont nombreuses. Il ne pèse que lorsqu'il
y a peu de pièces, c'est-à-dire quand on en a besoin.

> **En une phrase :** le lissage empêche le réseau de déclarer impossible ce qu'il n'a
> simplement pas encore vu.

---

## 10. Effet de la taille et du lissage — `etude_apprentissage.py`

### Principe
On tire une population fictive (dont on connaît la vérité), on lui fait apprendre les
**11 probabilités** du réseau, puis on compare chacune à sa vraie valeur :

- P(S=1) : 1 probabilité ;
- P(X=1 | S=0) et P(X=1 | S=1) pour les 5 indices : 10 probabilités.

On recommence avec **30 populations différentes** (graines 0 à 29), pour ne pas conclure
sur un seul tirage chanceux ou malchanceux.

### Réglages

| Nom | Contenu |
| --- | --- |
| `TAILLES` | Nombres de pièces testés : 50, 100, 200, 500, 1 000, 2 000, 5 000, 10 000 |
| `TAILLES_TABLEAU` | Tailles affichées dans le tableau du terminal : 50, 100, 1 000, 10 000 |
| `TAILLES_NUAGE` | Tailles montrées dans la figure des valeurs apprises : 100 et 1 000 |
| `LISSAGES` | 0 (comptage brut) et 1 (lissage de Laplace) |
| `REPETITIONS` | Nombre de populations tirées par taille (30) |
| `NOMS` | Ordre des colonnes d'une pièce : `S, E, M, T, D, F` |
| `VRAIES` | Les 11 vraies probabilités, dans l'ordre de `LIBELLES` |
| `LIBELLES` | Noms courts des 11 probabilités : `P(S=1)`, `E \| S=0`, `E \| S=1`… |
| `COULEURS` | Bleu = sans lissage, orange = avec lissage (mêmes couleurs dans toutes les figures) |

> Une **même population** (même graine) sert aux deux lissages : seule la façon de compter
> change, la comparaison est donc équitable.

### Fonctions

| Fonction | Ce qu'elle fait |
| --- | --- |
| `tirer_pieces(taille, graine)` | Tire une population complète avec `generate_pieces`, **en mémoire** (aucun fichier écrit) |
| `aplatir(p_s, p_indice)` | Range les 11 probabilités dans une liste, dans l'ordre de `LIBELLES` |
| `etudier()` | Pour chaque taille et chaque lissage : apprend les tables sur les 30 populations et compte les échecs |
| `ecarts(tables)` | Tous les écarts \|appris − vrai\| (11 par population) |
| `afficher(resultats)` | Affiche le tableau dans le terminal |
| `tracer_ecart(resultats)` | Figure `apprentissage_ecart.png` |
| `tracer_valeurs(resultats, lissage)` | Figures `apprentissage_valeurs_lissage0.png` et `…_lissage1.png` |

### Les colonnes du tableau affiché

| Colonne | Signification | Exemple |
| --- | --- | --- |
| **taille** | Nombre de pièces dans chaque population. Plus il y en a, plus on a d'exemples pour apprendre | 50 pièces → seulement ~4 défectueuses |
| **lissage** | Manière de compter : 0 = comptage brut, 1 = lissage de Laplace (section 9) | 3/4 = 75 % contre (3+1)/(4+2) ≈ 67 % |
| **écart moyen** | Moyenne des écarts \|appris − vrai\|, en points de pourcentage. 11 écarts × 30 populations = 330 écarts moyennés. Répond à : « *en général*, de combien se trompe-t-on ? » | P(E=1\|S=1) vrai 75 %, appris 70,4 % → écart 4,6 points |
| **pire écart** | Le plus grand de ces 330 écarts. Répond à : « *dans le pire cas*, de combien se trompe-t-on ? » | 75,0 = une probabilité apprise à 0 % alors que la vraie vaut 75 % |
| **tables avec 0 ou 1** | Nombre de populations (sur 30) où au moins une probabilité apprise vaut **exactement** 0 % ou 100 % | Aucune des ~4 pièces défectueuses n'a D → P(D=1\|S=1) = 0 % |
| **échecs** | Nombre de populations sans **aucune** pièce défectueuse : P(X \| S=1) = 0/0, impossible à calculer (`ZeroDivisionError`). Possible seulement sans lissage | 2 populations sur 30 à 50 pièces |

> ⚠️ **Pourquoi un 0 % ou un 100 % appris est grave.** Si le réseau a appris
> P(D=1 | S=1) = 0 %, il « croit » qu'une pièce défectueuse n'a *jamais* de détail trop étroit.
> Toute pièce avec D=1 sera alors déclarée sans défaut **à 100 %**, quels que soient
> les autres indices. Une seule probabilité nulle suffit à bloquer la règle de Bayes.

> ℹ️ Les populations en **échec** sont retirées des autres colonnes : sur la ligne
> « 50 pièces, lissage 0 », le tableau affiche donc « 24/28 » (28 populations utilisables).

### Résultats (8 décembre 2026)

| taille | lissage | écart moyen | pire écart | tables avec 0 ou 1 | échecs |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 50 | 0 | 11,7 | 75,0 | 24/28 | 2 |
| 50 | 1 | 8,2 | 50,0 | 0/30 | 0 |
| 100 | 0 | 7,2 | 45,0 | 10/30 | 0 |
| 100 | 1 | 5,9 | 36,4 | 0/30 | 0 |
| 1 000 | 0 | 2,2 | 14,4 | 0/30 | 0 |
| 1 000 | 1 | 2,2 | 13,3 | 0/30 | 0 |
| 10 000 | 0 | 0,7 | 5,5 | 0/30 | 0 |
| 10 000 | 1 | 0,7 | 5,6 | 0/30 | 0 |

**À retenir :**
- Taille × 10 → erreur ÷ 3 environ : c'est la loi en 1/√n, comme pour Gibbs (section 8).
- Le lissage protège les **petits** échantillons : plus de 0 % ou de 100 %, plus d'échec.
- À partir de 1 000 pièces, le lissage ne change plus rien de visible. On garde `lissage=1` par défaut.

### Les figures (dossier `src/prb/modele_5_indices/figures/`)

**`apprentissage_ecart.png` : l'erreur diminue-t-elle comme prévu ?**
- Axe horizontal : nombre de pièces pour apprendre. Axe vertical : écart moyen (comme dans le tableau).
- Les deux axes sont en **échelle logarithmique** : 100, 1 000 et 10 000 sont à égale distance.
  Sur ce type de graphique, une loi en 1/√n devient une **droite** ; la droite noire en
  pointillés montre cette pente.
- **Lecture :** les deux courbes suivent la droite → l'apprentissage se comporte comme prévu.
  Le bleu (sans lissage) est au-dessus de l'orange sous 500 pièces ; au-delà, les deux
  se confondent.

**`apprentissage_valeurs_lissage0.png` et `…_lissage1.png` : les valeurs apprises sont-elles crédibles ?**
- Une colonne par probabilité. Chaque **point** est la valeur apprise sur **une** population ;
  le **trait noir** est la vraie valeur. Panneau de gauche : 100 pièces ; de droite : 1 000.
- **Lecture :**
  - Les points sont répartis **autour** du trait noir, ni systématiquement au-dessus ni
    au-dessous : l'apprentissage ne se trompe pas dans un sens privilégié.
  - Les colonnes `… | S=1` sont beaucoup plus étalées que les colonnes `… | S=0` :
    elles sont apprises sur ~8 % des pièces seulement.
  - De 100 à 1 000 pièces, les nuages se resserrent nettement.
  - Sans lissage, à 100 pièces, des points sont collés à **100 %** (et un à 0 %) : ce sont
    les probabilités « certaines » dénoncées plus haut. Avec lissage, il n'y en a plus.

### Effet sur le diagnostic : P(S=1 | 5 indices)

Les tables apprises ne servent pas pour elles-mêmes : elles servent à calculer, pour une pièce,
la probabilité qu'elle ait le défaut. On vérifie donc ce chiffre-là.

**Méthode.** Avec 5 indices à 0 ou 1, il n'existe que 2⁵ = **32 pièces possibles**
(de « aucun indice » à « les 5 indices »). Pour chacune, on calcule P(S=1 | ses 5 indices)
deux fois : avec les **vraies** tables et avec les tables **apprises**, puis on compare.

| Nom | Signification |
| --- | --- |
| `CONFIGS` | Les 32 pièces possibles, ex. `{"E": 1, "M": 0, "T": 0, "D": 1, "F": 0}` |
| `p_config(config)` | Vraie fréquence de cette pièce dans la production (« aucun indice » est de loin la plus fréquente) |
| `POIDS` | Les 32 fréquences ; leur somme vaut 1 |
| `POSTERIEURS_VRAIS` | P(S=1 \| indices) avec les vraies tables, pour les 32 pièces |
| `reconstruire(table)` | Inverse de `aplatir` : remet les 11 valeurs au format `(p_s, p_indice)` |
| `posterieurs(table)` | P(S=1 \| indices) avec des tables apprises, pour les 32 pièces (`None` si ces tables jugent la pièce impossible) |
| `bilan_posterieur(tables)` | Calcule les trois colonnes du second tableau |

**Colonnes du second tableau affiché :**

| Colonne | Signification |
| --- | --- |
| **écart moyen** | Écart \|appris − vrai\| sur P(S=1 \| indices), pour une pièce tirée **au hasard dans la production** : les pièces fréquentes comptent plus (moyenne pondérée par `POIDS`) |
| **pire écart** | Le plus grand écart, sur les 32 pièces et les 30 populations |
| **pièces jugées sûres** | Part de la production pour laquelle le réseau appris répond **exactement** 0 % ou 100 % (ou ne peut pas répondre). Le vrai réseau ne le fait jamais |

**Résultats (9 décembre 2026)**

| taille | lissage | écart moyen | pire écart | pièces jugées sûres |
| ---: | ---: | ---: | ---: | ---: |
| 50 | 0 | 4,4 | 99,9 | 78,89 % |
| 50 | 1 | 2,2 | 74,4 | 0 % |
| 100 | 0 | 2,2 | 98,7 | 27,28 % |
| 100 | 1 | 1,5 | 65,2 | 0 % |
| 1 000 | 0 | 0,5 | 31,7 | 0 % |
| 1 000 | 1 | 0,5 | 29,4 | 0 % |
| 10 000 | 0 | 0,2 | 9,3 | 0 % |
| 10 000 | 1 | 0,2 | 9,2 | 0 % |

**Figures :**
- `apprentissage_posterieur_ecart.png` : l'écart moyen selon la taille (même lecture que `apprentissage_ecart.png`).
- `apprentissage_posterieur_lissage0.png` et `…_lissage1.png` : chaque point est une pièce possible
  dans une population. Horizontalement, la réponse du **vrai** réseau ; verticalement, celle du
  réseau **appris**. Sur la diagonale en pointillés, les deux réseaux disent la même chose.

**À retenir :**
- L'écart moyen paraît petit (0,5 point à 1 000 pièces) parce que la plupart des pièces
  n'ont aucun indice : les deux réseaux répondent alors « presque 0 % ».
- Les pièces **ambiguës** (vrai P(S=1) entre 20 et 80 %) sont bien plus mal estimées :
  ±15 à 20 points à 1 000 pièces, ±40 points à 100 pièces. Ce sont justement celles
  pour lesquelles la décision (accepter, contrôler, écarter) sera délicate.
- Sans lissage et avec peu de pièces, le réseau appris répond 0 % pour des pièces qui
  ont en réalité 60 à 99,9 % de chances d'être défectueuses (points sur l'axe du bas).
  Exemple : si toutes les pièces défectueuses vues à l'apprentissage montraient E, le réseau
  « croit » qu'une pièce sans E ne peut pas être défectueuse : toute pièce sans E est
  déclarée saine à 100 %. C'est ce qui arrive le plus souvent à 50 pièces : 24 populations
  sur 28 ont au moins un P(X=1 | S=1) appris à 100 % (dans l'une d'elles, les 5 indices,
  car la seule pièce défectueuse tirée les montrait tous). D'où les 79 % de pièces
  « jugées sûres ».
- Avec lissage, ces réponses absurdes disparaissent : le lissage est indispensable
  dès que l'échantillon d'apprentissage est petit.

## 11. Règle de décision — `decision.py`

Le réseau donne une probabilité p = P(S=1 | indices). L'opérateur, lui, doit
**agir** : accepter la pièce, approfondir le contrôle ou l'écarter.

**D'où viennent les seuils ?** De ce que coûte chaque erreur. Coûts fictifs,
exprimés en « contrôles de confirmation » (un contrôle qui révèle le défaut à
coup sûr) :

| Situation | Coût | Nom dans le code |
| --- | ---: | --- |
| Faire un contrôle de confirmation | 1 | `COUT_CONTROLE` |
| Écarter une bonne pièce (réimpression inutile) | 5 | `COUT_BONNE_ECARTEE` |
| Accepter une pièce défectueuse (livrée, retournée) | 20 | `COUT_DEFECTUEUSE_ACCEPTEE` |

Coût moyen de chaque action : accepter = 20 × p ; approfondir = 1 ;
écarter = 5 × (1 − p). On prend la moins chère. Accepter reste moins cher que
contrôler tant que 20 p < 1, soit **p < 5 %** (`SEUIL_BAS`). Écarter devient
moins cher que contrôler dès que 5 (1 − p) ≤ 1, soit **p ≥ 80 %** (`SEUIL_HAUT`).

| Fonction | Rôle |
| --- | --- |
| `seuils_depuis_couts(...)` | Calcule les deux seuils à partir des trois coûts ; refuse un contrôle si cher qu'il ne servirait jamais |
| `decider(p)` | Renvoie `"accepter"`, `"approfondir"` ou `"écarter"` |
| `decider_piece(observations)` | Inférence puis décision ; accepte des tables apprises |
| `bilan_production()` | Part exacte de la production dans chaque action (vraies tables, 5 indices mesurés) |

**Résultats avec les vraies tables, les 5 indices mesurés :**

| Action | Part des pièces | dont défectueuses | dont bonnes |
| --- | ---: | ---: | ---: |
| Accepter | 85,4 % | 0,35 % | 85,0 % |
| Approfondir | 9,4 % | 2,65 % | 6,8 % |
| Écarter | 5,2 % | 5,00 % | 0,20 % |

**À retenir :**
- Sur 8 % de pièces défectueuses, 0,35 % de la production passe quand même
  (environ 1 pièce défectueuse sur 23) ; 0,2 % de bonnes pièces sont jetées.
- Une pièce **sans aucune mesure** a p = 8 % (le taux de base), au-dessus de 5 % :
  la règle demande de la contrôler. Ne rien mesurer n'est pas « accepter ».
- La zone « approfondir » (5 à 80 %) contient les pièces ambiguës, celles que
  des tables mal apprises estiment le plus mal (section 10). Le contrôle de
  confirmation sert de filet de sécurité précisément là.
- Changer les coûts change les seuils : ce sont des choix de l'entreprise,
  pas des résultats du réseau.
