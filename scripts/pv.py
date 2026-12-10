#!/usr/bin/env python3
"""Calculs PV pour installateurs en Tunisie (BT, raccordé réseau STEG).

Sorties en français, chiffres à la virgule. Aucune dépendance : Python 3 standard.

    python3 pv.py facture   --kwh 264 --mois 2 --kva 3
    python3 pv.py annee     --factures "2026-01-16:2026-03-12:264"
    python3 pv.py dimension --kwh-an 1720 --gouvernorat sousse --wc 545 --kva 3 --phase mono
    python3 pv.py chaines   --voc 49.5 --vmp 41.6 --isc 13.9 --imp 13.1 --beta-voc -0.25 --alpha-isc 0.045 \
                            --wc 545 --udcmax 600 --mppt-min 90 --mppt-max 520 --imax 16 --icc 20 \
                            --nb-mppt 2 --entrees 1 --pac 3 --ns 6 --np 1
    python3 pv.py chute     --cote dc --longueur 25 --section 4 --courant 13.1 --tension 250

Sources : référentiel technique STEG BT (éd. juillet 2026) et dossier type de raccordement BT,
grille tarifaire STEG BT résidentielle, décret 2016-1123, décret 2023-86 (PROSOL), PVGIS v5.3.
Le détail est dans ../references/.
"""
import argparse
import math
import sys
from datetime import date

# ---------------------------------------------------------------- données

# Productible final, kWh/kWc/an, pertes comprises (PVGIS v5.3, SARAH3, 30° plein sud,
# 14 % de pertes), au chef-lieu de chaque gouvernorat, arrondi à 10.
PRODUCTIBLE = {
    'tunis': 1600, 'ariana': 1610, 'ben_arous': 1600, 'manouba': 1620,
    'bizerte': 1570, 'beja': 1560, 'jendouba': 1560, 'nabeul': 1650,
    'zaghouan': 1580, 'kef': 1590, 'siliana': 1610,
    'sousse': 1630, 'monastir': 1620, 'mahdia': 1630, 'kairouan': 1670,
    'sfax': 1700, 'kasserine': 1690, 'sidi_bouzid': 1720,
    'gabes': 1730, 'medenine': 1820, 'tataouine': 1850,
    'gafsa': 1790, 'tozeur': 1780, 'kebili': 1830,
}
ALIAS_GOUV = {'béja': 'beja', 'ben arous': 'ben_arous', 'le kef': 'kef', 'sidi bouzid': 'sidi_bouzid',
              'gabès': 'gabes', 'médenine': 'medenine', 'kébili': 'kebili', 'la manouba': 'manouba'}

# STEG BT résidentiel, « tranche unique » : la consommation MENSUELLE choisit la tranche et TOUTE
# la consommation est facturée à son prix. Les deux premières tranches (économiques) sont
# réservées aux abonnements de 1 à 2 kVA. Prix HT en DT/kWh.
TRANCHES = [  # (jusqu'à kWh/mois, prix, kVA max)
    (50, 0.062, 2), (100, 0.096, 2), (200, 0.176, None), (300, 0.218, None), (500, 0.341, None), (None, 0.414, None)]
REDEVANCE_DT_KVA_MOIS = 0.700
CL_DT_KWH = 0.005       # contribution aux collectivités locales
FTE_DT_KWH = 0.005      # Fonds de transition énergétique (imprimé à 5 mill sur les factures BT)
RTT = dict(exo=25, bas=150, prix_bas=0.010, plaf_bas=1.4, prix_haut=0.004, plaf_haut=2.1)  # par mois
TVA_ENERGIE_BAS, TVA_ENERGIE_HAUT, SEUIL_TVA = 0.07, 0.13, 300  # kWh/mois
TVA_REDEVANCE = 0.19

PRIX_KWC_TTC = (2400, 2900)   # moitié centrale de 41 devis réels (12 sociétés), DT TTC/kWc, sans batterie

