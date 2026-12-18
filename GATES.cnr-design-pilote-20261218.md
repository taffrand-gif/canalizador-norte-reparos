# GATES.md — Pilote design accueil CNR (2026-12-18)

BASE: 62d5c6a406
HEAD: (rempli par le manifeste du gate)
FILES_SHA256: (rempli par le manifeste du gate)
POPULATION: (comptée par le gate)
BRANCH: design/cnr-accueil-pilote-20261218

## Objectif mesurable (1 ligne)
L'accueil `/` (client/public/home.html) passe au design validé sur le canvas du 2026-12-18. Texte visible, title, meta, canonical, robots, JSON-LD, liens, tel:, WhatsApp, GA4/consentement et prix restent identiques. Les 10 autres pages socles ne changent pas d'un octet.

## Source active
- `scripts/spa-entry-rename.mjs:28-30` : dist/public/home.html est copié en index.html (servi pour `/`).
- `scripts/prerender-socles-cnr.mjs:91-92` : page `home` -> `client/public/home.html` ; `render()` l.834 ; lancé en `prebuild` (package.json l.18).

## Gate
- Motif (défaut = page socle sans classe de design) : `<body>\s*<header class="site-header">`
- Attendu (résiduel) : 10 (les 10 socles hors accueil, inchangés)
- Témoin positif : client/public/home.html avant lot (1 occurrence)
- Témoin négatif : client/public/instalacao-esquentadores.html (doit rester identique à l'octet)
- Invariants : title, H1, meta, canonical, robots, JSON-LD, tel, WhatsApp, GA4, consentement, prix, texte visible. Aucune exception.
- Contrôle complémentaire (script) : texte visible de home.html identique avant/après ; 10 autres socles sha256 identiques.
- Régénération : `node scripts/prerender-socles-cnr.mjs` puis `git status --porcelain` vide.

## Chaîne de preuve visée
source -> généré -> build -> HTTP -> DOM -> Preview. Production : NON (GO nommé requis).

## STOP autorisés
valeur métier manquante · conflit de PR · changement de base · population instable · rate limit · preview inaccessible · non-déterminisme · périmètre dépassé

## Arbitrages
- Pas de Google Fonts : requête vers Google avant consentement (RGPD) -> pile de polices système.
- Pas de photo de banque en prod (DESIGN_SYSTEM.md : photo réelle métier) -> hero couleur pleine, photo réelle à ajouter quand Filipe la fournit.
- Couleur : #1E5F8C / #144865 (DESIGN_SYSTEM.md) sur l'accueil seulement, pour le pilote.
