# GATES.md — CNR cluster fuites : consolidation sur le hub /deteccao-fugas + maillage ROLeak
BASE: 009b80b0b3 (origin/main)
HEAD: <à remplir au commit>
POPULATION: 22 pages client/public + Footer.tsx + data/hub-maillage.json + scripts/sitemap-core-urls.txt + vercel.json + 14 blogs client/public/blog/*
BRANCH: fix/cnr-fugas-consolidation-20261224 + fix/cnr-fugas-blogs-20261224
## Objectif mesurable (1 ligne)
Hub /deteccao-fugas = seule page CNR ciblant « deteção de fugas de água » (GSC 90 j : 14 imp pos 28,4) ; 0 lien interne vers 301/410 ; 14 blogs fuite lient le hub + /tecnologia-roleak-acustica.
## Source active (preuve chemin:ligne)
- Hub statique maintenu à la main : client/public/deteccao-fugas.html (H1 l.60, FAQ l.74, Ver também l.79) — pas de générateur (absent de prerender-socles-cnr.mjs `pages`).
- Redirects : vercel.json redirects[] (301 existant /detecao-fugas-agua l.~2497).
- Sitemap core : scripts/sitemap-core-urls.txt → curate-core-sitemap.mjs (prebuild).
- Maillage socles : data/hub-maillage.json (groupe « Fuga encastrada… ») lu par prerender-socles-cnr.mjs l.72.
- Footer React : client/src/components/Footer.tsx l.43 (lien /detecao-fugas-agua-camera = 410 en prod).
- Blogs fuite : statiques, non générés (absent de scripts/prerender-*.mjs).
- Prix : _governance/20-BUSINESS-FACTS.json pricing (70/100 €/h, 30/50 €, TTC).
## Gate
- Motif : 6 pages indexables + 14 blogs sur l'intention « detecção de fugas » ; Google choisit des blogs (0 clic) ; hub 0 imp 90 j ; ROLeak « Crawled – not currently indexed » (crawl 2026-08-28).
- Attendu (résiduel) : href /detecao-fugas-sem-obras = 0 ; href /detecao-fugas-ultravioleta = 0 ; href /detecao-fugas-agua-camera = 0 ; sitemap core sans sem-obras ; 4 redirects 301 ajoutés ; hub title ≠ « não destrutiva » ; 14 blogs avec bloc `<!-- fuga-hub:start -->`.
- Témoins positifs : hub 200 title/H1/FAQ ; roleak 200 ; blog fuga-agua-casa-o-que-fazer 200 avec bloc ; footer tel/WhatsApp inchangés ; prix 70 €/h + 30 € présents.
- Témoin négatif légitime : /canalizador-braganca.html inchangée ; /desentupir-canos inchangée.
- Invariants protégés : title, H1, canonical, robots, JSON-LD, tel, WhatsApp, CTA, prix — aucune exception.
- Régénération : node scripts/curate-core-sitemap.mjs puis grep sem-obras public/sitemap.xml = 0.
## Chaîne de preuve visée
source → généré → build → HTTP → DOM → preview (production sur GO merge : 301 = GO)
## STOP autorisés
valeur métier manquante · conflit de PR · base changée · preview inaccessible · périmètre dépassé
## Commande de clôture
python3 ~/agents/done-gate/done-gate.py --repo ~/work/Sites/canalizador-norte-reparos --base 009b80b0b3 --ref <HEAD> --gates GATES.cnr-fugas-cluster-20261224.md (voir en-tête du script)
