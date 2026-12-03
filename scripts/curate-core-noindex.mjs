#!/usr/bin/env node
/**
 * curate-core-noindex.mjs — CNR : noindex des pages hors noyau éditorial.
 *
 * Le dépôt contient ~4 700 pages HTML générées (freguesias, `paa/`, déclinaisons
 * par service et par village) dont ~4 650 ne sont pas dans le noyau retenu par
 * `scripts/sitemap-core-urls.txt`. Elles diluent le crawl et le PageRank interne
 * sans apporter ni appel ni valeur métier.
 *
 * Ce script passe APRÈS `vite build` (donc après `spa-entry-rename.mjs`) sur
 * `dist/public/**\/*.html` :
 *   - page du noyau (liste blanche)  -> doit rester indexable, sinon erreur ;
 *   - page hors noyau                -> `<meta name="robots" content="noindex, follow">` ;
 *   - `app.html` (entrée SPA ciblée par les rewrites Vercel) et `404.html` -> jamais touchées.
 *
 * Il est idempotent et ne modifie que la sortie de build : les générateurs
 * (`generate-cnr-pages.py`, `prerender-*.mjs`) continuent de produire les pages
 * telles quelles, la curation est une passe unique et auditable sur le résultat.
 *
 * Branché dans `postbuild`.
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2);
const dirArg = args.find((a) => a.startsWith('--dir='));
const dryRun = args.includes('--dry-run');
const dir = dirArg ? path.resolve(dirArg.slice('--dir='.length)) : path.join(root, 'dist', 'public');
const listFile = path.join(root, 'scripts', 'sitemap-core-urls.txt');
const DOMAIN = 'https://canalizador-norte-reparos.pt';

// Fichiers techniques : jamais noindexés.
// app.html = entrée SPA cible des rewrites Vercel (la noindexer noindexerait
// toutes les routes SPA) ; 404.html = page d'erreur.
const SKIP = new Set(['app.html', '404.html']);

const ROBOTS_RE = /<meta\s+name=["']robots["']\s+content=["']([^"']*)["'][^>]*>/i;

const norm = (u) => (u.length > 1 ? u.replace(/\/+$/, '') : u);

function pathOfUrl(url) {
  return url.startsWith(DOMAIN) ? url.slice(DOMAIN.length) || '/' : url;
}

const keep = new Set(
  fs
    .readFileSync(listFile, 'utf8')
    .split('\n')
    .map((line) => line.trim())
    .filter(Boolean)
    .map((url) => norm(pathOfUrl(url)))
);
// Aligné sur curate-core-sitemap.mjs, qui garantit ces deux URLs dans le sitemap.
keep.add('/');
keep.add('/blog');

function walk(current, out) {
  for (const entry of fs.readdirSync(current, { withFileTypes: true })) {
    const full = path.join(current, entry.name);
    if (entry.isDirectory()) walk(full, out);
    else if (entry.isFile() && entry.name.endsWith('.html')) out.push(full);
  }
  return out;
}

if (!fs.existsSync(dir)) {
  console.error('[curate-core-noindex] dist/public absent — lancer après vite build');
  process.exit(1);
}

function urlFor(file) {
  const rel = path.relative(dir, file).split(path.sep).join('/');
  if (rel === 'index.html') return { rel, url: '/' };
  if (rel.endsWith('/index.html')) return { rel, url: `/${rel.slice(0, -'index.html'.length)}` };
  return { rel, url: `/${rel.slice(0, -'.html'.length)}` };
}

const files = walk(dir, []);
const coreFound = new Set();
const violations = [];
const noHead = [];
let injected = 0;
let alreadyNoindex = 0;
let merged = 0;
let skipped = 0;

for (const file of files) {
  const { rel, url } = urlFor(file);
  const key = norm(url);

  if (SKIP.has(rel)) {
    skipped += 1;
    continue;
  }

  let html = fs.readFileSync(file, 'utf8');
  const isCore = keep.has(key);

  if (isCore) {
    coreFound.add(key);
    const m = html.match(ROBOTS_RE);
    if (m && /noindex/i.test(m[1])) violations.push(rel);
    continue;
  }

  const m = html.match(ROBOTS_RE);
  if (m) {
    const all = [...html.matchAll(new RegExp(ROBOTS_RE.source, 'gi'))];
    if (all.length === 1 && /noindex/i.test(m[1])) {
      alreadyNoindex += 1;
      continue;
    }
    // Certaines pages portent deux balises robots (générateur + template) :
    // on conserve la première position, on fusionne en une seule directive.
    const keepNoFollow = all.some((x) => /nofollow/i.test(x[1]));
    const directive = keepNoFollow ? 'noindex, nofollow' : 'noindex, follow';
    let first = true;
    html = html.replace(new RegExp(ROBOTS_RE.source, 'gi'), () => {
      if (first) {
        first = false;
        return `<meta name="robots" content="${directive}">`;
      }
      return '';
    });
    merged += 1;
  } else {
    const head = html.match(/<head[^>]*>/i);
    if (!head) {
      noHead.push(rel);
      continue;
    }
    const at = head.index + head[0].length;
    html = `${html.slice(0, at)}\n  <meta name="robots" content="noindex, follow">${html.slice(at)}`;
    injected += 1;
  }
  if (!dryRun) fs.writeFileSync(file, html);
}

const coreMissing = [...keep].filter((u) => !coreFound.has(u));

console.log(
  `[curate-core-noindex]${dryRun ? ' (dry-run)' : ''} html=${files.length} core=${coreFound.size}/${keep.size} ` +
    `noindex_new=${injected} noindex_merged=${merged} noindex_already=${alreadyNoindex} ` +
    `skipped=${skipped} missing_head=${noHead.length}`
);
if (coreMissing.length) {
  console.log(`[curate-core-noindex] core absent de dist: ${coreMissing.join(', ')}`);
}
if (noHead.length) {
  console.log(`[curate-core-noindex] sans <head>: ${noHead.join(', ')}`);
}

if (violations.length) {
  console.error(
    `[curate-core-noindex] ECHEC — ${violations.length} page(s) du noyau noindexee(s): ${violations.join(', ')}`
  );
  process.exit(1);
}
