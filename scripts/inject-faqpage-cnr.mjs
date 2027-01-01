#!/usr/bin/env node
// Post-pre-render CNR : uniquement les 12 HTML ciblés, catalogue partagé.
// Arbitrage : le générateur guides régénère 9 articles money hors cible et n'est
// jamais exécuté ici ; ses 5 sources React sont alignées pour une future passe.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';
import { renderFaqCnr } from './faqpage-cnr.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const VERSION = '20261225';
const catalog = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/cnr-faqpage-20261225.json'), 'utf8'));
const baselineFile = path.join(ROOT, '_audit/2026-12-25-cnr-faqpage/baseline-skeletons.json');
const args = new Set(process.argv.slice(2));
const apply = args.has('--apply');
const writeBaseline = args.has('--write-baseline');
const slugs = Object.keys(catalog.pages);
const sha = (value) => crypto.createHash('sha256').update(value).digest('hex');
const decodeHtml = (value) => value.replace(/&(?:amp|lt|gt|quot|#39);/g, (c) => ({ '&amp;': '&', '&lt;': '<', '&gt;': '>', '&quot;': '"', '&#39;': "'" }[c]));
const fail = (message) => { throw new Error(message); };
const FAQ_HEADING = /<h2\b[^>]*>[\s\S]*?Perguntas [Ff]requentes[\s\S]*?<\/h2>/;

function schemaTypes(value) {
  const out = [];
  const visit = (node) => {
    if (Array.isArray(node)) { node.forEach(visit); return; }
    if (!node || typeof node !== 'object') return;
    const type = node['@type'];
    if (Array.isArray(type)) out.push(...type);
    else if (type) out.push(type);
    visit(node['@graph']);
  };
  visit(value);
  return out;
}

function faqScripts(html) {
  const scripts = [];
  for (const match of html.matchAll(/<script\b[^>]*type="application\/ld\+json"[^>]*>([\s\S]*?)<\/script>/g)) {
    try {
      const value = JSON.parse(match[1]);
      if (schemaTypes(value).includes('FAQPage')) scripts.push(match[0]);
    } catch { /* All non-FAQ JSON is validated separately below. */ }
  }
  return scripts;
}

function removeFaq(html, slug) {
  let output = html;
  for (const script of faqScripts(output)) output = output.replace(script, '');
  output = output.replace(new RegExp(`<section\\b[^>]*data-cnr-faqpage="${VERSION}"[^>]*>[\\s\\S]*?<\\/section>`, 'g'), '');
  if (slug === 'blog/esgoto-entupido-sinais' || slug === 'blog/infiltracao-parede-origem') {
    return output.replace(/(<h2\b[^>]*>[\s\S]*?Perguntas [Ff]requentes[\s\S]*?<\/h2>)[\s\S]*?(<\/section>)/g, '$2');
  }
  output = output.replace(/<section\b[^>]*>[\s\S]*?<\/section>/g, (section) => FAQ_HEADING.test(section) ? '' : section);
  return output;
}

function validateCatalog() {
  if (slugs.length !== 12 || new Set(slugs).size !== 12) fail('Population catalogue attendue : 12 slugs uniques.');
  for (const slug of slugs) {
    if (slug.includes('..') || slug.startsWith('/')) fail(`Chemin non canonique : ${slug}`);
    const page = catalog.pages[slug];
    if (page.faqs.length < 4 || page.faqs.length > 6) fail(`Nombre Q/R hors 4–6 : ${slug}`);
    const canonical = `${catalog.domain}/${slug}`;
    if (!canonical.startsWith('https://canalizador-norte-reparos.pt/')) fail('Hors domaine CNR.');
    const seen = new Set();
    for (const { question, answer } of page.faqs) {
      const words = answer.trim().split(/\s+/u).length;
      if (words < 40 || words > 80) fail(`Réponse hors 40–80 mots : ${slug} (${words})`);
      if (seen.has(question)) fail(`Question dupliquée : ${slug}`);
      seen.add(question);
      for (const text of [question, answer]) {
        if (/[\u{1F000}-\u{1FAFF}\u2600-\u27BF]/u.test(text)) fail(`Emoji interdit : ${slug}`);
        if (/garantiz|resposta\s+rápida|O\s+ÚNICO|Preços\s+Fixos/iu.test(text)) fail(`Formulation interdite : ${slug}`);
        if (/\b(deslocamento|registro|celular|engates|plugue)\b/iu.test(text)) fail(`Lexique PT-BR interdit : ${slug}`);
      }
    }
  }
}

function render(page) {
  return renderFaqCnr(page, VERSION);
}

function injectFaq(html, slug) {
  for (const script of faqScripts(html)) html = html.replace(script, '');
  const { script, section } = render(catalog.pages[slug]);
  const output = html.replace('</head>', script + '</head>');
  if (slug === 'blog/esgoto-entupido-sinais' || slug === 'blog/infiltracao-parede-origem') {
    return output.replace(/(<h2\b[^>]*>[\s\S]*?Perguntas [Ff]requentes[\s\S]*?<\/h2>)[\s\S]*?(<\/section>)/g, section + '$2');
  }
  return output.replace(/<section\b[^>]*>[\s\S]*?<\/section>/g, (existing) => FAQ_HEADING.test(existing) ? section : existing);
}

function validateFile(html, slug, skeletonHash) {
  if (/<meta\b[^>]*name="robots"[^>]*content="[^"]*noindex/i.test(html)) fail(`Page noindex interdite : ${slug}`);
  if (sha(removeFaq(html, slug)) !== skeletonHash) fail(`Dérive hors FAQ, cible protégée : ${slug}`);
  for (const match of html.matchAll(/<script\b[^>]*type="application\/ld\+json"[^>]*>([\s\S]*?)<\/script>/g)) {
    try { JSON.parse(match[1]); } catch { fail(`JSON-LD invalide préexistant : ${slug}`); }
  }
  const scripts = faqScripts(html);
  if (scripts.length !== 1) fail(`FAQPage attendu unique : ${slug} (${scripts.length})`);
  const data = JSON.parse(scripts[0].match(/>([\s\S]*)<\/script>$/)[1]);
  const actual = data.mainEntity.map((question) => ({ question: question.name, answer: question.acceptedAnswer.text }));
  if (JSON.stringify(actual) !== JSON.stringify(catalog.pages[slug].faqs)) fail(`Q/R JSON-LD divergentes : ${slug}`);
  if (!html.includes(`<script type="application/ld+json" data-cnr-faqpage="${VERSION}">`)) fail(`Marqueur FAQ absent : ${slug}`);
  if (html.indexOf(`data-cnr-faqpage="${VERSION}">`) > html.indexOf('</head>')) fail(`FAQPage hors head : ${slug}`);
  const marked = [...html.matchAll(new RegExp(`<section\\b[^>]*data-cnr-faqpage="${VERSION}"[^>]*>[\\s\\S]*?<\\/section>`, 'g'))];
  if (marked.length !== 1) fail(`FAQ visible attendue unique : ${slug}`);
  const visible = [...marked[0][0].matchAll(/<details><summary>([\s\S]*?)<\/summary><p>([\s\S]*?)<\/p><\/details>/g)].map((match) => ({ question: decodeHtml(match[1]), answer: decodeHtml(match[2]) }));
  if (JSON.stringify(visible) !== JSON.stringify(catalog.pages[slug].faqs)) fail(`Q/R visibles divergentes : ${slug}`);
}

function run() {
  validateCatalog();
  const rows = slugs.map((slug) => ({ slug, file: path.join('client/public', slug + '.html') }));
  const texts = new Map(rows.map((row) => [row.slug, fs.readFileSync(path.join(ROOT, row.file), 'utf8')]));
  if (writeBaseline) {
    for (const html of texts.values()) if (faqScripts(html).length) fail('Baseline déjà patched : écrasement refusé.');
    const baseline = { base: '47469cce8e3b5d3bbe0a58d3686da3051f544a14', skeletons: Object.fromEntries(rows.map((row) => [row.slug, sha(removeFaq(texts.get(row.slug), row.slug))])) };
    fs.writeFileSync(baselineFile, JSON.stringify(baseline, null, 2) + '\n');
    console.log(JSON.stringify({ mode: 'baseline', population: rows.length }, null, 2));
    return;
  }
  const baseline = JSON.parse(fs.readFileSync(baselineFile, 'utf8'));
  if (Object.keys(baseline.skeletons).sort().join('|') !== [...slugs].sort().join('|')) fail('Population baseline divergente.');
  const rebase = [...args].filter((arg) => arg.startsWith('--rebase-baseline='));
  if (rebase.length) {
    // Dérive volontaire hors FAQ (lot CTR) : un seul slug explicite, tous les autres hash doivent rester identiques.
    if (rebase.length !== 1 || args.size !== 1) fail('Rebase : un seul --rebase-baseline=<slug> attendu.');
    const target = rebase[0].slice('--rebase-baseline='.length);
    const row = rows.find((r) => r.slug === target);
    if (!row) fail(`Rebase : slug hors population : ${target}`);
    const html = fs.readFileSync(path.join(ROOT, row.file), 'utf8');
    for (const other of rows) {
      if (other.slug === target) continue;
      if (sha(removeFaq(texts.get(other.slug), other.slug)) !== baseline.skeletons[other.slug]) fail(`Rebase refusé, dérive ailleurs : ${other.slug}`);
    }
    const next = sha(removeFaq(html, target));
    console.log(JSON.stringify({ mode: 'rebase', slug: target, before: baseline.skeletons[target], after: next }, null, 2));
    baseline.skeletons[target] = next;
    fs.writeFileSync(baselineFile, JSON.stringify(baseline, null, 2) + '\n');
    return;
  }
  const prepared = [];
  let unchanged = 0;
  let missing = 0;
  for (const row of rows) {
    const html = texts.get(row.slug);
    const skeleton = baseline.skeletons[row.slug];
    if (html.includes(`data-cnr-faqpage="${VERSION}">`)) {
      validateFile(html, row.slug, skeleton);
      unchanged++;
      continue;
    }
    missing++;
    if (sha(removeFaq(html, row.slug)) !== skeleton) fail(`Baseline hors FAQ divergente : ${row.slug}`);
    const repaired = injectFaq(html, row.slug);
    validateFile(repaired, row.slug, skeleton);
    if (repaired !== html) prepared.push({ ...row, html: repaired });
  }
  if (!apply && prepared.length) fail(`Résiduel avant build : ${prepared.length}/12 FAQPage manquants (--check).`);
  for (const row of prepared) fs.writeFileSync(path.join(ROOT, row.file), row.html);
  console.log(JSON.stringify({ mode: apply ? 'apply' : 'check', population: rows.length, valid: rows.length, missingBefore: missing, unchanged, written: prepared.length }, null, 2));
}

try { run(); } catch (error) { console.error(`BLOCKED: ${error.message}`); process.exitCode = 1; }
