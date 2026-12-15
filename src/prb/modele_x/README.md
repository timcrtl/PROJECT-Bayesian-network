# Structure en X : deux causes, un défaut, deux détecteurs

Troisième structure demandée à la réunion du 14 décembre 2026, après le
V inversé à cinq indices et le diamant. Comme le diamant, elle sert surtout à
**vérifier le code** : le calcul à la main est long et certains résultats
sont difficiles à deviner.
Code : `x.py` (ce dossier). Tables : [CPT.md](CPT.md). Tests : `PROJECT/tests/modele_x/`.

## L'histoire en trois lignes

Une bobine de filament défectueuse ou des vibrations de la structure peuvent
rendre une pièce défectueuse. Deux contrôles signalent le défaut : l'alerte
de la machine, peu fiable, et un essai de déformation sous charge, fiable. On
lit les contrôles pour juger la pièce, puis on remonte à la cause.

Exemple proposé par l'encadrant
([réunion du 14 décembre 2026](../../../../docs/pilotage/REUNION_2026-12-14.md)).
Il adapte l'exemple de Stanford : cambriolage ou séisme → alarme → deux
voisins plus ou moins fiables.

```mermaid
flowchart TD
    B["B · Bobine de filament défectueuse"] --> P["P · Pièce défectueuse"]
    V["V · Vibrations de la structure"] --> P
    P --> M["M · Alerte de la machine (peu fiable)"]
    P --> E["E · Essai sous charge anormal (fiable)"]
```

| Nœud | États | Rôle |
| --- | --- | --- |
| B — Bobine de filament défectueuse | Oui / non | Première cause, en amont |
| V — Vibrations de la structure | Oui / non | Seconde cause, indépendante de B |
| P — Pièce défectueuse | Oui / non | Le défaut, au centre du X ; c'est lui qu'on juge |
| M — Alerte de la machine | Oui / non | Détecteur peu fiable : fausses alertes et oublis fréquents |
| E — Essai sous charge anormal | Oui / non | Détecteur fiable |

La loi jointe se factorise en `P(B) × P(V) × P(P | B, V) × P(M | P) × P(E | P)`.
Le X combine un V en haut (B et V causent P) et un V inversé en bas (P
cause M et E). Tout passe par P : c'est le seul lien entre le haut et le bas.

## Tables de probabilités (fictives)

Elles sont dans [CPT.md](CPT.md) : P(B), P(V), P(P | B, V), P(M | P) et
P(E | P). Avec ces tables, une pièce sur dix environ est défectueuse :
P(P = oui) = 9,49 %.

## Configurations remarquables

On ajoute une observation à la fois et on regarde ce qui bouge. Valeurs
exactes, obtenues en sommant la loi jointe sur les 32 configurations.

| Observations | Requête | Résultat | Lecture |
| --- | --- | ---: | --- |
| aucune → M = oui, ou bien E = oui | P(P) | 9,5 % → 38,6 %, ou bien 83,3 % | Le détecteur fiable pèse bien plus que le peu fiable |
| M = oui, puis E = non (ou E = oui) | P(P) | 38,6 % → 3,1 % (ou 96,8 %) | En cas de désaccord, l'essai l'emporte ; s'ils concordent, quasi-certitude |
| E = oui, puis V = oui (ou V = non) | P(B) | 27,8 % → 9,8 % (ou 38,8 %) | Les vibrations expliquent le défaut : la bobine est en partie innocentée |
| P = oui, puis E = oui | P(B) | 32,9 % → 32,9 % | Une fois le défaut connu, les détecteurs n'apprennent plus rien sur les causes |

**Ce que le X apprend en plus du diamant.** Dans le diamant, deux chemins
reliaient S et A. Dans le X, il n'y a qu'un passage, par P, et il se
comporte de deux façons opposées :

- **P inconnu**, le passage est ouvert : un essai anormal fait monter les
  deux causes, et les causes se font ensuite concurrence (explication
  concurrente, comme dans le V) ;
- **P connu**, le passage est fermé : B et V ne disent plus rien sur M et E,
  et M et E ne disent plus rien l'un sur l'autre. C'est ce que vérifie
  `test_le_defaut_fait_ecran`.

Sans aucune observation, B et V sont indépendants : savoir qu'il y a des
vibrations ne change pas P(B) = 5 %. Ils ne deviennent liés qu'à partir du
moment où l'on observe P ou l'un de ses détecteurs.

Remarque : l'alerte de la machine vient d'un capteur de vibrations. Elle
monte P(V) de 10 % à 21 %, mais seulement parce qu'elle laisse penser que la
pièce est défectueuse. Le X suppose que le capteur réagit au défaut, pas aux
vibrations directement. Une flèche V → M serait plus réaliste, mais
casserait la forme en X demandée. Décision de l'utilisateur (15 décembre
2026) : on garde P → M sans flèche V → M.

