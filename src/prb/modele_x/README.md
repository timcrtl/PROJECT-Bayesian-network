# Structure en X : deux causes, un défaut, deux détecteurs

**État au 15 décembre 2026 : pas encore codé.** Ce dossier réserve la place
du troisième modèle. On y mettra, comme pour les deux autres, le code, les
explications (ce fichier) et les tables de probabilités (`CPT.md`).

## Origine

Exemple proposé par l'encadrant à la
[réunion du 14 décembre 2026](../../../../docs/pilotage/REUNION_2026-12-14.md).
Il adapte l'exemple de Stanford (cambriolage ou séisme → alarme → deux
voisins plus ou moins fiables) à l'impression 3D :

- deux causes : bobine de filament défectueuse, vibrations de la structure ;
- une conséquence : le défaut de la pièce ;
- deux détecteurs du défaut : une alerte de la machine (capteur de
  vibrations), peu fiable, et un essai de déformation sous charge, fiable.

```mermaid
flowchart TD
    B["Bobine de filament défectueuse"] --> P["Défaut de la pièce"]
    V["Vibrations de la structure"] --> P
    P --> AL["Alerte de la machine (peu fiable)"]
    P --> ES["Essai sous charge (fiable)"]
```

Lettres des variables, tables de probabilités et configurations
remarquables : à choisir et à valider avant d'écrire le code.

## À faire

- Choisir les lettres et écrire les tables (fictives) dans `CPT.md`.
- Écrire `x.py` sur le modèle de `../modele_diamant/diamant.py` : générateur,
  calcul exact par la loi jointe, Gibbs, comparaison avec le comptage
  (`prb.commun`).
- Trouver environ quatre configurations d'observation remarquables.
- Ajouter les tests dans `PROJECT/tests/modele_x/`.
