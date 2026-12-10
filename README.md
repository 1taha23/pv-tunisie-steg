# PV Tunisie : un skill Claude gratuit pour les installateurs photovoltaïques

Donnez à Claude la facture STEG de votre client ou la fiche technique d'un onduleur : il répond avec les
chiffres du dossier STEG, formule et application numérique comprises.

**[⬇️ Télécharger pv-tunisie-steg.zip](https://github.com/1taha23/pv-tunisie-steg/releases/latest/download/pv-tunisie-steg.zip)**

## Ce qu'il fait

- **Facture(s) STEG → installation :** consommation annuelle (avec l'alerte quand une seule facture ne
  suffit pas), kWc, nombre de panneaux, onduleur, prime PROSOL, gain et retour sur investissement.
- **Le piège du panneau en trop :** dites-lui « j'en mets 3 ? ». Il compare avec le calcul et chiffre ce
  que le client perd : la prime PROSOL Économique (1 500 DT) s'arrête à 1,299 kWc, et le surplus de
  production n'est jamais payé.
- **Contrôle STEG :** Nsmax, Nsmin, courants par MPPT (règles 2026), sectionneur, fusibles, parafoudres
  (tableau 5 de 2026), chutes de tension, mise à la terre, limites de raccordement en kVA.
- **Facture expliquée :** énergie, tranche unique, redevance, CL, FTE, RTT, TVA, au millime.

Exemple réel : une facture de 264 kWh sur 55 jours à Sousse, panneaux de 545 Wc.

| | 2 panneaux | 3 panneaux |
|---|---|---|
| Puissance | 1,09 kWc | 1,64 kWc |
| Prime PROSOL | 1 500 DT | 0 DT |
| Gain | ≈ 364 DT/an | ≈ 364 DT/an |
| Retour | 3 à 4,6 ans | 11 à 13 ans |

## Installer

**Dans claude.ai** (sur ordinateur) :

1. Téléchargez **pv-tunisie-steg.zip** (lien ci-dessus) et gardez-le tel quel, sans le décompresser.
2. Ouvrez les **Paramètres**, rubrique **Capacités** : activez l'exécution de code, puis importez le zip
   dans **Skills**. Selon la version de votre compte, le menu peut aussi s'appeler **Personnaliser →
   Plugins → Ajouter → Importer**.
3. Nouvelle conversation : la photo de la facture et « chantier à Sousse, je pose des panneaux de 545 Wc ».

**Dans Claude Code :** `unzip pv-tunisie-steg.zip -d ~/.claude/skills/`

Pas de rubrique Skills sur votre compte ? Créez un **Projet**, collez dans ses connaissances le contenu de
`SKILL.md` et des trois fichiers de `references/`, et travaillez dans ce projet.

## Sources

Référentiel technique STEG des installations PV raccordées au réseau BT (édition juillet 2026), dossier
type de raccordement BT, grille tarifaire STEG BT, décrets 2016-1123 et 2023-86, PVGIS v5.3, 41 devis
réels pour la fourchette de prix.

C'est une aide au calcul : la STEG et l'ANME décident, l'installateur signe son dossier. Une règle a
changé ou un chiffre vous semble faux ? Ouvrez une *issue* sur cette page.

Dossier STEG complet (notes de calcul, unifilaire, annexes) : **[heliopt.com](https://heliopt.com)**