PROSOL = [  # décret 2023-86 ; la première règle qui s'applique l'emporte
    dict(nom='PROSOL ELEC Économique', prime=1500, kwc=(0.6, 1.299), kwh=(1200, 1800)),
    dict(nom='Prime PROSOL résidentiel', prime=500, kwc=(0, 3), kwh=(1800, 4800)),
]

T_MIN, T_MAX = -10, 85            # °C, températures de calcul du dossier type
UW = [  # référentiel 2026, Tableau 5 : (tension max du champ, Uw modules classe A, Uw onduleur), V
    (100, 1500, 2500), (150, 2500, 2500), (300, 4000, 2500), (600, 6000, 4000), (1000, 8000, 6000)]
MONO_MAX_KVA, TRI_MAX_KVA, ETUDE_KVA = 6, 200, 20
RHO_CU, LAMBDA, COS, SIN, VE = 0.02314, 0.00008, 0.8, 0.6, 230
CHUTE_MAX = 3.0


def f(x, d=2):
    """Nombre à la française : virgule décimale, espace pour les milliers."""
    s = f'{abs(x):,.{d}f}'.replace(',', '\u202f').replace('.', ',')
    return ('−' if x < 0 and float(s.replace('\u202f', '').replace(',', '.')) != 0 else '') + s


def ok(b):
    return '✅' if b else '❌'


# ---------------------------------------------------------------- facture

def prix_tranche(kwh_mois, kva):
    for haut, prix, kva_max in TRANCHES:
        if kva_max is not None and kva > kva_max:
            continue
        if haut is None or kwh_mois <= haut:
            return prix
    return TRANCHES[-1][1]


def facture_electricite(kwh, mois, kva):
    """Part électricité d'une facture BT résidentielle sur `mois` mois (hors gaz). Une facture
    bimestrielle compte 2 mois quel que soit le nombre de jours : c'est ainsi que la STEG choisit la
    tranche (kWh ÷ 2) et facture la redevance (2 mois)."""
    km = kwh / mois if mois > 0 else 0
    prix = prix_tranche(km, kva)
    energie = kwh * prix
    redevance = REDEVANCE_DT_KVA_MOIS * kva * mois
    cl, fte = kwh * CL_DT_KWH, kwh * FTE_DT_KWH
    if km <= RTT['exo']:
        rtt = 0.0
    elif km <= RTT['bas']:
        rtt = min(km * RTT['prix_bas'], RTT['plaf_bas']) * mois
    else:
        rtt = (min(RTT['bas'] * RTT['prix_bas'], RTT['plaf_bas']) +
               min((km - RTT['bas']) * RTT['prix_haut'], RTT['plaf_haut'])) * mois
    tva_e = TVA_ENERGIE_BAS if km <= SEUIL_TVA else TVA_ENERGIE_HAUT
    tva = energie * tva_e + redevance * TVA_REDEVANCE
    total = energie + redevance + cl + fte + rtt + tva
    return dict(kwh_mois=km, prix=prix, energie=energie, redevance=redevance, cl=cl, fte=fte, rtt=rtt,
                tva=tva, tva_e=tva_e, total=total)


def cmd_facture(a):
    r = facture_electricite(a.kwh, a.mois, a.kva)
    print(f"Facture STEG recalculée : {f(a.kwh, 0)} kWh sur {f(a.mois, 0)} mois, {f(a.kva, 0)} kVA")
    print(f"  consommation mensuelle moyenne : {f(r['kwh_mois'], 0)} kWh/mois → tranche à {f(r['prix'] * 1000, 0)} mill/kWh "
          "(tranche unique : tout le kWh à ce prix)")
    for lib, k in (('Énergie', 'energie'), ('Redevance de puissance', 'redevance'), ('Contribution CL', 'cl'),
                   ('FTE', 'fte'), ('RTT', 'rtt')):
        print(f"  {lib:<24}{f(r[k], 3):>10} DT")
    print(f"  {'TVA':<24}{f(r['tva'], 3):>10} DT  ({f(r['tva_e'] * 100, 0)} % énergie, 19 % redevance)")
    print(f"  {'TOTAL électricité':<24}{f(r['total'], 3):>10} DT  (hors gaz et hors arriérés)")


# ---------------------------------------------------------------- année

