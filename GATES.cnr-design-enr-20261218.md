# GATES — Accueil CNR aligné sur l'apparence ENR (2026-12-18)

BASE: dbcb9991d9
HEAD: (rempli après le commit du lot)
FILES_SHA256: (rempli après le commit du lot)
BRANCH: design/cnr-accueil-style-enr-20261218

## Objectif mesurable (1 ligne)
L'accueil `/` (client/public/home.html) prend l'apparence d'ENR (Poppins auto-hébergée, hero photo centré, badge, tuiles, cartes) en bleu plomberie, avec une photo CC0. Texte visible, title, meta, canonical, robots, JSON-LD, liens, tel:, WhatsApp, GA4/consentement et prix inchangés ; les 10 autres socles identiques à l'octet.

## Source active
- `scripts/spa-entry-rename.mjs` : dist/public/home.html copié en index.html (servi pour `/`).
- `scripts/prerender-socles-cnr.mjs` : page `home`, constante HOME_CSS (lot #742), `render()`.

## Gate
- Contrôle 1 : texte visible + scripts + JSON-LD de home.html identiques base/HEAD.
- Contrôle 2 : diff home.html hors <style> = seulement 1 ligne <link rel="preload" as="image"> ajoutée dans <head>.
- Contrôle 3 : 10 autres socles sha256 identiques base/HEAD.
- Contrôle 4 : régénération `node scripts/prerender-socles-cnr.mjs` -> `git status` vide.
- Contrôle 5 : build EXIT=0 ; Preview = home.html ; mobile 390 sans débordement ; GA4 0 collect avant consentement.

## Arbitrages
- Photo de banque CC0 (Wikimedia Commons, « 247 Home Rescue sink tap plumbing water running », CC0) : GO explicite Filipe 2026-12-18, dérogation à DESIGN_SYSTEM.md (photo réelle) jusqu'à réception des photos réelles.
- Poppins auto-hébergée (/fonts, déjà dans le dépôt) : aucune requête tierce.
- Bleu plomberie DESIGN_SYSTEM.md à la place de l'ambre ENR ; pas de rouge (réservé aux sites urgence).

## Production
NON sans GO nommé (dépôt + numéro de PR).
