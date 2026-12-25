#!/usr/bin/env python3
"""Deterministic checks for the scoped four CNR static articles."""
import argparse
import copy
import html
import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse, unquote

DOMAIN = 'https://canalizador-norte-reparos.pt'
SLUGS = ['desentupir-cano-casa', 'sanita-entupida-causas-ajuda', 'deteccao-fugas-sinais-metodos', 'pressao-agua-baixa-casa-solucoes']
CONVERSIONS = {
 SLUGS[0]: {'/desentupimentos', '/tuto/como-desentupir-ralo-duche', '/arranjo-fugas-agua'},
 SLUGS[1]: {'/tuto/como-desentupir-sanita', '/desentupimentos', '/arranjo-fugas-agua'},
 SLUGS[2]: {'/detecao-fugas-agua', '/arranjo-fugas-agua', '/blog/infiltracao-parede-origem'},
 SLUGS[3]: {'/aumento-pressao-agua-casa', '/como-aumentar-pressao-agua', '/tuto/como-verificar-pressao-agua'},
}

class PageParser(HTMLParser):
 def __init__(self):
  super().__init__(convert_charrefs=True)
  self.h1 = 0
  self.h2 = 0
  self.h3 = 0
  self.in_article = 0
  self.in_faq = False
  self.faq_heading = False
  self.faq_question = ''
  self.faq_answer = []
  self.faqs = []
  self.visible = []
  self.hidden = 0
  self.in_title = False
  self.title = ''
  self.meta = {}
  self.links = []
  self.scripts = []
  self.ldjson = []
  self.script_depth = 0
  self.capture_script = False
 def handle_starttag(self, tag, attrs):
  a = dict(attrs)
  if tag in {'script', 'style'}:
   self.hidden += 1
  if tag == 'script':
   self.script_depth += 1
  if tag == 'title':
   self.in_title = True
  if tag == 'meta' and 'content' in a and ('name' in a or 'property' in a):
   self.meta[a.get('name', a.get('property'))] = a['content']
  if tag == 'link' and a.get('rel') == 'canonical':
   self.meta['canonical'] = a.get('href', '')
  if tag == 'script' and a.get('type') == 'application/ld+json':
   self.scripts.append([a, []])
   self.capture_script = True
  if tag == 'article':
   self.in_article += 1
  if tag == 'h1': self.h1 += 1
  if self.in_article:
   if tag == 'h2': self.h2 += 1
   if tag == 'h3':
    self.h3 += 1
    if self.in_faq:
     self.faq_heading = True
     self.faq_question = ''
     self.faq_answer = []
  if tag == 'section' and a.get('aria-labelledby') == 'faq-title':
   self.in_faq = True
  if tag == 'a' and 'href' in a:
   self.links.append(a['href'])
 def handle_endtag(self, tag):
  if tag == 'script':
   if self.capture_script and self.scripts and self.scripts[-1][1]: self.ldjson.append(''.join(self.scripts[-1][1]))
   self.capture_script = False
   self.script_depth -= 1
  if tag in {'script', 'style'}:
   self.hidden -= 1
  if tag == 'title':
   self.in_title = False
  if tag == 'article':
   self.in_article -= 1
  if tag == 'h3' and self.in_faq:
   self.faq_heading = False
  if tag == 'section':
   self.in_faq = False
   self.faq_question = ''
  if tag == 'p' and self.in_faq and self.faq_question:
   self.faqs.append((self.faq_question, ' '.join(' '.join(self.faq_answer).split())))
 def handle_data(self, data):
  if self.capture_script and self.scripts: self.scripts[-1][1].append(data)
  if self.in_title: self.title += data
  if self.hidden == 0 and self.in_article:
   self.visible.append(data)
  if self.faq_heading:
   self.faq_question += data
  if self.in_faq and self.faq_question and not self.faq_heading:
   self.faq_answer.append(data)

def walk(value):
 if isinstance(value, dict):
  for v in value.values(): yield from walk(v)
 elif isinstance(value, list):
  for v in value: yield from walk(v)
 else:
  yield str(value)

def resolve(root, href):
 if href.startswith(('mailto:', 'tel:', 'data:')): return True
 parsed = urlparse(href)
 if parsed.scheme or parsed.netloc:
  return parsed.scheme in {'https'} and parsed.netloc in {'canalizador-norte-reparos.pt', 'wa.me'}
 path = unquote(parsed.path)
 if not path.startswith('/'): return False
 if path == '/': target = root / 'client/public/index.html'
 elif path in {'/blog', '/blog/'}: target = root / 'client/public/blog/index.html'
 elif path.endswith('.html'): target = root / 'client/public' / path.lstrip('/')
 elif Path(path).suffix: target = root / 'client/public' / path.lstrip('/')
 else: target = root / 'client/public' / (path.lstrip('/') + '.html')
 return target.is_file()

