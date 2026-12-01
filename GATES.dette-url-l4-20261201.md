# GATES — L4 fusion des 3 sitemaps servis en un seul

BASE: fa55356828
HEAD: 72ef914bfd
FILES_SHA256: ecf0e288b679bbf5671459fb534bd0c34e89fb6b6f7971d7fb3dcc42afe6a7ba
POPULATION: 31
BRANCH: cnr/dette-url-l4-20261201

## Objectif mesurable (1 ligne)

Un seul sitemap servi (`public/sitemap.xml` → `client/public/sitemap.xml`) contient l'union dédupliquée des 3 sitemaps (4 656 URLs), `sitemap-plain.xml` et `sitemap-extra.xml` ont disparu, et `robots.txt` ne déclare plus qu'un sitemap.

## Source active (preuve chemin:ligne — sinon « À REVOIR — SOURCE ACTIVE NON PROUVÉE »)

- `public/sitemap.xml` : source unique (3 188 URLs après L1), copiée au prebuild par `scripts/sync-client-sitemap.mjs`.
- `client/public/sitemap-plain.xml` (4 407) et `client/public/sitemap-extra.xml` (1 234) : fichiers statiques servis, déclarés dans `client/public/robots.txt`.
- `client/public/robots.txt` : seule version servie (Vite root = `client/`).

## Gate

- Motif exact : `sitemap-plain\.xml|sitemap-extra\.xml`
- Attendu (résiduel) : **0** dans la population XML après fusion.
- Témoins positifs : `source=sitemap-plain.xml` (présent à la base). Les autres types (visible/meta/jsonld/accents/subdir/snapshot) ne s'appliquent pas à un lot XML → NON VÉRIFIÉ, pas de faux témoin.
- Témoin négatif légitime : `sitemap.xml` (le fichier conservé).
- Invariants protégés : union = 4 656 URLs, zéro doublon, XML valide, chaque URL a un HTML dans `dist/public`, build PASS, parité `public/sitemap.xml` ↔ `client/public/sitemap.xml`, `robots.txt` = 1 ligne Sitemap.
- Régénération : `node scripts/sync-client-sitemap.mjs` + `npm run build` ; preuve : `dist/public` contient 1 seul `sitemap*.xml` avec 4 656 `<loc>`.

## Chaîne de preuve visée

3 sitemaps source → union dédupliquée → build `dist/public` → HTTP local → production (non autorisée dans ce lot).

## STOP autorisés (/loop continue sinon)

valeur métier manquante · conflit de PR · changement de base · population instable · résultat non déterministe · périmètre dépassé

## Commande de clôture

```
python3 ~/agents/done-gate/done-gate.py --repo . --base fa55356828 --ref HEAD \
  --gates GATES.dette-url-l4-20261201.md --ext xml \
  --pattern 'sitemap-plain\.xml|sitemap-extra\.xml' --expect 0 \
  --witness 'source=sitemap-plain.xml' --neg-witness 'keep=sitemap.xml' \
  --level source
```
