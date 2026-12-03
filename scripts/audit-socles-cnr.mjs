#!/usr/bin/env node
/**
 * Audit mécanique des 11 pages socles CNR (Lot 0 + Lot A).
 * Vérifie les invariants de NORTE-GOVERNANCE §9 et du gabarit PLAN-REFONTE §3.4.
 * Sortie 0 uniquement si les 11 pages passent.
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const PUBLIC = path.join(ROOT, 'client', 'public');
const DOMAIN = 'https://canalizador-norte-reparos.pt';

const files = [
  ['home.html', '/'],
  ['instalacao-esquentadores.html', '/instalacao-esquentadores'],
  ['instalacao-caldeiras.html', '/instalacao-caldeiras'],
  ['remodelacao-casa-de-banho.html', '/remodelacao-casa-de-banho'],
  ['instalacao-sanitaria.html', '/instalacao-sanitaria'],
  ['manutencao-canalizacao.html', '/manutencao-canalizacao'],
  ['zona-intervencao.html', '/zona-intervencao'],
  ['sobre.html', '/sobre'],
  ['perguntas-frequentes.html', '/perguntas-frequentes'],
  ['contactos.html', '/contactos'],
  ['transparence-prix.html', '/transparence-prix']
];

const forbidden = /\b(?:fossa|saneamento|Espanha|Puebla|Verín|Andav\w*|Oímbra|24h|24\/7|48h|20 anos|IVA isento|sem IVA|Art\.\s*53|DGEG|TRIESP|wallbox|500\.000|garantia 1 ano|você|celular|geladeira|banheiro|encanador|eletricista|raio|forfait)\b/i;

const strip = (html) => html
  .replace(/<script\b[^>]*>[\s\S]*?<\/script>/gi, ' ')
  .replace(/<style\b[^>]*>[\s\S]*?<\/style>/gi, ' ')
  .replace(/<[^>]+>/g, ' ')
  .replace(/&nbsp;/g, ' ')
  .replace(/&amp;/g, '&')
  .replace(/&lt;/g, '<')
  .replace(/&gt;/g, '>')
  .replace(/&quot;/g, '"')
  .replace(/&#39;/g, "'")
  .replace(/\s+/g, ' ')
  .trim();

const words = (text) => text ? text.split(/\s+/).filter(Boolean).length : 0;

function jsonLdBlocks(html) {
  const blocks = [];
  const re = /<script\b[^>]*type=["']application\/ld\+json["'][^>]*>([\s\S]*?)<\/script>/gi;
  let m;
  while ((m = re.exec(html))) blocks.push(m[1]);
  return blocks;
}

function collectTypes(node, out = new Set()) {
  if (!node) return out;
  if (Array.isArray(node)) {
    for (const item of node) collectTypes(item, out);
    return out;
  }
  if (typeof node === 'object') {
    const t = node['@type'];
    if (Array.isArray(t)) t.forEach((x) => out.add(x));
    else if (typeof t === 'string') out.add(t);
    for (const value of Object.values(node)) collectTypes(value, out);
  }
  return out;
}

let failures = 0;
const rows = [];

for (const [file, route] of files) {
  const full = path.join(PUBLIC, file);
  const problems = [];
  if (!fs.existsSync(full)) {
    problems.push('fichier absent');
    rows.push({ file, route, h1: '-', answer: '-', words: '-', h2q: '-', p150: '-', jsonld: '-', status: 'FAIL' });
    failures++;
    continue;
  }
  const html = fs.readFileSync(full, 'utf8');
  const body = html.match(/<body\b[^>]*>([\s\S]*?)<\/body>/i)?.[1] || '';
  const visible = body
    .replace(/<header\b[^>]*>[\s\S]*?<\/header>/gi, ' ')
    .replace(/<footer\b[^>]*>[\s\S]*?<\/footer>/gi, ' ')
    .replace(/<script\b[^>]*>[\s\S]*?<\/script>/gi, ' ')
    .replace(/<style\b[^>]*>[\s\S]*?<\/style>/gi, ' ');
  const text = strip(visible);
  const wordCount = words(text);

  const h1s = [...html.matchAll(/<h1\b[^>]*>([\s\S]*?)<\/h1>/gi)].map((m) => strip(m[1]));
  if (h1s.length !== 1) problems.push(`H1=${h1s.length}`);
  if (!html.includes('src="/counter.js"')) problems.push('compteur absent');

  const answerMatch = html.match(/<p\b[^>]*class=["'][^"']*answer[^"']*["'][^>]*>([\s\S]*?)<\/p>/i);
  const answerWords = answerMatch ? words(strip(answerMatch[1])) : 0;
  if (answerWords < 40 || answerWords > 60) problems.push(`réponse=${answerWords} mots`);

  const h2s = [...html.matchAll(/<h2\b[^>]*>([\s\S]*?)<\/h2>/gi)].map((m) => strip(m[1]));
  const h2q = h2s.filter((h) => h.endsWith('?')).length;
  if (h2q < 5) problems.push(`H2 questions=${h2q}`);

  if (wordCount < 700 || wordCount > 1000) problems.push(`volume=${wordCount}`);

  const paragraphs = [...visible.matchAll(/<p\b[^>]*>([\s\S]*?)<\/p>/gi)].map((m) => strip(m[1]));
  const p150 = paragraphs.filter((x) => words(x) > 150).length;
  if (p150 > 0) problems.push(`paragraphes>150=${p150}`);

  const blocks = jsonLdBlocks(html);
  let types = new Set();
  let jsonOk = blocks.length > 0;
  for (const block of blocks) {
    try {
      types = collectTypes(JSON.parse(block), types);
    } catch {
      jsonOk = false;
    }
  }
  if (!jsonOk) problems.push('JSON-LD invalide');
  for (const required of ['Service', 'FAQPage', 'BreadcrumbList']) {
    if (!types.has(required)) problems.push(`JSON-LD ${required} absent`);
  }
  if (!types.has('Plumber') && !types.has('LocalBusiness')) problems.push('JSON-LD Plumber/LocalBusiness absent');

  const faqBlock = blocks.map((b) => { try { return JSON.parse(b); } catch { return null; } }).find((b) => b && JSON.stringify(b).includes('FAQPage'));
  const faqCount = faqBlock ? (JSON.stringify(faqBlock).match(/"@type":"Question"/g) || []).length : 0;
  if (faqCount < 4) problems.push(`FAQ=${faqCount}`);

  const canonical = html.match(/<link\b[^>]*rel=["']canonical["'][^>]*href=["']([^"']+)["']/i)?.[1];
  if (canonical !== `${DOMAIN}${route}`) problems.push(`canonical=${canonical || 'absent'}`);

  if (!/<meta\b[^>]*name=["']robots["'][^>]*content=["']index,follow["']/i.test(html)) problems.push('robots!=index,follow');
  if (!/<meta\b[^>]*name=["']cnr-socle["'][^>]*content=["']v1["']/i.test(html)) problems.push('marqueur cnr-socle absent');

  if (forbidden.test(text)) {
    const hit = text.match(forbidden)?.[0];
    problems.push(`interdit=${hit}`);
  }

  for (const price of ['70 €/hora', '30 €', '100 €/hora', '50 €', 'TTC', 'IVA incluído']) {
    if (!text.includes(price)) problems.push(`prix manquant=${price}`);
  }
  if (/€\s*\/\s*km|por km|Z[1-6]\b/i.test(text)) problems.push('prix zone/km');

  const status = problems.length ? 'FAIL' : 'PASS';
  if (problems.length) failures++;
  rows.push({ file, route, h1: h1s.length, answer: answerWords, words: wordCount, h2q, p150, jsonld: types.size, status, problems: problems.join('; ') });
}

console.log('file\troute\tH1\tanswer\twords\tH2?\tp>150\tjsonld\tstatus');
for (const r of rows) {
  console.log([r.file, r.route, r.h1, r.answer, r.words, r.h2q, r.p150, r.jsonld, r.status].join('\t'));
  if (r.problems) console.log(`  -> ${r.problems}`);
}
console.log(`\n${rows.length - failures}/${rows.length} pages PASS`);
process.exit(failures ? 1 : 0);
