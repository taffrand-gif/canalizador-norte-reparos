# GATES — L1 retrait des 31 URLs mortes/redirigées des sitemaps

BASE: e5bdcbcab5
HEAD: 06052a88d8
FILES_SHA256: 1e5f1c640c1fb5304734f15e87cd174e96ab85785a9ff700dcbdee725838cf26
POPULATION: 3
BRANCH: cnr/dette-url-l1-20261201

## Objectif mesurable (1 ligne)

Les 3 sitemaps servis ne contiennent plus aucune URL qui répond 301 ou 410 selon `vercel.json` : résiduel 0 sur 31 chemins.

## Source active (preuve chemin:ligne — sinon « À REVOIR — SOURCE ACTIVE NON PROUVÉE »)

- `vercel.json` : `redirects` (388 règles, 301:298 / 410:90) — source de vérité des redirections.
- `public/sitemap.xml` : source unique du sitemap principal (copiée au prebuild par `scripts/sync-client-sitemap.mjs:1-60`).
- `client/public/sitemap-plain.xml` et `client/public/sitemap-extra.xml` : fichiers statiques servis, déclarés dans `client/public/robots.txt`.

## Gate

- Motif exact : alternation des 31 chemins (12 × 410, 19 × 301), ex. `/fugas-agua-braganca|/detecao-fugas-agua-braganca|/marcas-grohe-roca-junkers|...`
- Attendu (résiduel) : **0** dans les 3 sitemaps servis.
- Témoins positifs : `source` (les 31 chemins existent à la base dans `public/sitemap.xml` et `client/public/sitemap-plain.xml`). Les 6 autres types (visible/meta/jsonld/accents/subdir/snapshot) ne s'appliquent pas à un lot XML → NON VÉRIFIÉ, pas de faux témoin.
- Témoin négatif légitime : `/fuga-agua-braganca` (slug canonique correct) ne doit pas être retiré.
- Invariants protégés : nombre de `<loc>` = base − retraits exacts (3188 / 4407 / 1234) ; XML valide ; parité `public/sitemap.xml` ↔ `client/public/sitemap.xml` ; build PASS.
- Régénération : `node scripts/sync-client-sitemap.mjs` puis `npm run build` ; preuve : les 31 chemins restent absents de `dist/public/sitemap*.xml`.

## Chaîne de preuve visée

source (`vercel.json`) → sitemaps → build `dist/public` → HTTP local → production (non autorisée dans ce lot).

## STOP autorisés (/loop continue sinon)

valeur métier manquante · conflit de PR · changement de base · population instable · résultat non déterministe · périmètre dépassé

## Commande de clôture

```
python3 ~/agents/done-gate/done-gate.py --repo . --base 1364f59938 --ref HEAD \
  --gates GATES.dette-url-l1-20261201.md --served --served-root client/public \
  --pattern '<alternation 31 chemins>' --expect 0 \
  --witness 'source=/fugas-agua-braganca' --neg-witness 'canon=/fuga-agua-braganca' \
  --level source
```
