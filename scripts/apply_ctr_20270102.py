#!/usr/bin/env python3
"""Générateur idempotent CTR CNR du 2027-01-02, limité au head.

Usage : python3 scripts/apply_ctr_20270102.py [--check|--apply]
Sans argument : dry-run. --check : contrôle cible après application.
Source : requêtes exactes du GSC 28 j fournies au lot ; faits métier centralisés.
Arbitrage : HTML statique de publicDir, aucun générateur complet pour ces slugs ;
ce script est leur générateur de métadonnées, pas une réécriture de contenu.
"""
import ast
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODE_APPLY = "--apply" in sys.argv
ONLY = [arg.split('=', 1)[1] for arg in sys.argv if arg.startswith('--only=')]
if any(arg not in ('--apply', '--check') and not arg.startswith('--only=') for arg in sys.argv[1:]) or len(ONLY) > 1:
    raise SystemExit('Usage : python3 scripts/apply_ctr_20270102.py [--check|--apply] [--only=SLUG]')
# chemin : (title, description, requête exacte au début)
NEW = {
    'client/public/blog/sistema-rega-automatica-jardim.html': [
        'Sistema de rega de jardim: como escolher e instalar',
        'Sistema de rega de jardim: veja tipos, programação, aspersores e gotejamento, e o que preparar antes de instalar. Guia prático.',
        'sistema de rega de jardim',
    ],
    'client/public/blog/quanto-custa-desentupimento.html': [
        'Tabela de preço para desentupimento: o que inclui',
        'Tabela de preço para desentupimento: consulte deslocação, mão de obra, IVA e orçamento por escrito antes de qualquer intervenção.',
        'tabela de preço para desentupimento',
    ],
    'client/public/blog/cobertura-piscina-vantagens.html': [
        'Tipos de coberturas para piscinas: guia prático',
        'Tipos de coberturas para piscinas: compare tela, painéis e opções automáticas, com vantagens e cuidados para escolher a cobertura adequada.',
        'tipos de coberturas para piscinas',
    ],
    'client/public/blog/reaproveitamento-agua-chuva-casa.html': [
        'Aproveitamento de água da chuva: como instalar',
        'Aproveitamento de água da chuva: entenda recolha, armazenamento, filtragem e os cuidados necessários para a instalação em casa.',
        'aproveitamento de água da chuva',
    ],
    'client/public/blog/como-desentupir-sifao.html': [
        'Como desentupir o lavatório da casa de banho: guia prático',
        'Como desentupir o sifão: coloque um balde, retire o depósito com segurança e desobstrua o tubo. Passo a passo para lavatório e ralo de chão.',
        'como desentupir o lavatório da casa de banho',
    ],
    'client/public/blog/cano-entupido-gordura-solucoes.html': [
        'Produtos para desentupir canos com gordura: guia prático',
        'Produtos para desentupir canos com gordura: compare opções, cumpra as instruções e proteja o sifão. Veja quando a obstrução exige um canalizador.',
        'produtos para desentupir canos com gordura',
    ],
    'client/public/blog/pressao-agua-baixa-causas.html': [
        'Pressão da água demasiado baixa: causas e soluções',
        'Pressão da água demasiado baixa? Compare as causas e os passos de diagnóstico para torneira e chuveiro, e saiba quando chamar um canalizador.',
        'pressão da água demasiado baixa',
    ],
    'client/public/blog/como-trocar-resistencia-termoacumulador.html': [
        'Substituir resistência termoacumulador: passos e cuidados',
        'Substituir resistência termoacumulador: corte a alimentação, esvazie o depósito e siga os passos de substituição. Veja também os cuidados elétricos.',
        'substituir resistência termoacumulador',
    ],
    'client/public/blog/como-instalar-redutor-pressao.html': [
        'Como instalar redutor de pressão de água: guia prático',
        'Como instalar redutor de pressão de água: saiba onde colocar, como ajustar e os cuidados para proteger a torneira e a instalação.',
        'como instalar redutor de pressão de água',
    ],
    'client/public/blog/como-detectar-fuga-escondida.html': [
        'Deteção de fugas de água: como localizar a origem',
        'Deteção de fugas de água: saiba que sinais observar e como identificar a origem da fuga antes de decidir a intervenção adequada.',
        'deteção de fugas de água',
    ],
    'client/public/blog/fuga-agua-casa-o-que-fazer.html': [
        'Fuga de água em casa: o que fazer e quem paga',
        'Fuga de água em casa: corte a água, proteja os móveis e identifique a origem. Saiba também quem paga uma fuga antes do contador.',
        'fuga de água',
    ],
    'client/public/blog/como-instalar-valvula-seguranca.html': [
        'Montagem válvula segurança termoacumulador: como fazer',
        'Montagem válvula segurança termoacumulador: veja onde colocar, como instalar ou trocar e quando chamar um canalizador. Guia com cuidados de segurança.',
        'montagem válvula segurança termoacumulador',
    ],
}
WITNESS = 'client/public/blog/instalacao-esquentador-passo-passo.html'
META_KEYS = ('description', 'og:title', 'og:description', 'twitter:title', 'twitter:description')
ATTR_TOKEN = r'(?:[^>"\']|"[^"]*"|\'[^\']*\')*'
META_RE = re.compile(r'<meta\b' + ATTR_TOKEN + '>', re.I)
TAG_RE = re.compile(r'<title\b[^>]*>[\s\S]*?</title>|<meta\b' + ATTR_TOKEN + '>', re.I)
FORBID = (
    r'€|\d|%|\bLigue\b|\b928\b|\b932\b',
    r'você|tremula|cadê|banheiro|celular|registro|plugue|engates|deslocamento',
    r'garantia|fossa|wallbox|solar|Ridgid|FLIR|Fluke|ROLeak|DGEG|TRIESP|\b(?:Ficha|Termo)\b',
    r'urgente|imediato|imediatamente|rápido|rápida|resposta rápida|resposta prioritária',
    r'Trás-os-Montes|instalação de piscina|sistema de arrosagem',
)