def cmd_annee(a):
    lignes = [x for x in a.factures.replace(' ', '').split(';') if x]
    tot_kwh = tot_j = 0
    mois_couverts = set()
    for l in lignes:
        d0, d1, k = l.split(':')
        j = (date.fromisoformat(d1) - date.fromisoformat(d0)).days
        tot_kwh += float(k); tot_j += j
        y, m = date.fromisoformat(d0).year, date.fromisoformat(d0).month
        while (y, m) <= (date.fromisoformat(d1).year, date.fromisoformat(d1).month):
            mois_couverts.add(m); m += 1
            if m == 13: y, m = y + 1, 1
    an = tot_kwh / tot_j * 365
    print(f"{len(lignes)} facture(s), {tot_j} jours, {f(tot_kwh, 0)} kWh → {f(an, 0)} kWh/an")
    if tot_j >= 330:
        print("  Fiable : les factures couvrent presque une année entière.")
        return
    print(f"  ⚠️ Estimation : {tot_j} jours seulement, ramenés à 365 au prorata.")
    ete = mois_couverts & {6, 7, 8, 9}
    if ete and len(mois_couverts) <= 4:
        print("  Ces factures tombent en été (climatisation) : l'année est probablement SURESTIMÉE.")
    elif not ete and len(mois_couverts) <= 4:
        print("  Ces factures sont hors été : si le client climatise, l'année est probablement SOUS-ESTIMÉE.")
    print("  Demander les autres factures de l'année (six bimestrielles) avant de figer la puissance :")
    print("  en BT, le surplus n'est jamais payé, il est reporté puis perdu (décret 2016-1123, art. 7).")


# ---------------------------------------------------------------- dimensionnement

def gouv(nom):
    k = nom.strip().lower()
    k = ALIAS_GOUV.get(k, k).replace(' ', '_').replace('-', '_')
    if k not in PRODUCTIBLE:
        sys.exit(f"Gouvernorat inconnu : {nom}. Choix : {', '.join(sorted(PRODUCTIBLE))}")
    return k


def regle_prosol(kwc, kwh_an):
    return next((r for r in PROSOL if r['kwc'][0] <= kwc <= r['kwc'][1] and r['kwh'][0] <= kwh_an <= r['kwh'][1]), None)


