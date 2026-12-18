# GATES — Lot D pages internes CNR : couche enr-look.css (2026-12-18)

BASE: 3b2d22f479
HEAD: (rempli après le commit du lot)
FILES_SHA256: (rempli après le commit du lot)
BRANCH: design/cnr-lotd-style-enr-20261218

## Objectif mesurable (1 ligne)
Les 36 pages du sitemap hors lots A/B/C (liste `scripts/enr-look-pages-20261218.txt`, 14 gabarits) chargent `/enr-look.css` : Poppins auto-hébergée, titres 900, arrondis .card/.cta. Aucune couleur imposée ; seule une ligne <link> est ajoutée par page.

## Source active
- 33 pages statiques : `scripts/link_enr_look_20261218.py` (idempotent).
- 3 piliers : `scripts/prerender-piliers-cnr.mjs` (prebuild).

## Gate
- Contrôle 1 : 36/36 pages = base + une ligne <link rel="stylesheet" href="/enr-look.css">.
- Contrôle 2 : 2e passe du script = changed 0 ; piliers régénérés sans autre diff.
- Contrôle 3 : build EXIT=0 ; 36 pages à 390 px : couleur H1 et fond identiques à la prod, aucun nouveau débordement.
- Contrôle 4 : Preview = build ; /enr-look.css 200 ; GA4 0 collect avant consentement.

## Arbitrages
- Couche commune minimale plutôt que 14 réécritures de gabarits : homogénéise police et titres sans risque sur les contrastes (leçon lot B : pas de couleur globale).
- Réécriture complète par gabarit : hors lot, à décider page par page selon le trafic.

## Production
NON sans GO nommé (dépôt + numéro de PR).
