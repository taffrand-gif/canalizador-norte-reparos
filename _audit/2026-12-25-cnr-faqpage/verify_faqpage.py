#!/usr/bin/env python3
"""Audit déterministe CNR, lecture seule, local ou dist/public."""
import argparse
import hashlib
import html
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = Path('/Users/admin/norte-concurrents-2026-12-25/faqpage_gaps_20261225.json')


def types(data):
    result = set()
    stack = [data]
    while stack:
        item = stack.pop()
        if isinstance(item, dict):
            kind = item.get('@type')
            if isinstance(kind, str): result.add(kind)
            elif isinstance(kind, list): result.update(x for x in kind if isinstance(x, str))
            if isinstance(item.get('@graph'), list): stack.extend(item['@graph'])
        elif isinstance(item, list): stack.extend(item)
    return result


def schemas(text):
    result = []
    for match in re.finditer(r'<script\b[^>]*type="application/ld\+json"[^>]*>([\s\S]*?)</script>', text, re.I):
        result.append((match, json.loads(match[1])))
    return result


def faq(text):
    result = []
    for match, data in schemas(text):
        stack = [data]
        while stack:
            item = stack.pop()
            if isinstance(item, dict):
                if item.get('@type') == 'FAQPage': result.append((match, item))
                if isinstance(item.get('@graph'), list): stack.extend(item['@graph'])
            elif isinstance(item, list): stack.extend(item)
    return result


def h2_faq(text):
    return re.compile(r'<h2\b[^>]*>[\s\S]*?Perguntas [Ff]requentes[\s\S]*?</h2>', re.I).search(text)


def canonical(text, slug=''):
    for match, _ in faq(text): text = text.replace(match[0], '')
    if slug in {'blog/esgoto-entupido-sinais', 'blog/infiltracao-parede-origem'}:
        text = re.sub(r'<section\b[^>]*data-cnr-faqpage="20261225"[^>]*>[\s\S]*?</section>', '', text)
        return re.sub(r'(<h2\b[^>]*>[\s\S]*?Perguntas [Ff]requentes[\s\S]*?</h2>)[\s\S]*?(</section>)', r'\2', text, flags=re.I)
    return re.sub(r'<section\b[^>]*>[\s\S]*?Perguntas [Ff]requentes[\s\S]*?</section>', '', text, flags=re.I)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--public-root', default='client/public')
    parser.add_argument('--source-only', action='store_true')
    args = parser.parse_args()
    public = ROOT / args.public_root
    catalog = json.loads((ROOT / 'data/cnr-faqpage-20261225.json').read_text())
    urls = json.loads(SOURCE.read_text())['CNR']
    core = (ROOT / 'scripts/sitemap-core-urls.txt').read_text().splitlines()
    results = []
    for url in urls:
        slug = url.split('pt/', 1)[1]
        file = public / (slug + '.html')
        text = file.read_text()
        baseline_file = ROOT / 'client/public' / (slug + '.html')
        baseline = subprocess.check_output(['git', 'show', 'origin/main:' + str(baseline_file.relative_to(ROOT))], cwd=ROOT, text=True)
        assert canonical(text, slug) == canonical(baseline, slug), f'Dérive hors FAQ : {slug}'
        assert 'noindex' not in '\n'.join(re.findall(r'<meta\b[^>]*name="robots"[^>]*>', text, re.I)).lower()
        assert re.search(r'<meta\b[^>]*content="[^"]*index', text, re.I), f'Non indexable : {slug}'
        assert url in core, f'Absent whitelist core : {slug}'
        entries = faq(text)
        assert len(entries) == 1, f'FAQPage attendu unique : {slug}'
        actual = [{'question': x['name'], 'answer': x['acceptedAnswer']['text']} for x in entries[0][1]['mainEntity']]
        expected = catalog['pages'][slug]['faqs']
        assert actual == expected, f'JSON-LD catalogue divergent : {slug}'
        assert 4 <= len(actual) <= 6
        marked = re.findall(r'<section\b[^>]*data-cnr-faqpage="20261225"[^>]*>[\s\S]*?</section>', text)
        assert len(marked) == 1, f'FAQ visible attendue unique : {slug}'
        visible = [{'question': html.unescape(q), 'answer': html.unescape(a)} for q, a in re.findall(r'<details><summary>([\s\S]*?)</summary><p>([\s\S]*?)</p></details>', marked[0])]
        assert visible == actual, f'FAQ visible divergente : {slug}'
        words = [len(x['answer'].split()) for x in actual]
        assert all(40 <= n <= 80 for n in words), f'Longueur Q/R : {slug}'
        for entry in actual:
            for value in entry.values():
                assert not re.search(r'[\U00010000-\U0010ffff\u2600-\u27bf]', value), f'Emoji : {slug}'
                assert not re.search(r'garantiz|resposta\s+rápida|O\s+ÚNICO|Preços\s+Fixos', value, re.I), f'Formulation interdite : {slug}'
                assert not re.search(r'\b(deslocamento|registro|celular|engates|plugue)\b', value, re.I), f'PT-BR : {slug}'
        nonfaq = [data for _, data in schemas(text) if 'FAQPage' not in types(data)]
        original_nonfaq = [data for _, data in schemas(baseline) if 'FAQPage' not in types(data)]
        assert sorted(json.dumps(data, ensure_ascii=False, sort_keys=True) for data in nonfaq) == sorted(json.dumps(data, ensure_ascii=False, sort_keys=True) for data in original_nonfaq), f'JSON-LD hors FAQ modifié : {slug}'
        script_match = entries[0][0]
        assert script_match.start() < text.index('</head>'), f'FAQPage hors head : {slug}'
        results.append({'url': url, 'file': str(file.relative_to(ROOT)), 'faq_jsonld': 1, 'faq_visible': 1, 'questions': len(actual), 'min_words': min(words), 'max_words': max(words), 'jsonld_existing': len(nonfaq), 'outside_faq': 'IDENTIQUE_HEAD', 'sha256': hashlib.sha256(file.read_bytes()).hexdigest()})
    assert len(results) == 12
    print(json.dumps({'public_root': args.public_root, 'targets': len(results), 'missing': 0, 'valid': len(results), 'answers': sum(r['questions'] for r in results), 'checks': 'JSON_VALIDE/Q_R_IDENTIQUES/HORS_FAQ_IDENTIQUE/INDEXABLE', 'results': results}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