def cmd_dimension(a):
    g = gouv(a.gouvernorat); y = PRODUCTIBLE[g]
    kwc_cible = max(round(a.kwh_an / y * 4) / 4, 1.0)
    n_calc = math.ceil(kwc_cible * 1000 / a.wc)
    n = a.panneaux or n_calc
    kwc = n * a.wc / 1000
    prod = kwc * y
    print(f"Dimensionnement — {f(a.kwh_an, 0)} kWh/an, {g}, productible {f(y, 0)} kWh/kWc/an (PVGIS)")
    print(f"  puissance visée : {f(a.kwh_an, 0)} / {f(y, 0)} = {f(a.kwh_an / y)} → {f(kwc_cible)} kWc (arrondi au 0,25, minimum 1)")
    print(f"  {n} panneaux × {f(a.wc, 0)} Wc = {f(kwc)} kWc → production ≈ {f(prod, 0)} kWh/an "
          f"(couverture {f(prod / a.kwh_an * 100, 0)} %)")
    if n != n_calc:
        print(f"  ({n} panneaux demandés ; le calcul en donne {n_calc}, soit {f(n_calc * a.wc / 1000)} kWc)")
    if prod > a.kwh_an * 1.1:
        print(f"  ⚠️ surplus ≈ {f(prod - a.kwh_an, 0)} kWh/an : reporté sur l'année suivante, jamais payé (décret 2016-1123)")
    lo, hi = kwc / 1.3, kwc / 0.9
    print(f"  onduleur : puissance AC entre {f(lo)} et {f(hi)} kW (ratio Pcpv/Pac entre 0,9 et 1,3)")
    # limites de raccordement
    print("Raccordement (référentiel STEG BT 2026, § 3.2.1) — la puissance qui compte est l'AC de l'onduleur (kVA) :")
    if a.kva:
        print(f"  Pac onduleur ≤ puissance souscrite : ≤ {f(a.kva, 0)} kVA "
              f"{ok(lo <= a.kva)}" + ("" if lo <= a.kva else " → augmenter la puissance souscrite ou réduire"))
    if a.phase == 'mono':
        print(f"  monophasé : Pac ≤ {MONO_MAX_KVA} kVA {ok(lo <= MONO_MAX_KVA)}; au-delà, onduleur triphasé obligatoire")
    elif a.phase == 'tri':
        print(f"  triphasé : Pac ≤ {TRI_MAX_KVA} kVA ; étude STEG au-delà de {ETUDE_KVA} kVA")
    else:
        print("  phase du compteur inconnue : demander mono ou tri (mono limité à 6 kVA)")
    # PROSOL
    regle = regle_prosol(kwc, a.kwh_an)
    if regle:
        print(f"Subvention : {regle['nom']} = {f(regle['prime'], 0)} DT "
              f"({f(regle['kwc'][0])}–{f(regle['kwc'][1])} kWc et {f(regle['kwh'][0], 0)}–{f(regle['kwh'][1], 0)} kWh/an)")
    else:
        print("Subvention : aucune prime PROSOL ne correspond (vérifier kWc et consommation annuelle)")
    prime = regle['prime'] if regle else 0
    if n != n_calc:
        r_calc = regle_prosol(n_calc * a.wc / 1000, a.kwh_an)
        p_calc = r_calc['prime'] if r_calc else 0
        if p_calc != prime:
            print(f"  ⚠️ prime : {n_calc} panneaux → {f(p_calc, 0)} DT ; {n} panneaux → {f(prime, 0)} DT. "
                  f"Écart pour le client : {f(abs(p_calc - prime), 0)} DT")
    # économie, ordre de grandeur
    if a.kva:
        avant = facture_electricite(a.kwh_an, 12, a.kva)['total']
        reste = max(a.kwh_an - prod, 0)
        apres = facture_electricite(reste, 12, a.kva)['total'] if reste > 0 else \
            REDEVANCE_DT_KVA_MOIS * a.kva * 12 * (1 + TVA_REDEVANCE)
        gain = avant - apres
        prix = a.prix_kwc or None
        bas, haut = (prix, prix) if prix else PRIX_KWC_TTC
        print(f"Ordre de grandeur (bilan annuel, compensation STEG) : facture électricité {f(avant, 0)} → {f(apres, 0)} DT/an, "
              f"gain ≈ {f(gain, 0)} DT/an")
        if gain > 0:
            src = "votre prix" if prix else "fourchette marché, 41 devis réels"
            print(f"  prix installé {f(bas * kwc, 0)}–{f(haut * kwc, 0)} DT TTC ({src}), moins prime {f(prime, 0)} DT"
                  f" → retour ≈ {f((bas * kwc - prime) / gain, 1)}–{f((haut * kwc - prime) / gain, 1)} ans")


# ---------------------------------------------------------------- chaînes

def temp(v, coef, t):
    return v * (1 + coef / 100 * (t - 25))


