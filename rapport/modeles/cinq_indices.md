```{include} ../../src/prb/modele_5_indices/README.md
:relative-docs: ../
:relative-images:
```

## Tables de probabilités

```{include} ../../src/prb/modele_5_indices/CPT.md
:relative-docs: ../
:relative-images:
:heading-offset: 0
```

## Dans le code

Le modèle à cinq indices sert d'exemple tout au long du rapport. Son code est
donc détaillé dans les pages de méthode :

| Question | Fichier et fonction | Expliqué dans |
| --- | --- | --- |
| Où sont les tables ? | `piece_generator.py` : `P_SOUS_EXTRUSION_A_PRIORI`, `P_INDICE` | {doc}`../inference` |
| Comment fabrique-t-on des pièces ? | `piece_generator.py` : `generate_pieces` | {doc}`../apprentissage` |
| Comment calcule-t-on P(S = 1 \| indices) ? | `inference.py` : `p_sous_extrusion_sachant` | {doc}`../inference` |
| Et une question quelconque ? | `inference.py` : `probabilite_exacte` | {doc}`../inference` |
| Comment fonctionne Gibbs ? | `gibbs_simplified.py` : `tirer_s`, `tirer_indice`, `gibbs` | {doc}`../gibbs` |
| Comment apprend-on les tables ? | `apprentissage.py` : `estimer_tables` | {doc}`../apprentissage` |
| Comment décide-t-on ? | `decision.py` : `seuils_depuis_couts`, `decider` | {doc}`../decision` |

### Le calcul à la main, écrit en Python

`calculs.py` écrit chaque formule de la règle de Bayes en une ligne, sans
boucle. C'est le fichier à lire en premier pour faire le lien entre les
formules et le code :

```{literalinclude} ../../src/prb/modele_5_indices/calculs.py
:language: python
:lines: 10-15
:lineno-match:
:caption: src/prb/modele_5_indices/calculs.py
```

La troisième ligne est la formule de la page {doc}`../inference` avec E = 1 et
M = 1 :

$$
P(S=1 \mid E=1, M=1) = \frac{P(S=1)\,P(E \mid S=1)\,P(M \mid S=1)}
{P(S=1)\,P(E \mid S=1)\,P(M \mid S=1) + P(S=0)\,P(E \mid S=0)\,P(M \mid S=0)}
$$

`P_INDICE["E"][1]` se lit P(E = 1 | S = 1) et `P_INDICE["E"][0]` se lit
P(E = 1 | S = 0).
