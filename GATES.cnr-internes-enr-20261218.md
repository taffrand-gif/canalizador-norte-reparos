# GATES — Pages socles CNR (10 + accueil) alignées sur l'apparence ENR (2026-12-18)

BASE: 85c40d8f95
HEAD: (rempli après le commit du lot)
FILES_SHA256: (rempli après le commit du lot)
BRANCH: design/cnr-internes-style-enr-20261218

## Objectif mesurable (1 ligne)
Les 10 socles internes (services, zona, sobre, FAQ, contactos, transparence-prix) prennent le style de l'accueil aligné ENR (classe body `nr`, SITE_CSS) ; hero dégradé bleu, photo réservée à l'accueil. Texte, meta, JSON-LD, liens, tracking, prix inchangés sur les 11 pages ; seul l'attribut class de <body> et les blocs <style> changent.

## Source active
- `scripts/spa-entry-rename.mjs` : dist/public/home.html copié en index.html (servi pour `/`).
- `scripts/prerender-socles-cnr.mjs` : page `home`, constante HOME_CSS (lot #742), `render()`.

## Gate
- Contrôle 1 : 11 socles identiques base/HEAD hors <style> et hors attribut de <body>.
- Contrôle 2 : régénération `node scripts/prerender-socles-cnr.mjs` sans diff.
- Contrôle 3 : build EXIT=0 ; 6 pages capturées 390/1440 sans débordement.
- Contrôle 4 : Preview = build ; GA4 0 collect avant consentement.

## Arbitrages
- Photo de banque CC0 (Wikimedia Commons, « 247 Home Rescue sink tap plumbing water running », CC0) : GO explicite Filipe 2026-12-18, dérogation à DESIGN_SYSTEM.md (photo réelle) jusqu'à réception des photos réelles.
- Poppins auto-hébergée (/fonts, déjà dans le dépôt) : aucune requête tierce.
- Bleu plomberie DESIGN_SYSTEM.md à la place de l'ambre ENR ; pas de rouge (réservé aux sites urgence).

## Production
NON sans GO nommé (dépôt + numéro de PR).
