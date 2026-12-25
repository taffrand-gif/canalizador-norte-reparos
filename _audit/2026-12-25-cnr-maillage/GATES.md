# GATES — CNR maillage home → contenus, 2026-12-25

<!-- Plan écrit AVANT le code. Rédaction interne française ; ancres client PT-PT, sans emojis. -->

BASE: 5fd0a8781b2aae8ba72bd9d55ec998f0555fd7fc
HEAD: UNIQUE_COMMIT_SUR_BRANCHE_CNR_MAILLAGE
FILES_SHA256: data/maillage-home.json=a48321587ce4ae907f67d536af4280a05de75f9c485c96278c841f24b896597f ; client/public/home.html=2a98ba92be45eb3f5d53b5ff5f9f2f7a86cc5e90c754881442ee22129f70f7f7 ; scripts/prerender-socles-cnr.mjs=aa5cb125fd59dbf6efc4293b51750787621c90644e210be4f15cac254ba2afd0
POPULATION: 112 pages indexables audit ; 4796 HTML de build
BRANCH: lot/cnr-maillage-20261225

## Objectif mesurable (1 ligne)

Ajouter 44 liens propres depuis la home vers les contenus blog/concelhos/guias et les 5 pages racine prioritaires ; supprimer 25 orphelins et réduire de 71 à 14 les pages orphelines ou à profondeur >3 sur les 112 pages de l'audit, selon le calcul local source, sans prétendre à une mesure production.

## Constats et arbitrage

Audit source : `/Users/admin/norte-concurrents-2026-12-25/maillage_4sites_20261225.json` (CNR : 112 indexables, 36 orphelins, 60 unreachable, soit 76 pages uniques orphelines OU unreachable). Les listes JSON `orphans_urls` et `deep_urls` sont tronquées à 25 éléments. La source locale permet de reconstruire la population complète (36/60), sans nouveau crawl production. Un calcul local du graphe sur la home générée reproduit ces chiffres avant modification ; après modification il estime 11 orphelins et 14 unreachable (union 14). Le chiffre 60 est le nombre unreachable, pas l'union orphelins+unreachable. Sur la home réellement générée à HEAD, le calcul local donne 71 pages uniques (60 unreachable + 11 orphelins atteignables profondément) ; l'ancienne racine HTML non générée donnait 76, dont le plan initial retenait ce chiffre. La preuve finale est fondée sur la home servie par le build, pas sur cette ancienne racine.

Arbitrage : conserver une source de données unique `data/maillage-home.json` (3 groupes, 44 liens), utilisée par un petit helper du générateur `scripts/prerender-socles-cnr.mjs` et rejouée dans la home statique générée. Le build local a révélé que `spa-entry-rename.mjs` remplace la racine par `home.html` ; le premier essai dans `index.html` a donc été restauré à HEAD, sans le conserver dans le diff. Le bloc n'est ajouté qu'à `page.slug === 'home'`, pas aux 10 autres socles. Calcul final source/build : 57 pages passent de orphelin/au-delà-de-3-clics à ≤3 clics et au moins un lien entrant, dont 44 cibles directes et 13 descendants ; le plan initial estimait 62 depuis l'ancienne racine. Ce calcul ne prétend pas remplacer un crawl post-déploiement.

Aucun fichier de titre/description/meta, robots, canonical, JSON-LD, sitemap ou redirection modifié. Aucun prix, délai, avis, équipement ou promesse métier ajouté. Les textes d'ancres réutilisent les H1 existants. Liens internes relatifs, chemins propres sans `.html` et sans slash final, `/` excepté. L'URL audit `/blog/` est écrite `/blog` conformément à la convention propre demandée.

## Source active et périmètre final

- `client/public/home.html` : footer réellement renommé `/` par `scripts/spa-entry-rename.mjs` au build ; 44 ancres ajoutées dans une seule section, footer avant le bloc legal.
- `client/public/index.html:115-118` : première piste legacy, liens propres mais générée en `/app.html` au build ; fichier restauré à `origin/main`, aucun lien ajouté dans le diff final.
- `client/src/pages/OptimizedHome.tsx:19,30,84` : Header/Footer React sur une autre surface, non retenus pour éviter une dérive multi-layout.
- `data/maillage-home.json` : catalogue PT-PT de 44 href/text/title, source unique des liens ajoutés.
- `scripts/prerender-socles-cnr.mjs:80-81,972` : petit helper de rendu réutilisable, appelé conditionnellement sur la home ; 10 autres socles générés restent identiques.
- `client/public/blog/index.html`, `client/public/concelhos/*.html`, `client/public/*.html` : fichiers cibles présents en source et dans `dist/public` ; `/blog` est servi par la route SPA `/app` existante.
- `package.json:6-9,18`, `vercel.json` : build Vite + postbuild, chemins propres via `cleanUrls` ; `prebuild` rejoue les socles générés.
- `.git/hooks/pre-commit:77-110` : maillage-gate vérifie les liens NOUVEAUX HTML staged contre sitemap/HTML servis. Le hook est exécuté par le commit natif, sans `--no-verify`.

## Cibles exactes et lien source ajouté