def cmd_chaines(a):
    voc_f, vmp_c, vmp_f = temp(a.voc, a.beta_voc, T_MIN), temp(a.vmp, a.beta_voc, T_MAX), temp(a.vmp, a.beta_voc, T_MIN)
    isc_c, imp_c = temp(a.isc, a.alpha_isc, T_MAX), temp(a.imp, a.alpha_isc, T_MAX)
    ns_max, ns_min, ns_opt = math.floor(a.udcmax / voc_f), math.ceil(a.mppt_min / vmp_c), math.floor(a.mppt_max / vmp_f)
    np_max, np_opt = math.floor(a.icc / isc_c), math.floor(a.imax / imp_c)
    print("Températures de calcul (dossier type STEG) : −10 °C et 85 °C")
    print(f"  Voc(−10 °C) = {f(a.voc)} × (1 + ({f(a.beta_voc)})/100 × (−35)) = {f(voc_f)} V")
    print(f"  Vmp(85 °C)  = {f(a.vmp)} × (1 + ({f(a.beta_voc)})/100 × 60) = {f(vmp_c)} V")
    print(f"  Vmp(−10 °C) = {f(vmp_f)} V   Isc(85 °C) = {f(isc_c)} A   Imp(85 °C) = {f(imp_c)} A")
    print("Fenêtre série :")
    print(f"  Nsmax = E inf.({f(a.udcmax, 0)} / {f(voc_f)}) = {ns_max}")
    print(f"  Nsmin = E sup.({f(a.mppt_min, 0)} / {f(vmp_c)}) = {ns_min}")
    print(f"  Nsoptimal = E inf.({f(a.mppt_max, 0)} / {f(vmp_f)}) = {ns_opt}")
    print("Parallèle, par MPPT :")
    print(f"  Npmax = E inf.(Icc/MPPT {f(a.icc)} / Isc(85 °C) {f(isc_c)}) = {np_max}")
    print(f"  Npoptimal = E inf.(Imax/MPPT {f(a.imax)} / Imp(85 °C) {f(imp_c)}) = {np_opt}  (condition depuis 2026, § 3.6.2)")
    if a.ns is None:
        return
    ns, np_ = a.ns, a.np
    busiest = math.ceil(np_ / a.nb_mppt)
    pcpv = ns * np_ * a.wc / 1000
    ratio = pcpv / a.pac if a.pac else None
    print(f"Vérification de la configuration {ns} × {np_} ({ns * np_} panneaux, {f(pcpv)} kWc) :")
    print(f"  {ok(ns_min <= ns <= ns_max)} Nsmin {ns_min} ≤ Ns {ns} ≤ Nsmax {ns_max}"
          + f"  (Voc de la chaîne à −10 °C = {f(voc_f * ns, 1)} V {'≤' if voc_f * ns <= a.udcmax else '>'} {f(a.udcmax, 0)} V)")
    if ns > ns_opt:
        print(f"  ⚠️ Ns {ns} > Nsoptimal {ns_opt} : écrêtage MPPT les matins froids (pas de danger)")
    print(f"  {ok(np_ <= a.nb_mppt * a.entrees)} Np {np_} ≤ entrées disponibles {a.nb_mppt} × {a.entrees}")
    print(f"  {ok(busiest <= np_max)} chaînes sur le MPPT le plus chargé {busiest} ≤ Npmax {np_max}")
    print(f"  {ok(busiest <= np_opt)} {busiest} ≤ Npoptimal {np_opt} (courant MPP ≤ Imax de l'entrée, § 3.6.2)")
    s_isc = 1.25 * a.isc * busiest
    print(f"  {ok(s_isc <= a.icc)} ΣIsc = 1,25 × {f(a.isc)} × {busiest} = {f(s_isc)} A ≤ Icc/MPPT {f(a.icc)} A (§ 3.6.2)")
    if ratio is not None:
        print(f"  {ok(0.9 <= ratio <= 1.3)} Pcpv / Pac = {f(pcpv)} / {f(a.pac)} = {f(ratio)} (entre 0,9 et 1,3)")
    # protections DC
    usec, isec = voc_f * ns, 1.25 * a.isc * np_
    print("Protections DC :")
    print(f"  interrupteur-sectionneur DC : Usec > Voc(−10 °C) × Ns = {f(usec, 1)} V ; Isec > 1,25 × Isc × Np = {f(isec)} A")
    if a.irm:
        nc = math.floor(1 + a.irm / a.isc)
        print(f"  fusibles : Ncmax = 1 + IRM/Isc = 1 + {f(a.irm)}/{f(a.isc)} → {nc} chaîne(s) sans protection ; "
              + ("pas de fusibles obligatoires" if np_ <= nc else f"Np {np_} > {nc} → fusibles chaîne obligatoires"))
    uoc_max = 1.2 * a.voc * ns
    row = next((r for r in UW if uoc_max <= r[0]), None)
    row_ond = next((r for r in UW if a.udcmax <= r[0]), UW[-1])
    if row:
        up = 0.8 * row_ond[2] / 1000
        print(f"  parafoudre DC : tension max du champ 1,2 × Voc × Ns = {f(uoc_max, 0)} V ; Uw onduleur "
              f"(classé {f(a.udcmax, 0)} V) = {f(row_ond[2], 0)} V → Up < 80 % = {f(up, 1)} kV ; "
              f"Up < 50 % de Uw modules ({f(row[1] * 0.5 / 1000, 1)} kV) si les modules sont à plus de 10 m")
        print("    In ≥ 5 kA, un parafoudre par entrée MPPT ; type 1 (Iimp ≥ 12,5 kA) si la structure est reliée au paratonnerre")
    else:
        print("  parafoudre DC : champ > 1 000 V, hors tableau 5")


