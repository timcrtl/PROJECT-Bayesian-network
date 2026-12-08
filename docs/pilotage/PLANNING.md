# Planning prévisionnel du projet

Mise à jour du 8 décembre 2026. Le projet porte sur le diagnostic de
sous-extrusion et l’aide à la décision lors du contrôle de pièces imprimées en 3D.
Le **vendredi 15 janvier 2027** sert de date de travail, à confirmer avec
l’encadrant. Le symbole ✓ signale les travaux réalisés.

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
    Apprentissage avec S caché (EM ou Gibbs)          :cache, 2026-12-09, 2026-12-13
    Définir les seuils et le contrôle de confirmation :seuils, 2026-12-09, 2026-12-13
    Démonstration minimale reproductible             :milestone, demo, 2026-12-13, 0d

    section Évaluation et rendu
    Évaluer sur une population indépendante           :evaluation, 2026-12-14, 2026-12-19
    Rédiger le rapport pédagogique                   :rapport, 2026-11-23, 2027-01-09
    Marge de fin d’année                             :marge, 2026-12-21, 2027-01-04
    Relecture et reproduction de la démonstration    :relecture, 2027-01-04, 2027-01-15
    Rendu final prévisionnel                         :milestone, crit, rendu, 2027-01-15, 0d
```

Le [graphe](GRAPH.md) décrit le diagnostic et les trois actions possibles.
Les [CPT](CPT.md) servent de référence pour simuler les pièces et vérifier
l’apprentissage. Gibbs est implémenté et comparé au calcul exact.
L’apprentissage est fait sur pièces complètes ; il reste à le faire quand le
défaut S est caché. Les seuils de décision, prévus fin novembre, ne sont pas
encore fixés : ils sont replanifiés avec la démonstration minimale.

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
