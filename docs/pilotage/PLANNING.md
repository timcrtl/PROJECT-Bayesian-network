# Planning prévisionnel du projet

Mise à jour du 19 décembre 2026. Le projet porte sur le diagnostic de
sous-extrusion et l’aide à la décision lors du contrôle de pièces imprimées en 3D.
Calendrier officiel annoncé par l'encadrant le 17 décembre (il remplace celui
du 14 décembre) : version préliminaire du rapport le 7 janvier 2027, ses
suggestions le 11 janvier, rendu final du rapport et des sources le 15 janvier,
évaluations croisées du 18 au 22 janvier, notes entre le 25 et le 29 janvier.
Le symbole ✓ signale les travaux réalisés.

```mermaid
gantt
    title Réseaux bayésiens pour le contrôle qualité en impression 3D
    dateFormat YYYY-MM-DD
    axisFormat %d/%m
    tickInterval 1week
    todayMarker off

    section Travaux réalisés
    ✓ Notes sur les supports Stanford                :done, stanford, 2026-11-12, 1d
    ✓ Choix du diagnostic de sous-extrusion          :milestone, done, sujet, 2026-11-20, 0d
    ✓ Graphe à six variables et CPT fictives         :done, modele, 2026-11-20, 1d
    ✓ Générateur de pièces synthétiques              :done, generateur, 2026-11-20, 1d
    ✓ Inférence exacte vérifiée par des tests        :done, inference, 2026-11-29, 2d
    ✓ Gibbs et étude de convergence                  :done, gibbs, 2026-12-01, 2026-12-07
    ✓ Apprentissage par comptage, taille et lissage  :done, apprentissage, 2026-12-08, 1d

    section Prototype
    Apprentissage avec indices manquants (si le temps) :cache, 2026-12-21, 2027-01-06
    ✓ Seuils de décision (5 % et 80 %)               :done, seuils, 2026-12-09, 1d
    ✓ Démonstration minimale reproductible           :milestone, done, demo, 2026-12-14, 0d

    section Structures pédagogiques (réunion du 14/12)
    ✓ Finir et tester le modèle à cinq indices         :done, cinq, 2026-12-14, 2026-12-15
    Structures en V, diamant et X et observations clés :structures, 2026-12-18, 2027-01-06

    section Rendu (calendrier du 17/12)
    Rédiger la documentation Sphinx                    :rapport, 2026-12-21, 2027-01-07
    Version préliminaire du rapport                    :milestone, crit, prelim, 2027-01-07, 0d
    Suggestions de l'encadrant                         :milestone, retour, 2027-01-11, 0d
    Corrections après son retour                       :corrections, 2027-01-11, 2027-01-15
    Rendu final du rapport et des sources              :milestone, crit, rendu, 2027-01-15, 0d
    Évaluation croisée de trois rapports               :relectures, 2027-01-18, 2027-01-22
    Notes du PRI et du mini-projet                     :notes, 2027-01-25, 2027-01-29
```

Le [graphe](../../src/prb/modele_5_indices/README.md) décrit le diagnostic et les trois actions possibles.
Les [CPT](../../src/prb/modele_5_indices/CPT.md) servent de référence pour simuler les pièces et vérifier
l’apprentissage. Gibbs est implémenté et comparé au calcul exact.
L’apprentissage est fait sur pièces complètes. L’apprentissage avec
observations manquantes viendra après les structures pédagogiques, si le temps
le permet (réunion du 14 décembre). Les seuils de décision sont fixés depuis le
9 décembre (5 % et 80 %).

## Priorités proposées

| Niveau | Objectif | Preuve d'achèvement envisagée |
| --- | --- | --- |
| Nécessaire | Formaliser un cas d'usage limité et ses hypothèses | Question, variables, utilisateurs et exclusions explicités |
| Nécessaire | Documenter les réseaux bayésiens et les méthodes retenues | Ressources annotées et explications reliées au cas |
| Nécessaire | Implémenter inférence et apprentissage des paramètres dans le périmètre convenu | Exemple reproductible et vérifications de cohérence |
| Nécessaire | Évaluer le prototype et ses limites | Critères définis au cadrage, expériences traçables |
| Nécessaire | Assurer suivi et versionnement | Journal, comptes rendus, dépôt public et historique lisible |
| Nécessaire | Rédiger un rapport pédagogique | Fil conducteur du besoin jusqu'aux résultats et limites |
| Intéressante | Étudier la sensibilité aux paramètres et aux données rares | Comparaisons sur scénarios contrôlés |
| Intéressante | Comparer plusieurs méthodes pertinentes | Protocole commun et discussion des écarts |
| Optionnelle | Ajouter une interface de démonstration | Parcours illustrant les résultats du prototype |
| Optionnelle | Étendre à la structure du graphe ou à un second cas | Seulement après stabilisation du socle |
