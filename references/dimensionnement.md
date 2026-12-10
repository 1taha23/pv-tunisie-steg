# Dimensionnement résidentiel BT

## Productible par gouvernorat

kWh produits par kWc installé et par an, toutes pertes comprises. Source : PVGIS v5.3 (Commission
européenne), base SARAH3, modules à 30° plein sud, 14 % de pertes, au chef-lieu de chaque gouvernorat,
arrondi à 10. La précision de PVGIS est de ±5 à 10 % : inutile d'afficher plus de chiffres.

| Gouvernorat | kWh/kWc/an | Gouvernorat | kWh/kWc/an | Gouvernorat | kWh/kWc/an |
|---|---|---|---|---|---|
| Tunis | 1 600 | Zaghouan | 1 580 | Sfax | 1 700 |
| Ariana | 1 610 | Le Kef | 1 590 | Kasserine | 1 690 |
| Ben Arous | 1 600 | Siliana | 1 610 | Sidi Bouzid | 1 720 |
| Manouba | 1 620 | Sousse | 1 630 | Gabès | 1 730 |
| Bizerte | 1 570 | Monastir | 1 620 | Médenine | 1 820 |
| Béja | 1 560 | Mahdia | 1 630 | Tataouine | 1 850 |
| Jendouba | 1 560 | Kairouan | 1 670 | Gafsa | 1 790 |
| Nabeul | 1 650 | | | Tozeur | 1 780 |
| | | | | Kébili | 1 830 |

Le sud ne produit pas autant de plus qu'on le croit : la chaleur coûte du rendement (environ −0,35 % par °C
pour le silicium cristallin). Une toiture orientée est-ouest ou ombragée produit moins : le dire.

## Règle de taille

1. Consommation annuelle fiable (six factures bimestrielles, ou une année d'index).
2. kWc visé = kWh/an ÷ productible, arrondi au 0,25 kWc, minimum 1 kWc.
3. Panneaux = arrondi supérieur de (kWc visé × 1 000 ÷ Wc du module).
4. Viser 100 % de la consommation, pas plus : en BT résidentiel le surplus n'est jamais payé (décret
   2016-1123, art. 7, report en kWh sur l'année suivante).
5. Limites de raccordement (référentiel STEG BT 2026, § 3.2.1, en kVA AC de l'onduleur) : ≤ puissance
   souscrite ; ≤ 6 kVA en monophasé, onduleurs triphasés obligatoires au-delà ; 200 kVA au plus en BT
   triphasé ; étude de raccordement par la STEG au-delà de 20 kVA.
6. Onduleur : rapport puissance crête / puissance AC entre 0,9 et 1,3.

### Une seule facture

Une facture couvre deux mois. Multipliée par six, elle donne la bonne année seulement si le foyer consomme
pareil toute l'année. Une facture juillet-août d'une maison climatisée peut doubler le résultat ; une
facture mars-avril le sous-estime. Toujours demander les six avant de figer la puissance.

## Subventions (décret 2023-86, en vigueur depuis le 1er janvier 2022)

| Prime | Montant | Conditions |
|---|---|---|
| PROSOL ELEC Économique | 1 500 DT | 0,6 à 1,299 kWc et 1 200 à 1 800 kWh/an |
| Prime PROSOL résidentiel | 500 DT forfaitaires | ≤ 3 kWc et 1 800 à 4 800 kWh/an |

- La prime PROSOL résidentielle est un **forfait de 500 DT**, pas un pourcentage : les anciens barèmes
  (30 % plafonné, 1 450 DT/kWc…) appartiennent à des périodes révolues.
- Crédit PROSOL Économique : 2 000 ou 3 000 DT à 3 %, sur 10 ans, remboursés sur la facture STEG.
- L'ANME a annoncé en 2025 une hausse du plafond de PROSOL Économique, montant non publié à ce jour :
  vérifier auprès de l'ANME avant de promettre un chiffre.
- Commerces et industries : prime FTE de 20 % plafonnée à 200 000 DT (à confirmer auprès de l'ANME).

## Prix du marché

Moitié centrale de 41 devis réels de 12 sociétés tunisiennes (installations BT raccordées, sans batterie) :
**2 400 à 2 900 DT TTC par kWc**. C'est un repère pour un premier chiffre au client ; l'installateur
utilise son propre prix dès qu'il le donne (`--prix-kwc`).

Retour sur investissement simple = (prix installé − prime) ÷ gain annuel sur la facture.