Source pour toutes les lignes : `/` (`client/public/index.html`), nouveau footer « Explore a Norte Reparos », sous-section indiquée. Profondeur attendue : 1 clic ; contenu correspondant servi en 200 par le build local, pas de 404 attendu.

### Guias e dicas (blog) — 11 liens

| URL cible | Lien source ajouté |
|---|---|
| `/blog` | Home `/` → footer → Guias e dicas → Todos os artigos |
| `/blog/agua-amarela-torneira-causa` | Home `/` → footer → Guias e dicas → Água amarela na torneira |
| `/blog/agua-calcario-solucoes` | Home `/` → footer → Guias e dicas → Água calcária: soluções |
| `/blog/canalizacao-piscina-guia` | Home `/` → footer → Guias e dicas → Canalização de piscina |
| `/blog/chuveiro-pressao-fraca-solucoes` | Home `/` → footer → Guias e dicas → Chuveiro com pressão fraca |
| `/blog/como-desentupir-banheira` | Home `/` → footer → Guias e dicas → Como desentupir a banheira |
| `/blog/como-detectar-fuga-contador` | Home `/` → footer → Guias e dicas → Como detetar uma fuga pelo contador |
| `/blog/como-fechar-agua-casa` | Home `/` → footer → Guias e dicas → Como fechar a água em casa |
| `/blog/como-instalar-aquecimento-central` | Home `/` → footer → Guias e dicas → Como instalar aquecimento central |
| `/blog/esgoto-entupido-sinais` | Home `/` → footer → Guias e dicas → Sinais de esgoto entupido |
| `/blog/infiltracao-parede-origem` | Home `/` → footer → Guias e dicas → Origem de infiltração na parede |

### Concelhos — 10 liens

| URL cible | Lien source ajouté |
|---|---|
| `/concelhos/alfandega-da-fe` | Home `/` → footer → Concelhos → Alfândega da Fé |
| `/concelhos/boticas` | Home `/` → footer → Concelhos → Boticas |
| `/concelhos/carrazeda-de-ansiaes` | Home `/` → footer → Concelhos → Carrazeda de Ansiães |
| `/concelhos/freixo-de-espada-a-cinta` | Home `/` → footer → Concelhos → Freixo de Espada à Cinta |
| `/concelhos/mesao-frio` | Home `/` → footer → Concelhos → Mesão Frio |
| `/concelhos/mondim-de-basto` | Home `/` → footer → Concelhos → Mondim de Basto |
| `/concelhos/murca` | Home `/` → footer → Concelhos → Murça |
| `/concelhos/ribeira-de-pena` | Home `/` → footer → Concelhos → Ribeira de Pena |
| `/concelhos/sabrosa` | Home `/` → footer → Concelhos → Sabrosa |
| `/concelhos/santa-marta-de-penaguiao` | Home `/` → footer → Concelhos → Santa Marta de Penaguião |

### Páginas racine et guides — 23 liens

| URL cible | Lien source ajouté |
|---|---|
| `/arranjo-fugas-agua` | Home `/` → footer → Guias e assistência → Arranjo de fugas de água |
| `/aumento-pressao-agua-casa` | Home `/` → footer → Guias e assistência → Aumentar a pressão da água em casa |
| `/autoclismo-perder-agua` | Home `/` → footer → Guias e assistência → Autoclismo a perder água |
| `/canalizador-barqueiros` | Home `/` → footer → Guias e assistência → Canalizador em Barqueiros |
| `/cano-rebentado-o-que-fazer` | Home `/` → footer → Guias e assistência → Cano rebentado: o que fazer |
| `/cheiro-mau-canalizacao` | Home `/` → footer → Guias e assistência → Cheiro mau na canalização |
| `/comparacao` | Home `/` → footer → Guias e assistência → Comparação de serviços |
| `/distritos/douro` | Home `/` → footer → Guias e assistência → Douro |
| `/distritos/vila-real` | Home `/` → footer → Guias e assistência → Vila Real |
| `/empresa-canalizacao` | Home `/` → footer → Guias e assistência → Empresa de canalização |
| `/equipamento-recomendado` | Home `/` → footer → Guias e assistência → Equipamento recomendado |
| `/esquentador-avariado` | Home `/` → footer → Guias e assistência → Esquentador avariado |
| `/faq` | Home `/` → footer → Guias e assistência → Perguntas frequentes |
| `/glossario-canalizacao` | Home `/` → footer → Guias e assistência → Glossário de canalização |
| `/guia-completo-canalizacao-tras-os-montes` | Home `/` → footer → Guias e assistência → Guia de canalização em Trás-os-Montes |
| `/tuto/como-desentupir-lava-loica` | Home `/` → footer → Guias e assistência → Como desentupir o lava-loiça |
| `/tuto/como-desentupir-ralo-duche` | Home `/` → footer → Guias e assistência → Como desentupir o ralo do duche |
| `/tuto/como-desentupir-sanita` | Home `/` → footer → Guias e assistência → Como desentupir a sanita |
| `/tuto/como-evitar-canos-congelados` | Home `/` → footer → Guias e assistência → Como evitar canos congelados |
| `/tuto/como-instalar-maquina-lavar` | Home `/` → footer → Guias e assistência → Como instalar a máquina de lavar |
| `/tuto/como-manter-esquentador` | Home `/` → footer → Guias e assistência → Como manter o esquentador |
| `/tuto/como-purgar-radiadores` | Home `/` → footer → Guias e assistência → Como purgar os radiadores |
| `/assistencia-redes` | Home `/` → footer → Guias e assistência → Assistência técnica a redes |