# ---------------------------------------------------------------- chute de tension

def cmd_chute(a):
    if a.cote == 'dc':
        du = 2 * RHO_CU * a.longueur * a.courant / a.section
        pct = du / a.tension * 100
        print(f"ΔU DC = 2 × ρ × L × I / S = 2 × {f(RHO_CU, 5)} × {f(a.longueur, 0)} × {f(a.courant)} / {f(a.section, 1)} "
              f"= {f(du)} V = {f(pct)} % de {f(a.tension, 0)} V {ok(pct <= CHUTE_MAX)} (≤ 3 % côté DC)")
    else:
        b = 2 if a.phases == 1 else 1
        du = b * (RHO_CU * a.longueur / a.section * COS + LAMBDA * a.longueur * SIN) * a.courant
        pct = du / VE * 100
        print(f"ΔU AC = b × (ρ × L / S × cos φ + λ × L × sin φ) × I, b = {b} ({'mono' if b == 2 else 'tri'}) "
              f"= {f(du)} V = {f(pct)} % de 230 V {ok(pct <= CHUTE_MAX)} (≤ 3 % côté AC)")


# ---------------------------------------------------------------- CLI

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest='cmd', required=True)
    x = s.add_parser('facture'); x.add_argument('--kwh', type=float, required=True); x.add_argument('--mois', type=float, default=2, help='2 pour une facture bimestrielle'); x.add_argument('--kva', type=float, required=True)
    x = s.add_parser('annee'); x.add_argument('--factures', required=True, help='"AAAA-MM-JJ:AAAA-MM-JJ:kWh;..."')
    x = s.add_parser('dimension'); x.add_argument('--kwh-an', type=float, required=True); x.add_argument('--gouvernorat', required=True)
    x.add_argument('--wc', type=float, required=True); x.add_argument('--kva', type=float); x.add_argument('--phase', choices=['mono', 'tri'])
    x.add_argument('--prix-kwc', type=float, help='votre prix installé, DT TTC par kWc')
    x.add_argument('--panneaux', type=int, help="nombre de panneaux proposé par l'installateur, à comparer au calcul")
    x = s.add_parser('chaines')
    for k in ('voc', 'vmp', 'isc', 'imp', 'beta-voc', 'alpha-isc', 'wc', 'udcmax', 'mppt-min', 'mppt-max', 'imax', 'icc'):
        x.add_argument('--' + k, type=float, required=True)
    x.add_argument('--nb-mppt', type=int, default=1); x.add_argument('--entrees', type=int, default=1)
    x.add_argument('--pac', type=float, help='puissance AC onduleur, kW'); x.add_argument('--irm', type=float, help='courant inverse max du module, A')
    x.add_argument('--ns', type=int); x.add_argument('--np', type=int, default=1)
    x = s.add_parser('chute'); x.add_argument('--cote', choices=['dc', 'ac'], required=True)
    x.add_argument('--longueur', type=float, required=True, help='m, aller simple'); x.add_argument('--section', type=float, required=True)
    x.add_argument('--courant', type=float, required=True); x.add_argument('--tension', type=float, default=230, help='DC : Umpp de la chaîne')
    x.add_argument('--phases', type=int, default=1)
    a = p.parse_args()
    dict(facture=cmd_facture, annee=cmd_annee, dimension=cmd_dimension, chaines=cmd_chaines, chute=cmd_chute)[a.cmd](a)


if __name__ == '__main__':
    main()
