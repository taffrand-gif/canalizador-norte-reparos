# GATES — Lot C pages internes CNR : concelhos alignés sur ENR (2026-12-18)

BASE: ca0bf73023
HEAD: (rempli après le commit du lot)
FILES_SHA256: (rempli après le commit du lot)
BRANCH: design/cnr-concelhos-style-enr-20261218

## Objectif mesurable (1 ligne)
Les 26 hubs `concelhos/<slug>` produits par `scripts/rewrite_concelhos_cnr_20261217.py` prennent l'apparence ENR (classes cz-* + feuille entre les marqueurs cidade, à la place des styles inline). Texte visible, liens, scripts, JSON-LD, title, meta inchangés.

## Source active
- `scripts/rewrite_concelhos_cnr_20261217.py` (corps entre `<!-- cidade:start -->` et `<!-- cidade:end -->`).

## Gate
- Contrôle 0 : générateur sur la base = changed 0/26 (sortie actuelle reproduite).
- Contrôle 1 : 26 pages, texte visible + href/src/content (hors class/style) + scripts identiques base/HEAD.
- Contrôle 2 : 2e passe du générateur = changed 0/26 (idempotent).
- Contrôle 3 : build EXIT=0 ; 27 pages concelhos à 390 px sans débordement.
- Contrôle 4 : Preview = build ; GA4 0 collect avant consentement.

## Arbitrages
- Mondim de Basto exclu par le générateur (SKIP existant), non touché.
- Blocs hérités après `cidade:end` (concelhos relacionados, bandeau RGPD) non modifiés.

## Production
NON sans GO nommé (dépôt + numéro de PR).