## Vérification : exact, comptage et Gibbs

Commande : `uv run python -m prb.modele_x.x` depuis `PROJECT` (sous Windows,
définir `PYTHONIOENCODING=utf-8` pour l'affichage des flèches). Population de
200 000 pièces, Gibbs sur 50 000 tours après 1 000 tours de chauffe. Le
Gibbs est le même que celui du diamant : chaque variable inconnue est tirée
sachant toutes les autres.

| Requête | Exact | Comptage | ± 1 σ | Pièces gardées | Gibbs |
| --- | ---: | ---: | ---: | ---: | ---: |
| P(P=1 \| rien) | 9,49 % | 9,47 % | 0,07 % | 200 000 | 9,19 % |
| P(P=1 \| M=1) | 38,62 % | 38,28 % | 0,28 % | 29 400 | 37,94 % |
| P(P=1 \| E=1) | 83,28 % | 83,09 % | 0,25 % | 21 643 | 83,21 % |
| P(P=1 \| M=1, E=0) | 3,11 % | 3,13 % | 0,13 % | 18 363 | 3,16 % |
| P(P=1 \| M=1, E=1) | 96,76 % | 96,76 % | 0,17 % | 11 037 | 96,69 % |
| P(B=1 \| E=1) | 27,77 % | 27,24 % | 0,30 % | 21 643 | 27,47 % |
| P(B=1 \| E=1, V=1) | 9,81 % | 8,98 % | 0,32 % | 8 221 | 9,70 % |
| P(B=1 \| P=1) | 32,93 % | 32,34 % | 0,34 % | 18 938 | 32,75 % |
| P(B=1 \| P=1, E=1) | 32,93 % | 32,39 % | 0,35 % | 17 983 | 32,90 % |

Le comptage concorde avec l'exact à moins de deux écarts-types, sauf
P(B=1 | E=1, V=1) : 2,6 écarts-types, un écart qu'on attend de temps en temps
sur neuf requêtes. Gibbs est à moins d'un point de l'exact partout.

## Aide à la décision : deux versions

Comme pour le diamant, deux programmes pour l'opérateur, avec la même règle
(accepter sous 5 %, écarter à partir de 80 %, approfondir entre les deux).
Ici, le défaut est un nœud du réseau : P(défaut) = P(P = oui). Sans rien
mesurer, elle vaut 9,5 % : il faut approfondir.

| Programme | D'où viennent les tables | Comment la probabilité est calculée |
| --- | --- | --- |
| `aide_decision_comptage.py` | Apprises par comptage sur une population générée (5 000 pièces par défaut, lissage 1) | Exactement, sur les 32 configurations, avec les tables apprises |
| `aide_decision_gibbs.py` | Vraies tables (ou apprises avec `--apprendre N`) | Une chaîne de Gibbs par probabilité (20 000 tours par défaut) |

Le code commun est dans `aide_decision_commune.py`. Le programme demande B,
V, M et E, mais pas P : c'est le défaut que l'on cherche, pas une mesure.

| Relevé | P(défaut) | Décision |
| --- | ---: | --- |
| Rien | 9,5 % | Approfondir |
| Alerte de la machine seule | 38,6 % | Approfondir ; l'essai sous charge tranche à coup sûr |
| Essai anormal | 83,3 % | Écarter |
| Essai normal | 0,5 % | Accepter |
| Alerte et vibrations | 81,4 % | Écarter, de justesse |

**Apprentissage par comptage.** La table de P a quatre lignes, une par
couple (B, V). Le couple « bobine défectueuse et vibrations » ne concerne
que 0,5 % des pièces, soit environ 25 pièces sur 5 000 : c'est la ligne la
moins précise (écart de 6 points sur la graine 0).

```bash
uv run -m prb.modele_x.aide_decision_comptage --observations M=1
uv run -m prb.modele_x.aide_decision_gibbs --observations M=1,V=1 --comparer
```

## Limites et suites

- Probabilités fictives, choisies pour être plausibles et faire apparaître
  les effets ci-dessus, validées par l'utilisateur le 15 décembre 2026. Elles
  ne viennent pas de mesures.
- Le capteur de vibrations ne réagit ici qu'au défaut (voir la remarque plus
  haut).
- L'apprentissage par comptage suppose des pièces complètes : B, V et P sont
  connus pour chaque pièce d'apprentissage. Avec des valeurs manquantes, il
  faudra une autre méthode (EM ou Gibbs).
- La règle de décision et ses coûts viennent du modèle à cinq indices.
