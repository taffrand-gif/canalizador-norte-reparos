# GATES — CNR FAQPage JSON-LD, 2026-12-25

Objectif mesurable : ajouter un seul bloc FAQPage JSON-LD et une FAQ visible cohérente, 5 Q/R PT-PT, sur chacune des 12 pages indexables ciblées ; 12/12 résiduels `--check = 0`, aucun changement hors FAQ/scripts FAQPage.

BASE: 47469cce8e3b5d3bbe0a58d3686da3051f544a14
HEAD: UNIQUE_COMMIT_SUR_BRANCHE_CNR_FAQ
FILES_SHA256: RENSEIGNE_APRES_COMMIT_UNIQUE
POPULATION: 12 HTML ciblés en source, 12 URL CNR de l'audit prod ; aucune autre page servie
BRANCH: lot/cnr-faqpage-20261225

## Source active et arbitrage

- Source audit : `/Users/admin/norte-concurrents-2026-12-25/faqpage_gaps_20261225.json` clé CNR, 12 URL ; contrôleur reproduit : `/Users/admin/norte-concurrents-2026-12-25/audit_4sites_20261225.py` lignes 45-82.
- Faits : `~/work/Sites/_governance/20-BUSINESS-FACTS.json`, doctrine 10/30/40 lue ; `AGENTS.md`, `SEO_PLAN.md`, `MARKETING.md` lus.
- Faits nouvellement publiés : aucun prix, délai, zone, avis, garantie, concurrent ou adresse par ville. Les FAQ réutilisent uniquement les informations déjà présentes sur chaque page ; la grille tarifaire n'est pas reprise dans les nouvelles Q/R.
- Pattern existant : `client/src/components/FAQSection.tsx:12-73` associe la même donnée aux Q/R JSON-LD et à la FAQ visible (`details`). Ce composant est étendu par un catalogue partagé, sans changer son interface publique.
- Guides : `scripts/prerender-guias-cnr.mjs:32-102` ; source React et extraction statique. Ce générateur n'est PAS exécuté pendant le lot : il écraserait des post-traitements money sur 9 articles hors cibles. Les 5 sources React concernées sont ajustées pour une future régénération ; le build applique une correction bornée aux 12 sorties HTML, après les générateurs existants.
- Socles : `scripts/prerender-socles-cnr.mjs` et `scripts/prerender-piliers-cnr.mjs` régénèrent Mondim et les 4 districts ; `package.json:18` les rejoue. L'injection FAQ ciblée s'exécute après eux. Les sorties des autres socles restent comparées à HEAD.
- Guide racine : `arranjo-esquentadores`, `cheiro-mau-canalizacao`, `esquentador-avariado` sources TSX ; les deux articles P1 et `blog/esquentador-nao-aquece` sources TSX. `tecnologia-roleak-acustica.html` : snapshot statique existant, aucun générateur identifié par recherche de sa prose/nom.
- Whitelist `scripts/sitemap-core-urls.txt` et `scripts/curate-core-noindex.mjs` : lecture seule, aucune modification. Aucun title/description/OG/Twitter/breadcrumb/maillage/robots/canonical/sitemap modifié. Les anciens JSON-LD Article/Service/WebPage/LocalBusiness/BreadcrumbList restent identiques.
- `esquentador-avariado.html` contient deux copies de la FAQ (constat baseline) ; la correction les remplace par un seul bloc FAQ, sans duplication après build. Le composant React concerné possède une copie seulement.

## Baseline mesurée AVANT code

Commande : audit BeautifulSoup local sur les 12 URL du JSON source. Les `script[type="application/ld+json"]` absents dans les deux articles P1 expliquent le manque FAQPage même si le TSX contient un bloc jamais matérialisé. Tous les fichiers HTML restent indexables. FAQ visibles : 12/12 ; FAQPage JSON-LD : 0/12 ; détail visibles existants : 10 pages ont 3–8 entrées, les deux articles ont 5 entrées chacun. Les 10 anciennes FAQ ne respectent pas toutes le format 4–6 / 40–80 ; elles sont donc normalisées dans leur bloc autorisé.

