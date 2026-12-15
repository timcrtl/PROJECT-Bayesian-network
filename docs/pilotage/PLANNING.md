# Planning prévisionnel du projet

Mise à jour du 14 décembre 2026. Le projet porte sur le diagnostic de
sous-extrusion et l’aide à la décision lors du contrôle de pièces imprimées en 3D.
Calendrier fixé avec l'encadrant le 14 décembre : plan du rapport le
7 janvier 2027, documentation envoyée vers la mi-janvier, version gelée la
troisième semaine de janvier (date de travail : mercredi 20 janvier). Le symbole ✓ signale les travaux réalisés.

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
    Réunion : plan du rapport                          :milestone, plan, 2027-01-07, 0d

    section Rendu
    Rédiger la documentation Sphinx                    :rapport, 2026-12-21, 2027-01-13
    Documentation envoyée à l'encadrant                :milestone, envoi, 2027-01-13, 0d
    Corrections après son retour                       :corrections, 2027-01-14, 2027-01-19
    Version finale gelée et distribuée                 :milestone, crit, rendu, 2027-01-20, 0d
    Relectures croisées et notes                       :relectures, 2027-01-20, 2027-01-31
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
