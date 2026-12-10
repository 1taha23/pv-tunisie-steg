# Tarifs STEG basse tension, usage résidentiel

Grille vérifiée sur le site de la STEG et sur cinq factures réelles d'un même compteur (2025-2026).
Les prix changent par décision : en cas de doute, la dernière facture du client fait foi.

## Énergie : tranche unique, choisie au MOIS

La consommation **mensuelle** (une facture bimestrielle compte pour 2 mois : kWh ÷ 2) désigne la tranche,
et **toute** la consommation est facturée au prix de cette tranche. Ce n'est pas un barème progressif :
301 kWh par mois paient les 301 kWh à 341 mill.

| Consommation par mois | Prix HT | Condition |
|---|---|---|
| ≤ 50 kWh | 62 mill/kWh | abonnement 1 ou 2 kVA seulement (tranche économique) |
| 51 à 100 kWh | 96 mill/kWh | abonnement 1 ou 2 kVA seulement |
| ≤ 200 kWh | 176 mill/kWh | à partir de 3 kVA, toute consommation jusqu'à 200 |
| 201 à 300 kWh | 218 mill/kWh | |
| 301 à 500 kWh | 341 mill/kWh | |
| > 500 kWh | 414 mill/kWh | |

Un abonné à 3 kVA ou plus paie 176 mill même à 40 kWh par mois.

## Le reste de la facture (partie électricité)

| Ligne | Calcul |
|---|---|
| Redevance de puissance | 700 mill × kVA souscrits × mois |
| Contribution aux collectivités locales (CL) | 5 mill/kWh |
| FTE (Fonds de transition énergétique) | 5 mill/kWh (c'est le taux imprimé sur les factures BT) |
| RTT | 0 jusqu'à 25 kWh/mois ; 10 mill/kWh jusqu'à 150 kWh/mois (plafond 1,4 DT/mois) ; 4 mill/kWh au-delà (plafond 2,1 DT/mois de plus) |
| TVA | 7 % sur l'énergie jusqu'à 300 kWh/mois, 13 % au-delà ; 19 % sur la redevance |

La facture comporte aussi le gaz (redevance gaz, consommation), les arriérés et parfois un échéancier
PROSOL : les exclure avant de comparer.

## Exemple réel, recalculé au millime

Facture bimestrielle, 3 kVA, 264 kWh sur deux mois (132 kWh/mois → tranche 176 mill) :

| Ligne | Calcul | Montant |
|---|---|---|
| Énergie | 264 × 0,176 | 46,464 DT |
| Redevance | 0,700 × 3 × 2 | 4,200 DT |
| CL | 264 × 0,005 | 1,320 DT |
| FTE | 264 × 0,005 | 1,320 DT |
| RTT | 132 × 0,010 × 2 | 2,640 DT |
| TVA | 46,464 × 7 % + 4,200 × 19 % | 4,050 DT |
| **Électricité** | | **59,994 DT** |

(La facture imprimait 4,335 DT de TVA : les 0,285 DT d'écart sont 19 % de la redevance gaz de 1,500 DT.)

## Ce que le solaire change sur la facture

- Décret 2016-1123 : compensation annuelle. Le kWh injecté s'efface du kWh consommé ; un solde positif
  est reporté en kWh sur l'année suivante, **jamais payé en argent**.
- Ce qui reste quand la production couvre tout : la redevance de puissance (+ 19 % de TVA), soit
  0,700 × kVA × 12 × 1,19 DT par an (30 DT à 3 kVA).
- Le gain réel dépend aussi de la tranche : un client qui retombe de 320 à 180 kWh par mois change de
  tranche et paie moins cher chaque kWh restant.
