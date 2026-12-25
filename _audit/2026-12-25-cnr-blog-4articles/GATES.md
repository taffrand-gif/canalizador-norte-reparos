# GATES — CNR, quatre articles blog, 2026-12-25

BASE: 308c1dd8e3
HEAD: a803357ff8
FILES_SHA256: a5956d51aafd516306453047145b339fda2886c6da4e039d20d6f2f88f2275c5
POPULATION: 5148 HTML de base ; 11 fichiers versionnés modifiés avant EVIDENCE (4 articles, index, sitemap source, curation, GATES, 3 scripts d'audit). Copie client/sitemap.xml ignorée, générée par script.
BRANCH: lot/cnr-blog-4articles-20261225

## Objectif mesurable

Quatre articles PT-PT autonomes de 1 200 à 1 800 mots, distincts, indexables, avec un H1, FAQPage concordant, liens internes existants et CTAs canoniques ; PR draft seulement.

## Source active

- Statique servi : `client/public/blog/index.html` (gabarit, liens) et `client/public/blog/wc-entupido-o-que-fazer.html` (structure).
- Publication : `scripts/sync-client-sitemap.mjs:34-60` copie `public/sitemap.xml` vers `client/public/sitemap.xml`.
- Curation : `scripts/curate-core-sitemap.mjs:29-66` conserve uniquement `scripts/sitemap-core-urls.txt` et ajoute `/blog/`.
- Doctrine : `~/work/Sites/_governance/20-BUSINESS-FACTS.json`, `30-CONTENT-DOCTRINE.md`, `10-SAFETY.md`, `40-RUNBOOKS.md` lus avant code.
- Personnes et conversion : voix collective Norte Reparos, numéro plomberie 928 484 451 uniquement ; aucune donnée privée, aucun claim DGEG.

## Fichiers et intention

| Fichier | Intention principale | Liens internes principaux, préexistants |
|---|---|---|
| `client/public/blog/desentupir-cano-casa.html` | desentupir cano ; diagnostic domestique | `/desentupimentos`, `/tuto/como-desentupir-ralo-duche`, `/arranjo-fugas-agua` |
| `client/public/blog/sanita-entupida-causas-ajuda.html` | desentupir sanita ; WC uniquement | `/tuto/como-desentupir-sanita`, `/desentupimentos`, `/arranjo-fugas-agua` |
| `client/public/blog/deteccao-fugas-sinais-metodos.html` | deteção de fugas ; diagnostic non urgent | `/detecao-fugas-agua`, `/arranjo-fugas-agua`, `/blog/infiltracao-parede-origem` |
| `client/public/blog/pressao-agua-baixa-casa-solucoes.html` | pressão de água baixa ; limites des réglages | `/aumento-pressao-agua-casa`, `/como-aumentar-pressao-agua`, `/tuto/como-verificar-pressao-agua` |

Chemins vérifiés dans le worktree AVANT rédaction ; cible `.html` et slash terminal interdits pour les liens éditoriaux afin de rester sur le canonical sans redirection. `/blog/` est le hub canonical existant ; la navigation utilise `/blog` conformément au hook de maillage existant.

## CHECK / EXPECT

1. `python3 _audit/2026-12-25-cnr-blog-4articles/check_articles.py --repo . --base 308c1dd8e3` : exit 0 ; 4/4 articles, 1 200–1 800 mots visibles par article, exactement un H1, H2/H3, 4–6 FAQ identiques au JSON-LD, date publication `2026-12-25`, auteur Organization `Norte Reparos`, 2–3 liens de conversion internes par article, tous les liens internes existants, canonical et OG complets, Article/FAQPage/BreadcrumbList syntaxiquement valides.
2. `python3 _audit/2026-12-25-cnr-blog-4articles/check_articles.py --repo . --base 308c1dd8e3 --residual` : exit 0 ; aucun défaut du périmètre, 4 entrées blog + 4 entrées sitemap, page de base intacte, autres HTML inchangés, sitemap client = source.
3. Titles ≤ 60 caractères ET suffixe exact ` | Norte Reparos` ; descriptions 80–155 caractères ; une seule canonical self URL par page. Attendu : 4/4 verts, témoin de mesure des longueurs imprimé.
4. JSON-LD : `json.loads` natif Python sur chaque script ; types obligatoires présents ; aucune Review/AggregateRating ni prix. FAQ visible et structurée concordante ; aucune promesse de délai, réparation sans travaux, détection systématique ou équipement non autorisé.
5. Liens internes : tentative HTTP locale bloquée par `PermissionError: Operation not permitted` sur bind 127.0.0.1. Fallback autorisé : vérification du chemin source de tous les liens, exit 0 ; aucun 404 de source. Pas de domaine de production modifié.
6. `git diff --check` : exit 0. `node --check scripts/sync-client-sitemap.mjs` et `node --check scripts/curate-core-sitemap.mjs` : exit 0. Syntaxe Python vérifiée par `compile`. `npm run check` : exit 2 sur fichiers préexistants ; intersection des fichiers en erreur et du diff du lot = ensemble vide. TypeScript global NON VÉRIFIÉ, sans impact nouveau sur les articles statiques.
7. `npx vite build` : exit 0, quatre articles et sitemap présents dans `dist/public`. Aucun script prebuild massif n'est rejoué. Build et HTTP local seulement ; Preview, DOM et Production NON VÉRIFIÉ.
8. 4 commits de contenu distincts, un par article ; intégration index/sitemap/source de curation et outil de contrôle commitée après le prototype, sans modification hors périmètre. `git diff --name-only 308c1dd8e3..HEAD` permet le manifeste FILES_SHA256. `git diff --quiet 308c1dd8e3 -- client/public/blog/wc-entupido-o-que-fazer.html` : exit 0, témoin négatif.
9. PR `gh pr create --draft --base main` ; aucun merge, aucun Ready, aucun déploiement ni changement main.

## Preuves et limites

Statut visé : `PASS_SOURCE + PASS_BUILD + PASS_HTTP` ; NON VÉRIFIÉ : Preview publique, DOM navigateur, consentement rendu, Production. Un serveur statique local prouve les fichiers liés, pas le routing complet Vercel. Aucun Preview/DOM/Production n'est revendiqué.

## STOP autorisés

Fait métier absent ou ambigu, conflit de réservation, travail dans le worktree déjà occupé, changement de base origin/main, dépassement de périmètre, échec des invariants après correction raisonnée. Aucun merge déclenché ou autorisé.

## Commande de clôture

Contrôle déterministe local ci-dessus, puis SHA final et `FILES_SHA256` dans `EVIDENCE.md`. Le done-gate global n'est pas revendiqué : Preview/DOM/Production non exécutés et aucun besoin de production pour ce mandat draft.

## Arbitrage et retour arrière

Le mandat Filipe fournit directement les quatre sujets ; le gabarit local statique existant est le prototype de structure. Pas de nouveau composant React ni de génération massive. Le chemin `/tmp/cnr-blog-wt-20261225` est déjà occupé par une autre réservation ; nouveau worktree isolé `/tmp/cnr-blog-4articles-20261225`. Retour arrière : `git revert <commit>` sur la branche uniquement ; fermeture PR par Filipe si nécessaire. Merge = GO nommé Filipe, jamais exécuté ici.

L'article existant `pressao-agua-baixa-causas-solucoes.html` est conservé byte-for-byte : l'URL demandée pour le quatrième sujet devient `pressao-agua-baixa-casa-solucoes.html`, afin d'éviter une réécriture d'un article et un chevauchement avec le lot FAQPage. La route générique `/canalizador-urgente` est absente du worktree et n'est pas répliquée : cible vérifiée `/servicos`. La navigation utilise `/blog`, reconnu par le hook Git, sans modifier le canonical `/blog/`.
