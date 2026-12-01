# GATES — Purge CNR : 200 URLs (fosse, Espagne, hors zone)

BASE: 6d450eb1d4
HEAD: 2d6b82a9b9542c1df13a432572259c84c0dbab44
FILES_SHA256: 17df8a4ed5ac269792a583423ec393d1d0a5e954eecf703d7a7be05bff22cb55
POPULATION: 5187
BRANCH: fix/cnr-purge-20261201

## Objectif mesurable (1 ligne)

200 URL CNR uniques (176 fosse septique + 8 Espagne + 17 hors zone, dont 1 recouvrement) répondent 410 en production, ne figurent plus dans `public/sitemap.xml`, ne sont plus liées par aucun `href`/`to` interne et ne sont plus la destination d'aucune redirection Vercel. La population de 5 187 fichiers est la surface servie scannée par le gate (extensions `html,xml,txt,ts,tsx,md,json`) ; les 200 URL sont la cible métier.

## Périmètre exact

- 176 URL fosse : liste `_audit/conformite/PERIMETRE-2026-12-01.md` §1.1 (bloc CNR), reprise dans `_audit/2026-12-01-cnr-purge/fosse176.json`.
- 8 URL Espagne : Andavías, O Riós, Oímbra (`ombra`), Truchas, Verín (2), Vilardevós, Vilvestre.
- 17 URL hors zone : 2 communes >130 km (Frende 139,6 km, Queiriz 135,8 km) + 15 pages Viseu (162,6 km), liste `_audit/conformite/out/loc_out.tsv` colonne CNR. Le chiffre « 23 » du GO couvre les 4 sites ; le sous-ensemble CNR confirmé est 17 pages (dont 1 fosse déjà comptée).
- GSC 90 jours : 0 clic sur les 200 URL (14 impressions), donc aucune 301 « clics > 0 » ; backlinks non mesurables dans GSC → 410 par défaut, conformément au GO.
- 2 pages PAA fosse (Alijó, Mêda) avaient déjà une règle 410 : elles restent dans la population, la règle existante est conservée.

## Source active (preuve chemin:ligne)

- `public/sitemap.xml` : source unique du sitemap (copie prebuild vers `client/public/sitemap.xml`).
- `client/public/*.html`, `client/public/blog/*.html`, `client/public/paa/*.html` : pages statiques servies.
- `vercel.json` : `redirects` (386 règles à la base, dont 90 × 410).
- Liens internes : `client/public/**/*.html` (href) + `client/src/**/*.tsx` (to).

## Gate

- Motif exact : `_audit/2026-12-01-cnr-purge/purge_pattern.txt` (7 341 caractères, 200 slugs, couverture vérifiée 200/200 sans extra).
- Attendu (résiduel) : **0** occurrence de `href`/`to`/`<loc>` vers ces 200 URL dans la population HTML+XML après purge.
- Témoins positifs : `source=<loc>https://canalizador-norte-reparos.pt/canalizador-fossa-septica-alfandega-da-fe</loc>` (ligne présente dans le sitemap à la base).
- Témoin négatif légitime : `keep=canalizador-alfandega-da-fe.html` (page plomberie conservée).
- Invariants protégés : sitemap 4 654 → 4 456 URL (198 retirées, 2 hors sitemap) ; `vercel.json` 386 → 586 règles (200 × 410 ajoutées, 0 destination supprimée) ; aucune 301 créée vers une URL purge ; build PASS ; 0 lien interne résiduel. Les 176 changements de l'invariant `links` sont déclarés dans `/tmp/cnr-purge-manifest.json` (from/to mesurés, raison « retrait des liens vers les 200 URL purge »).
- Régénération : `node scripts/sync-client-sitemap.mjs` + `npm run build` ; preuve `dist/public/sitemap.xml` = 4 456 `<loc>` et aucun slug purge.

## Chaîne de preuve visée

source (HEAD) → suppression des 200 fichiers + liens + sitemap + règles 410 → build `dist/public` → HTTP local (serveur clean) → preview Vercel (si disponible) → production (non autorisée dans ce lot).

## STOP autorisés (/loop continue sinon)

valeur métier manquante · conflit de PR · changement de base · population instable · résultat non déterministe · périmètre dépassé

## Commande de clôture

```
PAT="$(cat /Users/admin/work/Sites/_audit/2026-12-01-cnr-purge/purge_pattern.txt)"
python3 ~/agents/done-gate/done-gate.py --repo . --base 6d450eb1d4 --ref HEAD \
  --gates GATES.purge-20261201.md --ext html,xml,txt,ts,tsx,md,json \
  --pattern "(?:href|to)=\"[^\"]*(?:$PAT)|<loc>https://canalizador-norte-reparos\\.pt(?:$PAT)" --expect 0 \
  --witness 'source=<loc>https://canalizador-norte-reparos.pt/canalizador-fossa-septica-alfandega-da-fe</loc>' \
  --neg-witness 'keep=canalizador-alfandega-da-fe.html' \
  --scope-manifest /tmp/cnr-purge-manifest.json \
  --level source
```
