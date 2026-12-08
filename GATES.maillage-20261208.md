# GATES — CNR maillage + mots-clés (2026-12-08)

BASE: 5f7958e95e
HEAD: 0107a53f57 (commit de code du lot ; ce commit GATES suit)
BRANCH: feat/maillage-cnr-20261208
Brief : `_audit/2026-12-08-concurrents-methode/BRIEF-CLAUDE-MOTS-CLES-MAILLAGE-2026-12-08.md`
Mesures : `_audit/2026-12-08-maillage-mots-cles/` (crawl.py = DOM rendu Playwright + routage vercel.json émulé ; analyze.py)

## Objectif mesurable
Liens vers les 3 slugs inexistants : 766 occurrences href → 0. URLs du sitemap orphelines (DOM, depuis /) : 47 → 0. Pages d'argent du sitemap à profondeur > 3 : 23 → 0.

## Source active
- Pages statiques `client/public/**/*.html` copiées telles quelles dans `dist/public` par `vite build` (vérifié : 3 slugs présents dans dist/public = 191/293/291 occurrences).
- `client/src/pages/blog/CustoCanalizadorTrasOsMontesPrecos.tsx` (React, 2 liens).
- Accueil et hubs = React (`client/src/App.tsx`) : le maillage se mesure sur le DOM rendu, pas sur le HTML.

## Gate
- CHECK-1 slugs : `python3 ~/agents/maillage/fix_cnr_slugs.py <wt> --check` → EXPECT `occurrences=0`.
- CHECK-2 build : `npm run build` → EXPECT exit 0.
- CHECK-3 dist : `grep -rhoE 'href="(https://canalizador-norte-reparos.pt)?/(canalizador-macedo-cavaleiros|blog/guia-completo-canalizacao-casa-antiga-portugal|blog/contratar-canalizador-2026)(\.html)?"' dist/public | wc -l` → EXPECT 0.
- CHECK-4 crawl : `crawl.py` + `analyze.py` sur dist/public → EXPECT `sitemap_orphelines = 0`, `money_profondeur_gt3 = 0`, aucun des 3 slugs dans `liens_casses_top`.
- CHECK-5 diff : seuls les attributs href/to changent pour le lot slugs (`git diff --word-diff=porcelain` : lignes -/+ = href uniquement).
- Témoin positif : `/canalizador-macedo-de-cavaleiros` et `/blog/canalizacao-casa-antiga-renovacao` répondent 200 dans le crawl.
- Témoin négatif : title, H1, canonical, robots, JSON-LD, tel, WhatsApp, GA4/Consent inchangés sur les pages touchées.
- Invariants : aucun prix, zone, délai ajouté. Aucune 301 ajoutée (STOP GO).

## Chaîne de preuve visée
source → build → DOM local (crawl) → Preview Vercel (1 par lot) → production : NON (GO nommé Filipe).

## STOP
valeur métier manquante · 301 · conflit de PR · changement de base · périmètre dépassé.
