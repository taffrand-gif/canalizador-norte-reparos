# GATES.md — Purge backend tRPC mort (CNR)

BASE: 2d5b12d8821b
HEAD: ce commit (framer-motion retiré de manualChunks : entrée non résolue = build cassé)
BRANCH: purge/cnr-trpc-mort-20270101
POPULATION: server/** · shared/** · client/src/** · package.json (deps) · vite.config.ts · vitest.config.ts
done-gate : non applicable (suppression code mort, pas de régénération de HTML)

## Objectif mesurable
Supprimer le backend tRPC jamais servi + ses consommateurs client morts, sans changer un octet du bundle servi (dist/public).

## Source active (preuve)
- vercel.json `outputDirectory: dist/public` → dist/index.js (esbuild serveur) jamais servi ; aucune fonction Vercel serveur (api/ = r.js redirecteur).
- `server/routers.ts` importe `./_core/trpc|context|systemRouter|notification|cookies` — `server/_core/` N'EXISTE PAS → backend tRPC non compilable, jamais exécuté.
- `server/index.ts` (express statique) n'importe pas routers → conservé (npm start local).
- Reachability esbuild depuis `client/src/main.tsx` (metafile) : QuoteForm, AIChatBox, Reserva, Testemunhos, Galeria, ComponentShowcase, DashboardLayout(+Skeleton), hooks/useAuth, lib/trpc hors graphe.

## Suppressions (fichiers)
- server/ : routers.ts storage.ts db.ts emailAutoResponse.ts googleSheetsExport.ts loyaltyProgram.ts mailchimp.ts reviewAutomation.ts + 5 tests (*.test.ts)
- drizzle/ + drizzle.config.ts (seul db.ts les utilisait)
- shared/ : images.ts topicClusters.ts types.ts videoData.ts _core/errors.ts const.ts (importeurs = code supprimé uniquement)
- client/src : lib/trpc.ts hooks/useAuth.ts const.ts components/{QuoteForm,AIChatBox,DashboardLayout,DashboardLayoutSkeleton}.tsx pages/{Reserva,Testemunhos,Galeria,ComponentShowcase,Orcamento}.tsx
- package.json deps : drizzle-orm axios zod recharts framer-motion nanoid react-hook-form @hookform/resolvers streamdown ; devDep vitest (+ vitest.config.ts : aucun test restant)
- vite.config.ts : `framer-motion` retiré de manualChunks vendor-utils

### Bundle servi (preuve)
- dist/public : 5287 fichiers ; après normalisation des noms de chunks : 0 différence JS (index.js 428152 o = 428152 o équivalent) ; index.css 168837 → 165007 o = classes Tailwind des composants supprimés (attendu, Tailwind scanne les sources). app.html : refs de chunks uniquement.
- framer-motion retiré de manualChunks : entrée non résolue = build cassé (« Could not resolve entry module "framer-motion" ») ; retrait obligatoire, cause du rehash des chunks.
- `npm run lint` : 120 erreurs sur main → 112 (dette ESLint 9 préexistante, hors CI ; quality-gate = garde) ; 0 nouvelle.

## Témoins
- Positif : bundle servi identique (sha256 fichier par fichier vs baseline 5287 fichiers).
- Négatif : server/index.ts, shared/{cityServiceMatrix,localConfig,serviceConfig,siteConfig,seoKeywords,napConfig}.ts intacts (importés par client/scripts vivants).
- Invariants : HTML servi, prebuild, sitemaps, api/r.js inchangés.

## Gate
1. `shasum -a 256` dist/public après build == baseline → 0 diff
2. `npm run ci:quality` → 0 nouvelle ; `--update` (resserrage) ; re-run 0
3. `npm run lint` → 0 ; `npm run build` → 0 ; `npm run ci:static` → 0 problème
4. `rg -n "trpc" --glob '!*.md' --glob '!node_modules' --glob '!dist'` → 0 ; chaque dep retirée : 0 importeur
5. CI PR verte

## STOP
diff bundle ≠ 0 · nouvelle erreur tsc/lint · base changée · conflict PR

## Clôture
FINI = [commande][population][commit][source][niveau][production][exceptions]
