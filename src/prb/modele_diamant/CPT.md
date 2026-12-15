# Tables de probabilités du modèle en diamant

Valeurs fictives, écrites au début de `diamant.py`. Graphe et explications : [README.md](README.md).

| Table | Valeur |
| --- | --- |
| P(H = oui) | 15 % |
| P(S = présente \| H) | 5 % si filament sec, 30 % si humide |
| P(A = oui \| H) | 5 % si filament sec, 40 % si humide |

| P(F = oui \| S, A) | A = non | A = oui |
| --- | ---: | ---: |
| S = absente | 5 % | 70 % |
| S = présente | 60 % | 95 % |

Avec ces tables, P(S = présente) vaut 0,15 × 0,30 + 0,85 × 0,05 = 8,75 %,
proche des 8 % du modèle à cinq indices.