def attr(tag, key):
    match = re.search(r'(?:^|\s)%s\s*=\s*"([^"]*)"' % re.escape(key), tag)
    return html.unescape(match.group(1)) if match else None


def key(tag):
    return attr(tag, 'name') or attr(tag, 'property')


def split_html(text):
    marker = text.rfind('</head>')
    if marker < 0:
        raise ValueError('head absent')
    return text[:marker], text[marker:]


def metadata(text):
    head, _ = split_html(text)
    titles = re.findall(r'<title>([\s\S]*?)</title>', head)
    if len(titles) != 1:
        raise ValueError('title attendu unique : %d' % len(titles))
    values = {'title': html.unescape(titles[0]), 'description': None}
    counts = {}
    for tag in META_RE.findall(head):
        k = key(tag)
        counts[k] = counts.get(k, 0) + 1
        if k in META_KEYS:
            if attr(tag, 'content') is None:
                raise ValueError('meta sans content : %s' % k)
            values[k] = attr(tag, 'content')
    if counts.get('description') != 1:
        raise ValueError('description attendue unique : %s' % counts.get('description'))
    for k in META_KEYS[1:]:
        if counts.get(k, 0) > 1:
            raise ValueError('meta dupliquée : %s' % k)
        values.setdefault(k, None)
    return values


def strip_metadata_tag(match):
    tag = match.group(0)
    if tag.lower().startswith('<title'):
        return ''
    if key(tag) in META_KEYS:
        return ''
    return tag


def invariants(text):
    head, body = split_html(text)
    skeleton = TAG_RE.sub(strip_metadata_tag, head)
    h1 = re.findall(r'<h1\b[^>]*>[\s\S]*?</h1>', body)
    canonical = re.findall(r'<link\b[^>]*rel="canonical"[^>]*>', head)
    robots = [tag for tag in META_RE.findall(head) if key(tag) == 'robots']
    schemas = re.findall(r'<script\b[^>]*type="application/ld\+json"[^>]*>[\s\S]*?</script>', head)
    ctas = re.findall(r'href="(?:tel:|https://wa\.me/)', body)
    return skeleton, body, h1, canonical, robots, schemas, ctas


