# Vérifications STEG d'une installation BT raccordée

Deux documents font foi : le **dossier type de raccordement d'une IPV au réseau BT** (le gabarit que
l'installateur remplit) et le **référentiel technique STEG des installations photovoltaïques raccordées
au réseau BT**, édition de juillet 2026, auquel le gabarit renvoie (« conformément au référentiel STEG »).
L'édition 2026 a changé plusieurs règles de l'édition 2018 : elles sont signalées « 2026 ».

## Températures de calcul et corrections

Le gabarit calcule à −10 °C (froid, tension maximale) et 85 °C (cellule chaude) :

- Voc(T) = Voc × (1 + β/100 × (T − 25)), β = coefficient de Voc en %/°C (négatif)
- Vmp(T) = Vmp × (1 + β/100 × (T − 25)) (le gabarit applique le coefficient de Voc)
- Isc(T) = Isc × (1 + α/100 × (T − 25)), α = coefficient de Isc en %/°C (positif)
- Imp(T) = Imp × (1 + α/100 × (T − 25))

Exemple : Voc 52,31 V, β −0,25 %/°C → Voc(−10 °C) = 52,31 × (1 + (−0,25)/100 × (−35)) = 56,89 V.

## Chaînes (§ IV.4 du gabarit, § 3.6.2 du référentiel)

| Grandeur | Formule | Rôle |
|---|---|---|
| Nsmax | E inf.(Udcmax onduleur / Voc(−10 °C)) | plafond absolu : au-delà, l'onduleur grille un matin d'hiver |
| Nsmin | E sup.(Umppt min / Vmp(85 °C)) | plancher : en dessous, l'onduleur décroche en été |
| Nsoptimal | E inf.(Umppt max / Vmp(−10 °C)) | au-delà, écrêtage du MPPT les matins froids (sans danger) |
| Npmax (par MPPT) | E inf.(Icc par MPPT / Isc(85 °C)) | courant de court-circuit d'une entrée |
| Npoptimal (par MPPT) | E inf.(Imax par MPPT / Imp(85 °C)) | **condition depuis 2026** : le courant MPP ne doit pas dépasser le courant d'entrée max du MPPT |
| ΣIsc (par MPPT) | 1,25 × Isc(STC) × chaînes sur le MPPT ≤ Icc par MPPT | **2026**, § 3.6.2 |
| Entrées | Np ≤ nombre de MPPT × entrées par MPPT | |
| Rapport de puissance | 0,9 ≤ Pcrête / Pac onduleur ≤ 1,3 | |

Les chaînes se répartissent le plus également possible sur les MPPT ; c'est le MPPT le plus chargé qui
compte pour Npmax, Npoptimal et ΣIsc. Si Npoptimal vaut 0, aucune disposition ne règle le problème :
c'est le couple panneau-onduleur qu'il faut changer.

**Modules bifaciaux (2026) :** protections DC, câbles et chutes de tension se calculent avec Isc et Impp
« BNPI » (éclairement 1 000 + 135 W/m², donnés par la fiche technique), à défaut avec le gain bifacial
maximal.

## Protections DC

- **Interrupteur-sectionneur DC :** Usec > Voc(−10 °C) × Ns ; Isec > 1,25 × Isc × Np.
  (2026 : le coefficient 1,15 de l'édition 2018 est supprimé. Le sectionneur peut être intégré à
  l'onduleur à partir de 40 kVA.)
- **Fusibles de chaîne :** nombre maximal de chaînes en parallèle sans protection
  Ncmax = 1 + IRM / Isc(STC). Si Np ≤ Ncmax, pas de fusibles obligatoires. Sinon, chaînes par dispositif
  de protection ≤ 0,5 × (1 + IRM / Isc max), avec Isc max = 1,25 × Isc(STC).
- **Parafoudre DC (§ 6.2.11) :** Up < 80 % de la tension de tenue aux chocs Uw du matériel protégé,
  < 50 % si le matériel est à plus de 10 m du parafoudre. In ≥ 5 kA. Un parafoudre par entrée MPPT.
  Type 1 (Iimp ≥ 12,5 kA) quand la structure des modules est reliée au paratonnerre : alors deux
  parafoudres de type 1, côté modules et côté onduleur.

Tableau 5 du référentiel 2026 (tenue aux chocs Uw) :

| Tension max du champ | Uw modules (classe A) | Uw onduleur |
|---|---|---|
| ≤ 100 V | 1 500 V | 2 500 V |
| ≤ 150 V | 2 500 V | 2 500 V |
| ≤ 300 V | 4 000 V | 2 500 V |
| ≤ 600 V | 6 000 V | 4 000 V |
| ≤ 1 000 V | 8 000 V | 6 000 V |

Tension max du champ = 1,2 × Voc(STC) × Ns. L'Uw de l'onduleur se lit à sa propre tension DC maximale :
un onduleur 600 V a Uw = 4 000 V, donc Up < 3,2 kV à côté de lui.

## Protections AC

- Différentiel 30 mA dans les habitations ; un différentiel extérieur doit être moins sensible que le
  seuil de courant résiduel interne de l'onduleur (2026 : la fenêtre 300/500 mA de 2018 est supprimée).
- Parafoudre AC : Uc > 1,1 × 230 V = 253 V ; Up ≤ 2,5 kV à l'origine de l'installation, ≤ 1,5 kV si un
  équipement sensible est à moins de 30 m.

## Câbles et chutes de tension (§ VII du gabarit)

- DC : ΔU = 2 × ρ × L × I / S, en % de Umpp de la chaîne ; **≤ 3 %** sur l'ensemble du parcours DC.
- AC : ΔU = b × (ρ × L / S × cos φ + λ × L × sin φ) × I, en % de 230 V ; b = 2 en monophasé, 1 en
  triphasé ; **≤ 3 %** jusqu'au point d'injection.
- Valeurs fixées par le gabarit : ρ cuivre = 0,02314 Ω·mm²/m (aluminium 0,037), λ = 0,00008 Ω/m,
  cos φ = 0,8. L = longueur aller simple.

## Mise à la terre

- Toutes les masses métalliques sur une même liaison équipotentielle, reliée à **une seule** terre,
  commune avec le bâtiment.
- Conducteurs de terre ≥ 6 mm² cuivre, vert-jaune. Conducteur principal de terre selon la section de
  phase S : S < 16 mm² → 10 mm² ; 16 ≤ S ≤ 35 → 16 mm² ; S > 35 → 0,5 × S. Avec paratonnerre : 25 mm²
  minimum dans tous les cas.
- Résistance de terre ≤ 25 Ω ; ≤ 10 Ω avec paratonnerre.
- Cosses étamées ou rondelles bimétal sur cadres aluminium ; câbles DC + et − et liaison équipotentielle
  côte à côte (pas de boucle).

## Raccordement (§ 3.2.1, en kVA AC depuis 2026)

- Pcpv (somme des puissances AC des onduleurs) ≤ puissance souscrite du client.
- Centrale monophasée ≤ 6 kVA ; au-delà, onduleurs triphasés obligatoires.
- Centrale BT triphasée ≤ 200 kVA. Étude de raccordement par la STEG au-delà de 20 kVA.

## À ne pas oublier dans le dossier

- Étiquetage : danger sur les câbles DC, « ne pas ouvrir en charge » sur les sectionneurs, consigne
  d'isolement de l'onduleur.
- Onduleur (2026, annexe 10) : conformité VDE-AR-N 4105, VDE 0124-100, CEI 62109-1 et -2, déclarations CE
  (CEM 2014/30, basse tension 2014/35), documents publiés sur le site du fabricant.
