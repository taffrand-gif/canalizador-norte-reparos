# EVIDENCE — quatre articles blog CNR, 2026-12-25

## Périmètre

Repo : `/Users/admin/work/Sites/canalizador-norte-reparos` ; worktree : `/private/tmp/cnr-blog-4articles-20261225` (alias `/tmp/cnr-blog-4articles-20261225`) ; branche : `lot/cnr-blog-4articles-20261225` ; base `origin/main` : `308c1dd8e3`.

Le chemin demandé `/tmp/cnr-blog-wt-20261225` était déjà occupé par `fix/cnr-blog-817-h1` ; worktree isolé distinct utilisé sans toucher à cette réservation. `main` local du dépôt principal non modifié. Registre : déclaration ajoutée avant contenu. Le tableau existant comporte 6 colonnes, malgré la mention « 8 colonnes » du mandat ; son format réel a été conservé.

Sources lues avant code : `00-AUTHORITY.md`, `10-SAFETY.md`, `20-BUSINESS-FACTS.json` (fin comprise), `30-CONTENT-DOCTRINE.md`, `40-RUNBOOKS.md`, `90-LESSONS.md`, skill `norte-marketing` au chemin actif `~/.agents/skills/norte-marketing/SKILL.md`, AGENTS/SEO_PLAN locaux, index et article statique existants. Aucun prix publié, aucun avis inventé, aucune adresse, aucun claim DGEG, aucune promesse de délai.

## Articles et longueurs

| Fichier | Title | Title chars | Meta chars | Mots visibles | FAQ |
|---|---|---:|---:|---:|---:|
| `client/public/blog/desentupir-cano-casa.html` | Desentupir cano: o que fazer antes de chamar \| Norte Reparos | 60 | 135 | 1458 | 4 |
| `client/public/blog/sanita-entupida-causas-ajuda.html` | Sanita entupida: causas e quando pedir apoio \| Norte Reparos | 60 | 148 | 1535 | 5 |
| `client/public/blog/deteccao-fugas-sinais-metodos.html` | Deteção de fugas de água: sinais e métodos \| Norte Reparos | 58 | 149 | 1677 | 6 |
| `client/public/blog/pressao-agua-baixa-casa-solucoes.html` | Pressão de água baixa em casa: causas \| Norte Reparos | 53 | 151 | 1594 | 6 |

Les H1 emploient les sujets demandés, dont « Deteção de fugas de água: sinais, métodos e o que esperar » et « Pressão de água baixa em casa: causas e soluções ». Les longueurs title sont celles du title complet avec marque. Mots mesurés sur texte visible `article`, FAQ et CTA incluses, sans scripts/styles.

L'article existant `pressao-agua-baixa-causas-solucoes.html` est conservé byte-for-byte ; nouvelle URL distincte pour la rédaction. `/canalizador-urgente` absent en source remplacé par `/servicos`, déjà vérifié. Index ajoute quatre liens et compteur 226. Source sitemap `public/sitemap.xml` 124→128, copie `client/public/sitemap.xml` synchronisée par `scripts/sync-client-sitemap.mjs` (copie ignorée par Git, pas ajoutée de force) ; quatre URLs ajoutées à `scripts/sitemap-core-urls.txt` pour conserver la curation prébuild.

## Commits

- `4bf67c2945` : desentupir cano.
- `78bdf1ae96` : sanita entupida.
- `c77e8c7c8b` : deteção de fugas.
- `2c897e0e50` : pressão de água baixa.
- `a803357ff8` : index/sitemap/curation/GATES/scripts d'audit.

Chaque commit contient `Co-authored-by: Manus <dev-agent@manus.ai>`. Les hooks existants ont été conservés. Manifeste source `HEAD=a803357ff8`, `FILES_SHA256=a5956d51aafd516306453047145b339fda2886c6da4e039d20d6f2f88f2275c5`, calculé sur les 11 chemins triés modifiés base..source HEAD, hors EVIDENCE final.

## Commandes exécutées et sorties clés

### Source SEO / FAQ / liens existants