def patch(text, title, description):
    head, body = split_html(text)
    replacements = {}
    for tag in TAG_RE.findall(head):
        k = 'title' if tag.lower().startswith('<title') else key(tag)
        if k == 'title' or k in META_KEYS:
            if k in replacements:
                raise ValueError('balise dupliquée : %s' % k)
            content = description if k == 'description' or k.endswith('description') else title
            if tag.lower().startswith('<title'):
                replacements[tag] = '<title>%s</title>' % html.escape(content, quote=False)
            else:
                replacements[tag] = re.sub(r'\bcontent="[^"]*"', lambda _: 'content="%s"' % html.escape(content, quote=True), tag, count=1)
    for old, new in replacements.items():
        head = head.replace(old, new, 1)
    return head + body, len(replacements)


def legacy_manifest():
    path = ROOT / 'scripts/apply_ctr_20270101.py'
    tree = ast.parse(path.read_text(encoding='utf-8'))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(target, ast.Name) and target.id == 'NEW' for target in node.targets):
            manifest = ast.literal_eval(node.value)
            if sum(value != [None, None] for value in manifest.values()) != 19:
                raise ValueError('population manifest précédent != 19')
            return manifest
    raise ValueError('manifest précédent absent')


def validate_page(rel, values, title, description, prefix):
    errors = []
    if len(title) > 60 or not title.strip() or '\n' in title:
        errors.append('title hors 1–60 : %d' % len(title))
    if not 120 <= len(description) <= 155 or '\n' in description:
        errors.append('description hors 120–155 : %d' % len(description))
    if not title.casefold().startswith(prefix.casefold()):
        errors.append('title ne commence pas par la requête : %s' % prefix)
    for text in (title, description):
        for pattern in FORBID:
            if re.search(pattern, text, re.I):
                errors.append('formulation interdite : %s' % pattern)
    actual = {k: value for k, value in values.items() if value is not None}
    expected = {k: title if k == 'title' or k.endswith('title') else description for k in actual}
    if actual != expected:
        errors.append('métadonnées cibles incomplètes ou divergentes')
    return [rel + ' : ' + error for error in errors]


def run():
    legacy = legacy_manifest()
    errors = []
    if ONLY and 'client/public/blog/' + ONLY[0] + '.html' not in NEW:
        raise ValueError('slug --only hors population : %s' % ONLY[0])
    if len(NEW) != 12 or WITNESS in NEW:
        errors.append('population CTR attendue : 12 pages, témoin exclu')
    if len({row[1] for row in NEW.values()}) != len(NEW):
        errors.append('descriptions cibles dupliquées')
    for rel, (title, description) in legacy.items():
        if rel in NEW or title is None:
            continue
        path = ROOT / rel
        try:
            values = metadata(path.read_text(encoding='utf-8'))
        except ValueError as exc:
            errors.append('%s : %s' % (rel, exc))
            continue
        if values['title'] != title or values['description'] != description:
            errors.append('%s : témoin du lot CTR précédent modifié' % rel)
    changed = 0
    tag_changes = 0
    for rel, (title, description, prefix) in NEW.items():
        if ONLY and rel != 'client/public/blog/' + ONLY[0] + '.html':
            continue
        path = ROOT / rel
        before = path.read_text(encoding='utf-8')
        old_meta = metadata(before)
        after, n = patch(before, title, description)
        new_meta = metadata(after)
        errors.extend(validate_page(rel, new_meta, title, description, prefix))
        if invariants(before) != invariants(after):
            errors.append(rel + ' : invariant H1/head/JSON-LD/tel/WhatsApp/corps modifié')
        expected_n = 1 + sum(old_meta.get(k) is not None for k in META_KEYS)
        if n != expected_n:
            errors.append(rel + ' : %d balises modifiées, attendu %d' % (n, expected_n))
        tag_changes += n
        if after != before:
            changed += 1
            if MODE_APPLY:
                path.write_text(after, encoding='utf-8')
            print('  MODIFIE %-61s balises=%d' % (rel, n))
        else:
            print('  INCHANGE %-59s balises=0' % rel)
    print('CTR 20270102 : 12 pages, %d changée(s), %d balises, %d erreur(s), apply=%s' % (changed, tag_changes, len(errors), MODE_APPLY))
    for error in errors:
        print('  ERREUR ' + error)
    return 1 if errors else 0


if __name__ == '__main__':
    try:
        sys.exit(run())
    except (OSError, ValueError, SyntaxError) as exc:
        print('BLOCKED : ' + str(exc))
        sys.exit(2)
