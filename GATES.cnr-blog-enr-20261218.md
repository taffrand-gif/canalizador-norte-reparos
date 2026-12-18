# GATES — Lot B pages internes CNR : styles.css aligné sur ENR (2026-12-18)

BASE: afd52ae6dd
HEAD: (rempli après le commit du lot)
FILES_SHA256: (rempli après le commit du lot)
BRANCH: design/cnr-blog-style-enr-20261218

## Objectif mesurable (1 ligne)
Les pages qui chargent `/styles.css` (2 041 HTML, dont 54 URL du sitemap : blog surtout) prennent l'apparence ENR (Poppins auto-hébergée, en-tête dégradé bleu, contenu en carte blanche, titres 900, encadrés arrondis). Aucun fichier HTML modifié.

## Source active
- `client/public/styles.css`, copié tel quel dans dist/public par Vite.

## Gate
- Contrôle 1 : `git diff --name-only` base..HEAD = client/public/styles.css + ce fichier ; diff = lignes ajoutées seulement.
- Contrôle 2 : build EXIT=0 ; dist/public/styles.css = source.
- Contrôle 3 : 7 pages de 6 gabarits capturées, pas de débordement ; couleur H1 identique à la prod hors en-tête .header.
- Contrôle 4 : Preview /styles.css = source ; GA4 0 collect avant consentement.

## Arbitrages
- Bloc ajouté en fin de fichier (cascade) plutôt que réécriture : réversible en 1 revert.
- Pas de couleur globale sur h1 : les gabarits à en-tête sombre en style inline gardent leur rendu actuel.
- Défaut préexistant non traité (HTML inline requis) : H1 #1A7A94 sur fond sombre (ex. blog/canalizacao-piscina-guia, urgencia-24h-*).

## Production
NON sans GO nommé (dépôt + numéro de PR).
