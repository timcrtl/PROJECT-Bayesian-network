# Tables de probabilités du modèle en X

Valeurs fictives, validées par l'utilisateur le 15 décembre 2026, écrites au début de `x.py`. Graphe et explications : [README.md](README.md).

| Table | Valeur |
| --- | --- |
| P(B = oui) | 5 % |
| P(V = oui) | 10 % |
| P(M = oui \| P) | 10 % si la pièce est bonne, 60 % si elle est défectueuse |
| P(E = oui \| P) | 2 % si la pièce est bonne, 95 % si elle est défectueuse |

| P(P = oui \| B, V) | V = non | V = oui |
| --- | ---: | ---: |
| B = non | 3 % | 40 % |
| B = oui | 60 % | 85 % |

L'alerte de la machine (M) se trompe souvent : 10 % de fausses alertes et
40 % de défauts manqués. L'essai sous charge (E) se trompe rarement : 2 % de
fausses alarmes et 5 % de défauts manqués.

Avec ces tables, P(P = oui) vaut
0,95 × 0,90 × 0,03 + 0,95 × 0,10 × 0,40 + 0,05 × 0,90 × 0,60 + 0,05 × 0,10 × 0,85 = 9,49 %.
