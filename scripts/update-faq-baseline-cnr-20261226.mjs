// 2026-12-26 : baseline FAQPage CNR — resynchronise les skeletons hors FAQ des pages
// modifiées par fix_garantia_pagamentos_20261226.py (remplacements purs vérifiés par recomposition).
import fs from 'node:fs';
import crypto from 'node:crypto';
const VERSION = '20261225';
const file = '_audit/2026-12-25-cnr-faqpage/baseline-skeletons.json';
const sha = (value) => crypto.createHash('sha256').update(value).digest('hex');
const FAQ_HEADING = /<h2\b[^>]*>[\s\S]*?Perguntas [Ff]requentes[\s\S]*?<\/h2>/;
const types = (v) => { const o = []; const w = (n) => { if (Array.isArray(n)) return n.forEach(w); if (!n || typeof n !== 'object') return; if (Array.isArray(n['@type'])) o.push(...n['@type']); else if (n['@type']) o.push(n['@type']); w(n['@graph']); }; w(v); return o; };
const faqScripts = (html) => [...html.matchAll(/<script\b[^>]*type="application\/ld\+json"[^>]*>([\s\S]*?)<\/script>/g)].filter((m) => { try { return types(JSON.parse(m[1])).includes('FAQPage'); } catch { return false; } }).map((m) => m[0]);
function removeFaq(html, slug) {
  let output = html;
  for (const script of faqScripts(output)) output = output.replace(script, '');
  output = output.replace(new RegExp(`<section\\b[^>]*data-cnr-faqpage="${VERSION}"[^>]*>[\\s\\S]*?<\\/section>`, 'g'), '');
  if (slug === 'blog/esgoto-entupido-sinais' || slug === 'blog/infiltracao-parede-origem') return output.replace(/(<h2\b[^>]*>[\s\S]*?Perguntas [Ff]requentes[\s\S]*?<\/h2>)[\s\S]*?(<\/section>)/g, '$2');
  return output.replace(/<section\b[^>]*>[\s\S]*?<\/section>/g, (s) => FAQ_HEADING.test(s) ? '' : s);
}
const baseline = JSON.parse(fs.readFileSync(file, 'utf8'));
const updated = [];
for (const slug of Object.keys(baseline.skeletons)) {
  const next = sha(removeFaq(fs.readFileSync(`client/public/${slug}.html`, 'utf8'), slug));
  if (next !== baseline.skeletons[slug]) { updated.push(slug); baseline.skeletons[slug] = next; }
}
baseline.base = 'bd2600104c';
fs.writeFileSync(file, JSON.stringify(baseline, null, 2) + '\n');
console.log(JSON.stringify({ updated }));
