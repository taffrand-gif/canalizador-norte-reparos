#!/usr/bin/env python3
"""Lot CTR 2027-01-01 — canalizador-norte-reparos : title + description + miroirs og/twitter (head seul).

Source : GSC 28 j, API URL Inspection (pages indexées), requêtes par page.
GO Filipe 2027-01-01 14:01 UTC : « fais les deux s'il te plaît ». GATES : GATES-ctr-20270101.md.
Usage : python3 scripts/apply_ctr_20270101.py [--apply]   (défaut : --check, exit 2 si erreur)
NEW = {chemin relatif au dépôt : (title | None, description | None)} ; None = champ inchangé.
"""
import html
import re
import sys
from pathlib import Path

MODE_APPLY = "--apply" in sys.argv
ROOT = Path(__file__).resolve().parent.parent
NEW = {'client/public/blog/esquentador-nao-aquece.html': ['Esquentador Não Aquece Bem a Água? 7 Causas | Norte Reparos', 'Esquentador não aquece ou aquece pouco? Piloto, bateria, membrana de água ou calcário: as 7 causas e como resolver, passo a passo.'], 'client/public/blog/instalacao-esquentador-passo-passo.html': ['Como Instalar Esquentador: Guia Passo a Passo', 'Esquentador ventilado ou estanque: os 6 passos da instalação, ligações de água e gás, cuidados de segurança e orçamento por escrito.'], 'client/public/blog/esquentador-apaga-sozinho.html': ['Esquentador Acende mas Apaga? 8 Causas | Norte Reparos', 'Esquentador acende mas apaga logo? Veja as 8 causas mais comuns, o que testar em casa e quando é preciso chamar um canalizador.'], 'client/public/blog/como-instalar-valvula-seguranca.html': ['Válvula de Segurança do Termoacumulador: Como Instalar', 'Válvula de segurança do termoacumulador: onde colocar, como instalar ou trocar, sinais de avaria e quando é preciso um canalizador.'], 'client/public/blog/como-instalar-termoacumulador.html': ['Como Instalar Termoacumulador: Guia Completo', 'Instalação de termoacumulador: onde instalar, como fixar na parede, ligações de água e cuidados elétricos. Guia passo a passo.'], 'client/public/blog/pressao-agua-baixa-causas.html': ['Pressão da Água Baixa em Casa: 7 Causas e Soluções', 'Torneira ou chuveiro com pouca pressão? Veja as 7 causas mais comuns, como aumentar a pressão e quando chamar um canalizador.'], 'client/public/blog/como-fechar-agua-casa.html': ['Como Fechar a Água em Casa: Registro e Contador', 'Onde fica o registro da água e como fechar a água em casa, no contador ou na torneira de corte. Passo a passo para fugas e reparações.'], 'client/public/blog/como-instalar-redutor-pressao.html': ['Como Instalar Redutor de Pressão de Água', 'Redutor de pressão na entrada ou na torneira: como instalar, onde colocar e como ajustar para ter a pressão certa em casa.'], 'client/public/blog/como-desentupir-sifao.html': ['Como Desentupir Sifão e Lavatório: Passo a Passo', 'Lavatório, bidé ou ralo de chão entupido? Veja como desentupir o sifão em casa, passo a passo e com segurança.'], 'client/public/blog/esquentador-nao-acende-o-que-fazer.html': ['Esquentador Não Acende? O Que Fazer Antes de Chamar', 'Esquentador não acende? Verificações simples antes de chamar um técnico: gás, bateria, torneira da água e o que observar no aparelho.'], 'client/public/blog/como-instalar-bide.html': ['Como Instalar Bidé: Ligações de Água e Esgoto', 'Instalação de bidé: preparação, ligações de água quente e fria, sifão, fixação e testes. Guia passo a passo com cuidados de segurança.'], 'client/public/blog/sistema-rega-automatica-jardim.html': ['Sistema de Rega Automática para Jardim: Guia', 'Como funciona um sistema de rega automática para jardim, que tipos existem e o que considerar antes de instalar. Guia prático.'], 'client/public/blog/quanto-custa-desentupimento.html': ['Quanto Custa Desentupimento? Preços por Tipo de Serviço', 'Quanto custa desentupir uma sanita, um cano ou um ralo? Veja os valores por tipo de serviço e como pedir orçamento por escrito.'], 'client/public/blog/agua-calcario-solucoes.html': ['Água com Calcário em Casa: 7 Soluções Eficazes', 'Água com calcário ou muito cálcio? Veja 7 soluções, caseiras e definitivas, para tirar o calcário da água em casa.'], 'client/public/blog/como-reparar-autoclismo.html': ['Autoclismo Não Funciona? Como Arranjar em 5 Passos', 'Autoclismo que não pára, não enche ou não descarrega? Veja os 5 passos para arranjar, mesmo nos autoclismos embutidos.'], 'client/public/blog/fuga-agua-casa-o-que-fazer.html': ['Fuga de Água em Casa? O Que Fazer e Quem Paga', 'Descobriu uma fuga de água? Fechar a água, proteger os móveis e detetar a origem. Veja também quem paga a fuga antes do contador.'], 'client/public/melhores-esquentadores-gas.html': ['Melhores Esquentadores a Gás: Como Escolher', 'Como escolher um esquentador a gás: potência, caudal, tipo ventilado ou estanque e o que verificar antes de comprar.'], 'client/public/blog/cano-entupido-gordura-solucoes.html': ['Cano Entupido com Gordura: 4 Soluções Eficazes', 'Canos da cozinha entupidos com gordura? Veja os produtos e métodos para desentupir e como evitar que a caixa de gordura volte a entupir.'], 'client/public/blog/como-instalar-aquecimento-central.html': ['Como Instalar Aquecimento Central: Radiadores e Ligações', 'Instalação de aquecimento central: ligação de radiadores, tubagem, purga e cuidados antes da primeira utilização. Guia prático.'], 'client/public/blog/canalizacao-piscina-guia.html': [None, None]}
FORBID = ['\\bLigue\\b', '\\b932\\b', '\\b928\\b', '€', '\\d+\\s?%', 'você|tremula|cadê|banheiro|celular', 'resposta rápida|prioritária', 'garantia', 'fossa|wallbox|solar|Ridgid|FLIR|Fluke|ROLeak', '\\b20\\d\\d\\b', 'urgente|imediato|imediatamente|rápido|rápida', '24 ?h', 'Trás-os-Montes', 'DGEG|TRIESP']
META_KEYS = ("description", "og:title", "og:description", "twitter:title", "twitter:description")
T_MIN, T_MAX, D_MIN, D_MAX = 25, 60, 110, 155