| Cible | Bloc à remplacer |
|---|---|
| `/blog/esgoto-entupido-sinais` | H2 FAQ jusqu'à la fermeture du parent |
| `/blog/infiltracao-parede-origem` | H2 FAQ jusqu'à la fermeture du parent |
| `/arranjo-esquentadores` | section FAQ existante |
| `/blog/esquentador-nao-aquece` | section `#faq` |
| `/cheiro-mau-canalizacao` | section FAQ existante |
| `/concelhos/mondim-de-basto` | section FAQ existante |
| `/distritos/braganca` | section FAQ existante |
| `/distritos/douro` | section FAQ existante |
| `/distritos/tras-os-montes` | section FAQ existante |
| `/distritos/vila-real` | section FAQ existante |
| `/esquentador-avariado` | les 2 sections FAQ existantes → 1 |
| `/tecnologia-roleak-acustica` | section `.faq` existante |

La baseline SHA256 de chaque fichier est enregistrée dans `baseline.json` par le contrôleur, avant toute écriture. Le générateur ne remplace des FAQ connues que si leur bloc est reconnu ; aucun remplacement par regex de prose et aucun fichier hors 12.

## Rédaction et preuve

CHECK : 12 URL exactes de l'audit, 5 Q/R uniques par page, 40–80 mots par réponse, phrases déclaratives, PT-PT, sans emoji ni formulations interdites. EXPECT : 60 réponses valides. Contrôles métier : mêmes domaines/services que la page, aucune expansion de couverture, aucun chiffre nouveau.

CHECK : `node scripts/inject-faqpage-cnr.mjs --check` AVANT puis APRÈS code. EXPECT : 12 cibles manquantes avant ; après build 0/12 manquantes, aucune autre cible inspectée ou écrite.

CHECK : parser JSON et lecture récursive `@graph` ; Q/R extraites du FAQPage, comparées aux textes `<summary>/<p>` ou `<h3>/<p>` visibles. EXPECT : JSON valide ; 12 FAQPage uniques ; 5 Q/R identiques par page ; aucun ancien FAQPage dupliqué.

CHECK : canonisation par retrait des seules sections FAQ et du seul script FAQPage, comparaison aux fichiers `origin/main` HEAD. EXPECT : zéro octet différent hors FAQ ; tous les JSON-LD existants, styles hors FAQ, head, CTA, liens et texte préservés. Le nouveau script FAQPage n'est jamais exclu par expression de suppression grossière du JSON-LD Article.

CHECK : `npm run build` ; vérifier `dist/public` et le noindex whitelist. EXPECT : exit 0 ; 12/12 source et dist avec `index` et sans `noindex` ; core-indexable présent sans modification ; `--check` 0 résiduel dans source et dist.

CHECK : 2e exécution du postbuild ou script `--apply`. EXPECT : zéro fichier modifié, 12/12 inchangés ; même résultats après build.

CHECK : `git diff --check`, `git diff --name-only origin/main`, commit unique ; pre-commit natif sans `--no-verify`. EXPECT : uniquement 12 HTML, catalogue, composant, 5 TSX guides, générateur borné, intégration prebuild, contrôleur, GATES/preuves. La production n'est pas déployée.

## Témoins

- Positif : les 12 URL cibles localisées par chemin propre → fichier HTML ; parses JSON-LD FAQPage, 5 Q/R ; témoin avec FAQ déjà existante (`esquentador-avariado`) et témoin précédemment sans JSON-LD matérialisé (2 articles P1).
- Négatif légitime : 9 articles guides hors cibles + 6 socles hors cibles = 15 sorties des générateurs laissées identiques à HEAD ; scripts sitemap/core et home maillage restent identiques.
- Interdits contrôlés : « garantiz », « resposta rápida », « O ÚNICO », « Preços Fixos », avis, concurrents, PT-BR ; pas d'emoji dans les nouvelles Q/R.

## Chaîne de preuve visée et NON VÉRIFIÉ

source React + catalogue → 12 HTML ciblés → build Vite → 12 `dist/public` → audit JSON/visibilité/invariants/idempotence → commit unique → push branche → PR draft.

HTTP production, Preview, DOM rendu navigateur, consentement et déploiement : NON VÉRIFIÉ, aucune autorisation de merge/publication demandée. Aucun merge, Ready, main push, Vercel production, régénération des guides non ciblés.

## Commande de clôture

Contrôle mécanique : `node scripts/inject-faqpage-cnr.mjs --check` ; audit indépendant rejoué sur les 12 URL ; `npm run build` ; second `--apply` idempotent. Les fichiers FILES_SHA256 et HEAD seront remplis depuis le commit unique réel. Aucune exception ni waiver autorisé par ce document.

FINI = [--check + audit + build + idempotence][12 URL cibles][commit final][origin/main 47469cce8][PASS_SOURCE/BUILD local][production NON VÉRIFIÉE][0 exception].

Merge = GO Filipe.
