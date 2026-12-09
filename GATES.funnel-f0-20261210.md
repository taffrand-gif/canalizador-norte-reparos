# GATES.md — F0 funnel « débloquer l'entrée blog » — CNR
<!-- Écrit AVANT application des scripts (2026-12-09). BASE/HEAD/FILES_SHA256/POPULATION complétés après commit depuis le manifeste done-gate. -->

BASE: 5f3cea75535b4626779a1add30fb518a2dea285f
HEAD: <à compléter après commit>
FILES_SHA256: <à compléter>
POPULATION: <à compléter>
BRANCH: fix/funnel-f0-20261210

## Objectif mesurable (1 ligne)
CNR : index blog = 917/922 articles vivants liés ; sitemap = 100 % des articles indexables (curation noyau inchangée, décision Filipe 2026-12-09) ; 0 lien interne cassé dans le périmètre ; 0 prix/CTA/claim/texte éditorial modifié.

## Source active
- Index : `client/public/blog/index.html` (statique servi, copié par Vite) — bloc généré par `scripts/f0_blog_index.py` entre `<!-- f0-blog:start -->`/`<!-- f0-blog:end -->`, avant `</main>`.
- Liens morts : `client/public/blog/*.html` — `scripts/f0_fix_dead_blog_links.py` (retrait d'éléments décoratifs entiers, aucun texte réécrit).
- Sitemap : `public/sitemap.xml` → `curate-core-sitemap.mjs` (liste `scripts/sitemap-core-urls.txt`) → `sync-client-sitemap.mjs`. NON modifié (19/19 articles indexables déjà déclarés en prod).

## Gate
- CHECK index : liens `/blog/<slug>` uniques de l'index ∩ articles vivants. EXPECT 917/917 (922 fichiers − 5 servis en 410 par vercel.json).
- CHECK liens morts : `f0_fix_dead_blog_links.py --check` EXPECT exit 0 après application ; 0 lien `/blog/*` vers fichier absent ou 410 dans `client/public/blog/`.
- CHECK sitemap : articles indexables (noyau) ∖ sitemap servi EXPECT 0 ; articles noindex ∩ sitemap EXPECT 0.
- Témoin positif : `/blog/agua-amarela-torneira` (noindex, absent de l'index base) présent dans l'index HEAD ; lien `/blog/sinais-fugas-agua-escondidas` (410) absent de `arranjo-caldeira-esquentador-manutencao.html` HEAD.
- Témoin négatif : `[LINK_AMAZON_*]` (9) inchangés ; `/desentupimentos` inchangé ; tel/WhatsApp/prix/JSON-LD/title/H1/meta inchangés (invariants done-gate).
- Idempotence : 2e exécution des deux scripts = 0 fichier modifié.

## Chaîne de preuve visée
source → généré (rejoué) → build (CNR/ENR) → HTTP local → DOM → Preview Vercel. Production : NON autorisée (merge = GO nommé Filipe).

## STOP autorisés
valeur métier manquante · lien contextuel sans cible vivante évidente · conflit de PR · changement de base · population instable · rate limit · preview inaccessible · non déterministe · périmètre dépassé

## Commande de clôture
python3 ~/agents/done-gate/done-gate.py --repo <worktree> --base <BASE> --ref fix/funnel-f0-20261210 --gates GATES.funnel-f0-20261210.md … (commande exacte consignée dans le rapport)