def attr(tag, name):
    m = re.search(r'\b%s="([^"]*)"' % re.escape(name), tag)
    return html.unescape(m.group(1)) if m else None


def split_head(s):
    i = s.find("</head>")
    return (s[:i], s[i:]) if i > 0 else (None, None)


def patch(s, T, D):
    """Retourne (nouveau, erreurs, n_tags_modifiés)."""
    errs, n = [], 0
    head, rest = split_head(s)
    if head is None:
        return s, ["pas de </head>"], 0
    if head.count("<title>") != 1:
        return s, ["<title> count %d" % head.count("<title>")], 0
    if T is not None:
        head = re.sub(r"<title>.*?</title>", "<title>%s</title>" % html.escape(T, quote=False), head, count=1, flags=re.S)
        n += 1
    if D is not None:
        tags = re.findall(r"<meta\b[^>]*>", head)
        hit = 0
        for tag in tags:
            k = attr(tag, "name") or attr(tag, "property")
            if k in META_KEYS and (k == "description" or k.endswith("description")):
                if attr(tag, "content") is None:
                    errs.append("meta %s sans content" % k)
                    continue
                head = head.replace(tag, re.sub(r'\bcontent="[^"]*"', 'content="%s"' % html.escape(D, quote=True), tag, count=1), 1)
                hit += 1
        if hit == 0:
            head = re.sub(r"(</title>\s*)", r'\1<meta name="description" content="%s">\n  ' % html.escape(D, quote=True), head, count=1)
        n += hit
    if T is not None:
        for tag in re.findall(r"<meta\b[^>]*>", head):
            k = attr(tag, "name") or attr(tag, "property")
            if k in ("og:title", "twitter:title") and attr(tag, "content") is not None:
                head = head.replace(tag, re.sub(r'\bcontent="[^"]*"', 'content="%s"' % html.escape(T, quote=True), tag, count=1), 1)
                n += 1
    return head + rest, errs, n


def fingerprints(s):
    h1 = re.findall(r"<h1[^>]*>(.*?)</h1>", s, re.S)
    canon = re.findall(r'<link[^>]*rel="canonical"[^>]*>', s)
    ld = s.count("application/ld+json")
    ctas = len(re.findall(r'href="(?:tel:|https://wa\.me/)', s))
    return (h1, canon, ld, ctas)


errors, changed, rows = [], 0, []
seen_desc = {}
for rel, (T, Dc) in NEW.items():
    p = ROOT / rel
    if not p.is_file():
        errors.append("%s : fichier absent" % rel)
        continue
    old = p.read_text(encoding="utf-8")
    head, _ = split_head(old)
    cur_t = html.unescape(re.search(r"<title>(.*?)</title>", head, re.S).group(1))
    m = [t for t in re.findall(r"<meta\b[^>]*>", head) if (attr(t, "name") or attr(t, "property")) == "description"]
    cur_d = attr(m[0], "content") if m else None
    eff_d = Dc if Dc is not None else cur_d
    for label, txt in (("title", T), ("desc", Dc)):
        if txt is None:
            continue
        if label == "title" and not (T_MIN <= len(txt) <= T_MAX):
            errors.append("%s : title %d car." % (rel, len(txt)))
        if label == "desc" and not (D_MIN <= len(txt) <= D_MAX):
            errors.append("%s : desc %d car." % (rel, len(txt)))
        for f in FORBID:
            if re.search(f, txt, re.I):
                errors.append("%s : %s interdit « %s »" % (rel, label, f))
    if eff_d:
        seen_desc.setdefault(eff_d, []).append(rel)
    new, errs, n = patch(old, T, Dc)
    errors += ["%s : %s" % (rel, e) for e in errs]
    if fingerprints(new) != fingerprints(old):
        errors.append("%s : invariant touché (H1/canonical/JSON-LD/tel/WhatsApp)" % rel)
    if n == 0 and new == old:
        rows.append((rel, "inchangé", 0))
        continue
    if new != old:
        changed += 1
        rows.append((rel, "MODIFIE" if MODE_APPLY else "à modifier", n))
        if MODE_APPLY:
            p.write_text(new, encoding="utf-8")
for d, rels in seen_desc.items():
    if len(rels) > 1:
        errors.append("desc dupliquée : %s" % ", ".join(rels))
print("%s : %d page(s), %d changée(s), %d erreur(s)" % ("APPLY" if MODE_APPLY else "CHECK", len(NEW), changed, len(errors)))
for r in rows:
    print("  %-11s %-62s tags=%d" % (r[1], r[0], r[2]))
for e in errors:
    print("  ERREUR", e)
sys.exit(2 if errors else 0)