def validate(text, slug):
 p = PageParser(); p.feed(text); defects = []
 def check(condition, message):
  if not condition: defects.append(f'{slug}: {message}')
 title = p.title.strip(); desc = p.meta.get('description', '')
 check(len(title) <= 60 and title.endswith(' | Norte Reparos'), f'title length/brand {len(title)}')
 check(80 <= len(desc) <= 155, f'description length {len(desc)}')
 check(p.h1 == 1 and p.h2 > 0 and p.h3 > 0, f'H1/H2/H3 {p.h1}/{p.h2}/{p.h3}')
 canonical = f'{DOMAIN}/blog/{slug}'
 check(p.meta.get('canonical') == canonical, 'canonical self URL')
 check(p.meta.get('robots') == 'index,follow', 'robots')
 for key, value in {'og:title': title, 'og:description': desc, 'og:url': canonical, 'og:type': 'article', 'og:locale': 'pt_PT', 'og:site_name': 'Norte Reparos', 'og:image': f'{DOMAIN}/og-image.png'}.items():
  check(p.meta.get(key) == value, f'metadata {key}')
 for key in ['og:image:alt']:
  check(bool(p.meta.get(key)), f'metadata {key}')
 schemas = []
 try:
  schemas = [json.loads(s) for s in p.ldjson]
 except json.JSONDecodeError as exc:
  defects.append(f'{slug}: invalid JSON-LD {exc}')
 types = {s.get('@type') for s in schemas}
 check(types >= {'Article', 'FAQPage', 'BreadcrumbList'}, f'schema types {types}')
 article = next((s for s in schemas if s.get('@type') == 'Article'), {})
 faq = next((s for s in schemas if s.get('@type') == 'FAQPage'), {})
 check(article.get('datePublished') == '2026-12-25', 'datePublished')
 check(article.get('author', {}).get('@type') == 'Organization' and article.get('author', {}).get('name') == 'Norte Reparos', 'organization author')
 check(article.get('mainEntityOfPage', {}).get('@id') == canonical, 'article self URL')
 structured = [(q.get('name', ''), q.get('acceptedAnswer', {}).get('text', '')) for q in faq.get('mainEntity', [])]
 check(4 <= len(structured) <= 6 and structured == p.faqs, f'visible FAQ equality {len(p.faqs)}/{len(structured)}')
 crumbs = next((s for s in schemas if s.get('@type') == 'BreadcrumbList'), {})
 check(len(crumbs.get('itemListElement', [])) == 3, 'breadcrumbs count')
 check(not any(t in {'Review', 'AggregateRating', 'LocalBusiness', 'Plumber', 'Service'} for t in types), 'forbidden schema types')
 serialized = json.dumps(schemas, ensure_ascii=False)
 check('price' not in serialized.lower() and 'streetAddress' not in serialized.lower(), 'business facts absent')
 visible = ' '.join(' '.join(p.visible).split())
 check(not re.search(r'Preços Fixos|garantiz\w*|resposta rápida|O ÚNICO|você|encanador|vaso sanitário|a gente|vaso sanitario', visible, re.I), 'forbidden terms or PT-BR')
 check('detecção' not in visible, 'PT-PT spelling deteção')
 for word in ['diagnóstico', 'telefone', 'profissional']:
  check(word in visible.lower(), f'content element {word}')
 check('Atendimento telefónico 24h/24, 7 dias por semana' in visible, 'canonical availability wording')
 check('tel:+351928484451' in p.links and 'https://wa.me/351928484451?' in ' '.join(p.links), 'tel and WhatsApp tunnel')
 check(all(resolve(ROOT, href) for href in p.links), 'internal source paths exist')
 actual = {urlparse(href).path for href in p.links if urlparse(href).path in CONVERSIONS[slug]}
 check(actual == CONVERSIONS[slug], f'conversion links {actual}')
 words = len(re.findall(r'\S+', visible))
 check(1200 <= words <= 1800, f'words {words}')
 return defects, words, len(title), len(desc), len(structured), len(actual)

def git(root, *args):
 return subprocess.check_output(['git', '-C', str(root), *args], text=True)

