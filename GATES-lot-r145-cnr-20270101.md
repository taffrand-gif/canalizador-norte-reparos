# GATES.md — Lot 2 CNR : chevrons parasites dans <head> + script déséquilibré

BASE: e924238b41
HEAD: ce commit
BRANCH: fix/cnr-r145-piliers-20270101
POPULATION: client/public/**/*.html (fichiers statiques servis)
done-gate : non applicable (pas de régénération : fichiers statiques commités servis tels quels ; prebuild CNR ne régénère pas ces fichiers, preuve : le défaut a survécu aux prebuilds a40b505531/cea925b2dd)

## Objectif mesurable
0 problème `python3 scripts/ci/check_static.py --served-root client/public` (sans baseline) sur CNR, avec 203 problèmes sur BASE.

## Source active (cause racine)
- Script one-shot non versionné, commit `41c2714e76` (2026-08-13, « add og:image meta tag (3433 fichiers) ») : a inséré og:image et laissé un `>` résiduel (forme A).
- Générateur `scripts/generate-cnr-pages.py` l.462 (og:image) : PROPRE, pas de chevron résiduel → ne réintroduit pas A/B.
- Prebuild (prerender-socles / piliers / faq) : ne régénère pas les fichiers touchés (preuve : survivance du défaut après commits 2026-12-25/26).
- Garde mécanique = `check_static.py` CI (déjà en place) avec baseline à vider → toute récidive = CI rouge.

## Motifs exacts et attendu (0 résiduel)
- R1 chevron résiduel après balise complète dans <head> : `(">\s*)>(\s*<)` → `\1\2`. 201 occurrences / 201 fichiers (168 `client/public/canalizador-*.html` + 32 `paa/` + `reparar-vs-substituir-canalização.html`). 0 occurrence hors périmètre (scan complet client/public).
- R2 `</head><<link rel="stylesheet" href="/styles.css">` → `</head><link …` : 1 (blog/esgoto-entupido-sinais-solucoes.html).
- R3 `</script>\n\n</script><script` → `</script><script` : 1 (blog/custo-canalizador-tras-os-montes-precos.html, `</script>` orphelin).

## Témoins
- Positif : og:image présent, og:title/description/canonical/JSON-LD/tel/WhatsApp intacts ; paa noindex préservé ; blog/ pages servies.
- Négatif légitime : `>>` hors <head> (texte) non touché ; tout autre fichier de client/public inchangé.
- Invariants : title, H1, meta, canonical, robots, JSON-LD, tel, WhatsApp, GA4, Consent Mode, RGPD.

## Gate / vérification
1. `python3 scripts/fix_r145_cnr_20270101.py --check` → 0 (après apply) ; avant apply : 203.
2. Idempotence : apply → apply → 0 changement.
3. `python3 scripts/ci/check_static.py --selftest` → 16/16.
4. `python3 scripts/ci/check_static.py --served-root client/public --write-baseline` → baseline vide ; `--baseline` → 0/0.
5. `git diff --numstat` → 1 ligne changée par fichier, fichiers = 203 (client/public) + scripts + GATES.
6. CI PR verte ; prod échantillon HTTP 200 (GO merge séparé).

## STOP
conflit de PR · base changée · population instable · preview inaccessible · invariant modifié au-delà des motifs.

## Clôture
FINI = [commande][population][commit][source][niveau][production][exceptions]
