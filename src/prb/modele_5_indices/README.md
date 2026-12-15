# Réseau bayésien pour le contrôle qualité en impression 3D

L’opérateur contrôle une pièce terminée d’un modèle donné. Le réseau estime
la probabilité de sous-extrusion à partir des indices relevés sur la pièce.

```mermaid
flowchart TD
    S["S · Sous-extrusion"]
    S --> E["E · Espaces visibles entre les lignes"]
    S --> M["M · Masse sous la limite basse"]
    S --> T["T · Paroi trop mince"]
    S --> D["D · Détail imprimé trop étroit"]
    S --> F["F · Fléchissement excessif sous charge"]
```

Le défaut et les cinq indices sont binaires. Les indices sont supposés
mutuellement indépendants sachant l’état du défaut $S$. La loi jointe se
factorise ainsi.

$$
P(S,E,M,T,D,F)
= P(S)P(E\mid S)P(M\mid S)P(T\mid S)P(D\mid S)P(F\mid S).
$$

Les [tables de probabilités](CPT.md) donnent les paramètres fictifs de la
simulation et des exemples de diagnostic. Chaque indice indisponible est
marginalisé en sommant sur ses deux états possibles.

## Décision de contrôle

La règle de décision utilise la probabilité de sous-extrusion calculée à
partir des observations disponibles. Proposition du 9 décembre 2026
(`decision.py`, dans ce dossier) : **seuil bas 5 %, seuil haut 80 %**.

Les seuils découlent de trois coûts fictifs, exprimés en contrôles de
confirmation : un contrôle coûte 1, une bonne pièce écartée 5, une pièce
défectueuse acceptée 20. On choisit l'action dont le coût moyen est le plus
faible : accepter coûte `20 p`, approfondir `1`, écarter `5 (1 − p)`. D'où
seuil bas = 1/20 et seuil haut = 1 − 1/5. Le contrôle de confirmation est
supposé révéler le défaut à coup sûr ; sa nature concrète reste à préciser.

| Probabilité estimée | Action |
| --- | --- |
| Sous le seuil bas | Accepter la pièce au titre de ce contrôle |
| Du seuil bas inclus au seuil haut exclu | Approfondir le contrôle |
| Au seuil haut ou au-dessus | Écarter la pièce du lot |

**Règle commune à tous les modèles** (décision du 15 décembre 2026). La
probabilité jugée est toujours celle que la pièce présente **au moins un
défaut**. Ici, la sous-extrusion est le seul défaut du réseau : la
probabilité de défaut est donc P(S | indices). Dans le diamant, il y a deux
défauts, et on juge P(S ou A | observations). Les seuils, les coûts et la
fonction `decider` sont les mêmes partout : le diamant les importe de
`decision.py`.