## CHECK / EXPECT

1. CHECK : `python3 /tmp/cnr_maillage_local_graph_20261225.py /tmp/cnr-maillage-wt-20261225` avant code. EXPECT : `orphans: 36`, `unreachable: 60`, `gt3: 71`, population 112, sur baseline `home.html` HEAD. Le calcul conserve les URL originales pour résoudre les liens relatifs du blog.
2. CHECK : mêmes commandes APRÈS code. EXPECT : 44 `LINKED_TARGETS`, 44 `TARGETS_ALREADY_ORPHAN_OR_GT3`, 57 `LOCAL_IMPROVEMENTS_GT3_OR_ORPHAN` ; après : `orphans: 11`, `unreachable: 14`, `gt3: 14`. Ce n'est pas un crawl HTTP production.
3. CHECK : `grep -oE 'class="maillage-link"' client/public/index.html | wc -l`. EXPECT : `44`.
4. CHECK : `grep -c '<nav aria-label=' client/public/index.html` si le code final retient des nav ; EXPECT : `4` total (3 blocs nouveaux + nav existante), puis vérifier les 44 URL uniques et leurs fichiers source avec le script de preuve. Vérifier aussi les 44 URL uniques et leurs fichiers source avec le script de preuve.
5. CHECK : `npm run build`, `node --check scripts/prerender-socles-cnr.mjs`, parsing JSON catalogue et contrôle sitemap/source/dist. EXPECT : build et syntaxe/JSON exit 0, 0 cible absente. Mesuré : `npm run check` exit 2, erreurs TypeScript préexistantes dans des fichiers TS/serveur non touchés ; lot HTML/JS sans TS, non corrigées hors périmètre. Statut typecheck global À REVOIR, pas masqué par le build.
6. CHECK : `git diff --name-only origin/main` + `git diff origin/main -- client/public/index.html`. EXPECT : un seul fichier servie modifié (`client/public/home.html`) + générateur/catalogue, hors documentation GATES/preuves ; tous les `<head>`, title, description, canonical, robots et JSON-LD avant footer identiques à `origin/main`. Aucun HTML cible modifié.
7. CHECK : pré-commit maillage-gate natif, puis `git status`, commit unique et push de `lot/cnr-maillage-20261225`. EXPECT : liens ajoutés validés, aucun `.html` dans les nouveaux href, aucun 404 local, commit trailer `Co-authored-by: Manus <dev-agent@manus.ai>`.
7bis. CHECK : hook natif rejoué après normalisation index de dossier sans slash. EXPECT : seul `/blog` était un faux positif (`/blog/` sitemap/index servie), aucune règle404 contournée, aucun `--no-verify`. Correctif externalisé au hook commun non commité.

8. CHECK : créer la PR DRAFT uniquement, base `main`, titre demandé et body avec avant/après, preuves, NON VÉRIFIÉ et « Merge = GO Filipe ». EXPECT : `isDraft: true`, aucune fusion, aucun déploiement, aucun push sur main.

## Témoins et invariants protégés

- Témoin positif nouveau : home → `/blog` → article existant ; home → `/concelhos/sabrosa` ; home → `/arranjo-fugas-agua`.
- Témoin positif descendant : les liens existants depuis `/blog` vers ses autres articles rendent des pages supplémentaires ≤3 clics, selon graphe local.
- Témoin négatif : `/` et pages existantes non ciblées gardent leurs en-têtes/titres/descriptions et leurs CTA ; aucun texte client hors bloc ajouté ne change.
- Interdits : slash final dans les 44 href (`/blog/` corrigé en `/blog`), `.html` ajouté, PT-BR, emojis dans le nouveau contenu, lien cassé, modification de sitemap/robots/canonical/JSON-LD, valeur métier nouvelle.
- Le résultat est non exhaustif : 14 pages restent au-delà de3 clics/orphelines dans l'estimation locale. Ne pas annoncer zéro orphelin.

## Chaîne de preuve visée

source home → build local → existence des fichiers cibles + comptage des liens → graphe local avant/après → commit/PR DRAFT. HTTP/Preview/production post-changement : NON VÉRIFIÉ, aucun déploiement demandé.

## STOP autorisés

Conflit de réservation, changement de base, cible absente, hook 404, budget/contrôle impossible, valeur métier à inventer, hook nécessitant modification, périmètre dépassé. Si le build nécessite une modification massive, conserver la PR draft et reporter le blocage ; ne pas contourner les contrôles.

## Commande de clôture

Contrôle du fichier de lot à transmettre au contrôle indépendant. La population du done-gate devra être renseignée à partir du manifeste réel ; aucune exception ou autorisation n'est présumée par ce document. **Merge = GO Filipe.**