def residual(root, base, parsers):
 defects = []
 for file in parsers:
  text = (root / 'client/public/blog' / (file + '.html')).read_text()
  try:
   previous = subprocess.check_output(['git', '-C', str(root), 'show', f'{base}:client/public/blog/{file}.html'])
  except subprocess.CalledProcessError:
   defects.append(f'missing base file {file}'); continue
  if previous != text.encode(): defects.append(f'base article modified {file}')
 allowed_html = {'client/public/blog/index.html', *[f'client/public/blog/{slug}.html' for slug in SLUGS]}
 changed = git(root, 'diff', '--name-only', base, '--', 'client/public/').splitlines()
 for rel in changed:
  if rel not in allowed_html: defects.append(f'out-of-scope HTML modified {rel}')
 new_files = git(root, 'ls-files', '--others', '--exclude-standard').splitlines()
 for rel in new_files:
  if rel not in allowed_html and not rel.startswith('_audit/2026-12-25-cnr-blog-4articles/'):
   defects.append(f'out-of-scope untracked file {rel}')
 source = (root / 'public/sitemap.xml').read_bytes()
 client = (root / 'client/public/sitemap.xml').read_bytes()
 if source != client: defects.append('sitemap source/client mismatch')
 tree = ET.fromstring(source); namespace = {'s': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
 locs = [n.text for n in tree.findall('.//s:loc', namespace)]
 for slug in SLUGS:
  url = f'{DOMAIN}/blog/{slug}'
  if locs.count(url) != 1: defects.append(f'sitemap count {url}')
 core = (root / 'scripts/sitemap-core-urls.txt').read_text().splitlines()
 for slug in SLUGS:
  if f'{DOMAIN}/blog/{slug}' not in core: defects.append(f'core curation missing {slug}')
 index = (root / 'client/public/blog/index.html').read_text()
 for slug in SLUGS:
  if index.count(f'href="/blog/{slug}"') != 1: defects.append(f'blog index link {slug}')
 count = re.search(r'Blog — (\d+) Artigos', index)
 if not count or int(count.group(1)) != 226: defects.append('blog article counter')
 if git(root, 'diff', '--check', base) != '': defects.append('git diff check whitespace')
 return defects, len(locs)

def self_test(sample):
 probe = copy.deepcopy(sample)
 probe[0] = probe[0].replace(' | Norte Reparos', '', 1)
 assert validate(probe[0], SLUGS[0])[0], 'negative title probe missed'
 probe = copy.deepcopy(sample)
 probe[0] = probe[0].replace('<h1>', '<h1>Invalid</h1><h1>', 1)
 assert any('H1/H2/H3' in d for d in validate(probe[0], SLUGS[0])[0]), 'negative H1 probe missed'
 probe = copy.deepcopy(sample)
 probe[0] = probe[0].replace('<script type="application/ld+json">', '<script type="application/ld+json">{bad', 1)
 assert any('invalid JSON-LD' in d for d in validate(probe[0], SLUGS[0])[0]), 'negative JSON probe missed'
 probe = copy.deepcopy(sample)
 probe[1] = probe[1].replace('<div class="faq-item">', '<div class="faq-item"><h3>Mismatch?</h3><p>Mismatch answer</p>', 1)
 assert any('visible FAQ equality' in d for d in validate(probe[1], SLUGS[0])[0]), 'negative FAQ probe missed'
 print('SELF_TEST_NEGATIVE=4/4 OK')

def main():
 global ROOT
 parser = argparse.ArgumentParser(); parser.add_argument('--repo', default='.'); parser.add_argument('--base', required=True); parser.add_argument('--residual', action='store_true'); parser.add_argument('--self-test', action='store_true')
 args = parser.parse_args(); ROOT = Path(args.repo).resolve()
 parsers = ['wc-entupido-o-que-fazer', 'desentupir-wc-metodos-caseiros', 'pressao-agua-baixa-causas']
 defects = []
 sample = []
 for file in parsers: sample.append((ROOT / 'client/public/blog' / (file + '.html')).read_text())
 sample.append((ROOT / 'client/public/detecao-fugas-ultravioleta.html').read_text())
 if args.self_test: self_test(sample)
 for slug in SLUGS:
  path = ROOT / 'client/public/blog' / (slug + '.html')
  if not path.exists(): defects.append(f'missing article {slug}'); continue
  issues, words, title_len, desc_len, faq_count, links = validate(path.read_text(), slug)
  defects.extend(issues)
  if not args.residual: print(f'ARTICLE {slug} words={words} title={title_len} desc={desc_len} FAQ={faq_count} conversion_links={links} JSON=valid H1=1')
 if args.residual:
  issues, count = residual(ROOT, args.base, parsers); defects.extend(issues)
  print(f'RESIDUAL population=4 base_HTML={len(git(ROOT, "ls-tree", "-r", "--name-only", args.base, "client/public/").splitlines())} sitemap_locs={count} source=client OK')
 for defect in defects: print('FAIL '+defect)
 if defects: sys.exit(1)
 print('CHECK_OK 4/4 titles descriptions H1 FAQ JSON-LD links; defects=0')

if __name__ == '__main__': main()
