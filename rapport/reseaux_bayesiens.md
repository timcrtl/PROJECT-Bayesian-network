# Qu'est-ce qu'un réseau bayésien ?

## Un graphe de causes et d'effets

Chaque variable est un nœud. Une flèche va d'une cause vers son effet. Le
graphe n'a pas de boucle.

## Une table de probabilités par nœud

Chaque nœud porte une table : la probabilité de ses valeurs pour chaque
combinaison de valeurs de ses parents. Un nœud sans parent porte une
probabilité *a priori*.

## La loi jointe se reconstruit à partir des tables

La probabilité d'une configuration complète est le produit des tables. C'est
ce qui permet de tout calculer avec peu de nombres.

## Ce que le graphe dit sans calcul : l'indépendance conditionnelle

Quand on connaît certaines variables, d'autres n'apportent plus
d'information. Le graphe permet de le lire directement.

## Les formes de base

Chaque forme produit un raisonnement différent.

| Forme | Graphe | Raisonnement | Dans le projet |
| --- | --- | --- | --- |
| V inversé | H → C1, H → C2 | Des indices concordants renforcent l'hypothèse | Modèle à cinq indices |
| V | H1 → C ← H2 | Une cause qui explique l'effet rend l'autre moins probable (explication concurrente) | Dans le diamant et le X |
| Chaîne | H → C1 → C2 | Une fois C1 connu, C2 n'apprend plus rien sur H | Dans le X |
| Diamant | H → S, A → F | Les deux effets se combinent et peuvent tirer en sens contraire | Modèle en diamant |
| X | B, V → P → M, E | Un V en haut et un V inversé en bas, reliés par un nœud | Modèle en X |

Le V et la chaîne ne font pas l'objet d'un modèle à part : ils sont expliqués
ici et se retrouvent à l'intérieur du diamant et du X.
