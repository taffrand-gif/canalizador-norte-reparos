#!/usr/bin/env node
/**
 * Curation du sitemap CNR : ne conserver que le noyau éditorial.
 *
 * Le sitemap source (`public/sitemap.xml`) est construit par accumulation par
 * `scripts/generate-cnr-pages.py` : il contient ~4 770 URLs, dont des milliers
 * de pages locales générées (freguesias, pages `paa/`, déclinaisons par service
 * et par village) qui diluent les pages qui comptent réellement.
 *
 * Ce script filtre le sitemap sur la liste blanche versionnée
 * `scripts/sitemap-core-urls.txt` (~120 URLs : accueil, services, pages
 * corporate, guides, concelhos, 10 villes prioritaires, blog avec impressions
 * GSC, tuto, urgences, distritos, piliers).
 *
 * Il est idempotent : une deuxième exécution ne modifie rien. Il est branché
 * dans `prebuild` après `curate-piliers-cnr-sitemap.mjs` et avant
 * `sync-client-sitemap`.
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const sitemapFile = path.join(root, 'public', 'sitemap.xml');
const listFile = path.join(root, 'scripts', 'sitemap-core-urls.txt');
const DOMAIN = 'https://canalizador-norte-reparos.pt';

const keep = new Set(
  fs.readFileSync(listFile, 'utf8').split('\n').map((line) => line.trim()).filter(Boolean)
);
// L'accueil n'est pas toujours présente dans le sitemap source : on l'ajoute.
keep.add(`${DOMAIN}/`);

let xml = fs.readFileSync(sitemapFile, 'utf8');
const blocks = xml.match(/<url>[\s\S]*?<\/url>/g) || [];
if (blocks.length === 0) {
  console.log('[curate-core-sitemap] no-op (sitemap already empty)');
  process.exit(0);
}

const header = xml.slice(0, xml.indexOf('<url>'));
const footer = xml.slice(xml.lastIndexOf('</url>') + '</url>'.length);
const kept = [];
const dropped = [];
const seen = new Set();

for (const block of blocks) {
  const match = block.match(/<loc>\s*([^<]+?)\s*<\/loc>/);
  if (!match) {
    dropped.push('(block without loc)');
    continue;
  }
  const loc = match[1].trim();
  if (keep.has(loc)) {
    kept.push(block);
    seen.add(loc);
  } else {
    dropped.push(loc);
  }
}

// Ajoute les hubs absents du sitemap source, sans lastmod pour rester idempotent.
const ensure = [
  [`${DOMAIN}/`, '1.0'],
  [`${DOMAIN}/blog/`, '0.8'],
  // Lot P1 concurrents 2026-12-25 (GO Filipe) : articles blog sans page équivalente (anti-cannibalisation vérifiée).
  [`${DOMAIN}/blog/infiltracao-parede-origem`, '0.6'],
  [`${DOMAIN}/blog/esgoto-entupido-sinais`, '0.6'],
];
for (const [url, priority] of ensure) {
  if (!seen.has(url)) {
    kept.unshift(`<url><loc>${url}</loc><priority>${priority}</priority></url>`);
    seen.add(url);
  }
}

// URLs de la liste blanche absentes du sitemap source (typo ou page supprimée).
const missing = [...keep].filter((url) => !seen.has(url));

const out = `${header}${kept.join('\n')}${footer}`;
const changed = out !== xml;
if (changed) fs.writeFileSync(sitemapFile, out);

console.log(
  `[curate-core-sitemap] ${changed ? 'updated' : 'no-op'} before=${blocks.length} after=${kept.length} dropped=${dropped.length} missing=${missing.length}`
);
if (missing.length > 0) {
  console.log(`[curate-core-sitemap] missing from source: ${missing.join(', ')}`);
}