```bash
python3 _audit/2026-12-25-cnr-blog-4articles/check_articles.py --repo . --base 308c1dd8e3
python3 _audit/2026-12-25-cnr-blog-4articles/check_articles.py --repo . --base 308c1dd8e3 --residual
python3 _audit/2026-12-25-cnr-blog-4articles/check_articles.py --repo . --base 308c1dd8e3 --self-test
git diff --check 308c1dd8e3
```

Sorties : `CHECK_OK 4/4 titles descriptions H1 FAQ JSON-LD links; defects=0` ; `RESIDUAL population=4 base_HTML=5148 sitemap_locs=128 source=client OK` ; `SELF_TEST_NEGATIVE=4/4 OK` ; `git diff --check` exit 0.

Le contrôleur compte un H1 par page, 2–3 liens de conversion contextualisés, 3 par article sur 3 pages différentes ; FAQ visible et FAQPage identiques, auteur Organization Norte Reparos, date 2026-12-25, canonical/OG complets, robots index/follow, tel et WhatsApp canoniques. Article existant de référence et tous autres HTML tracked hors lot protégés par diff Git. Référence negative devenue intacte : `client/public/blog/pressao-agua-baixa-causas-solucoes.html`.

### JSON-LD avec json.loads

Commande exécutée : lecture de chaque `<script type="application/ld+json">` des quatre fichiers et appel Python natif `json.loads` sur chaque payload. Détails et longueurs : `proof.json`.

Sortie clé : `JSON_LOADS 3/3` pour chacun des quatre articles ; types `Article,FAQPage,BreadcrumbList` présents partout, soit 12 documents parsés sans erreur.

### Syntaxe et build

```bash
python3 -c "compile(open(path).read(), path, 'exec')"
node --check scripts/sync-client-sitemap.mjs
node --check scripts/curate-core-sitemap.mjs
npm run check
npx vite build
```

Syntaxe des trois scripts d'audit : `PY_SYNTAX_OK` ; les deux scripts Node : exit 0. `npx vite build` : exit 0, `✓ built in 4.35s`. Copies : `DIST_ARTICLES=4/4`, `DIST_SITEMAP_LOCS=128`. Logs : `build.log`, `tsc.log`, `proof.json`.

`npm run check` : exit 2 sur erreurs existantes (modules server `_core`, erreurs pages), non corrigées par ce lot. Contrôle déterministe : `TSC_ERROR_FILES_CHANGED_IN_LOT=[]`. TypeScript global NON VÉRIFIÉ, sans fichier TypeScript modifié dans le lot.

Aucun `npm run build` complet lancé : son prebuild réécrit des socles et piliers hors périmètre. Vite build direct utilisé pour ne pas modifier massivement le repo. La copie client sitemap a été générée via son script de synchro dédié ; la curation est une source déjà synchronisée, pas une sortie XML éditée seule.

### HTTP local : blocage explicite, fallback source

```bash
python3 _audit/2026-12-25-cnr-blog-4articles/http_check.py --repo .
```

Sortie : `PermissionError: [Errno 1] Operation not permitted` sur `ThreadingHTTPServer(('127.0.0.1', 0), ...)`. Aucun contournement réseau ni déploiement demandé. HTTP NON VÉRIFIÉ ; pas de revendication de réponse 200. Le contrôle source des liens passe, et les quatre fichiers sont présents dans `dist/public/blog`.

## Statut et limites

`PASS_SOURCE + PASS_BUILD` pour le lot statique et ses quatre articles. Les erreurs TypeScript globales sont NON VÉRIFIÉ, pas masquées. `HTTP` NON VÉRIFIÉ après PermissionError local ; fallback liens sources validé comme autorisé dans le mandat. `DOM`, `consentement rendu`, `Preview publique`, `Production` NON VÉRIFIÉ. Aucun done-gate global ou niveau Preview revendiqué.

Arbitrage : gabarit local existant, quatre sujets autorisés explicitement par le mandat, URL pressão distincte pour préserver le fichier existant et éviter un chevauchement de lot, scripts d'audit non servis. Aucun merge, Ready, déploiement, DNS ou modification `main`.

Retour arrière : `git revert <commit>` sur la branche uniquement, ou fermeture de la PR draft par Filipe. Merge = GO nommé Filipe, jamais exécuté ici.
