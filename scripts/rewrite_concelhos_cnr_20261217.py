#!/usr/bin/env python3
"""Lot concelhos CNR (2026-12-17): rewrite the indexable concelhos/<slug> hubs on the ENR seat model (#808).

GO Filipe 2026-12-17 (« go fais pareil sur canalizador-norte-reparos »). Freguesias come from
data/freguesias.json (official list used by generate-cnr-pages.py); a freguesia is linked only when
its generated page exists. Prices come from _governance/20-BUSINESS-FACTS.json (pricing). No delay,
no free offer, no base, no distance. The « Concelhos relacionados » block, the link to the city page,
the RGPD banner and everything after them stay untouched. Idempotent: the body sits between cidade
markers and is rebuilt on every run.
"""
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
START, END = "<!-- cidade:start -->", "<!-- cidade:end -->"
LD_START, LD_END = "<!-- cidade-ld:start -->", "<!-- cidade-ld:end -->"
SITE = "https://canalizador-norte-reparos.pt"
TEL = "+351928484451"
OR = "#0a4d68"
# Mondim de Basto (129 km, manual-review band) is left out.
SKIP = {"mondim-de-basto"}
# Hubs whose legacy copy stated the RC insurance: keep it visible (never in JSON-LD, governance).
RC_SLUGS = {"vinhais"}
RC = "<p>Seguro de responsabilidade civil profissional até 50.000 €.</p>\n"

PRECO = ("70 €/hora + 30 € de deslocação em dias úteis (9h–18h); "
         "100 €/hora + 50 € de deslocação à noite, aos fins de semana e feriados (valores com IVA)")
ORC = "orçamento por escrito antes de qualquer intervenção, sem surpresas na fatura"
DISP = "A disponibilidade é confirmada conforme a localização e a situação operacional."

SERV = [
    ("/desentupimento", "Desentupimento",
     "Sanitas, lava-loiças, ralos e esgotos entupidos: desobstrução conforme o diagnóstico."),
    ("/deteccao-fugas", "Deteção de fugas",
     "Fuga de água escondida, humidade ou contador que não para: localizamos antes de abrir."),
    ("/instalacao-esquentadores", "Esquentadores e termoacumuladores",
     "Substituição e instalação de aparelhos elétricos e a gás, com a habilitação necessária."),
    ("/remodelacao-casa-de-banho", "Remodelação de casa de banho",
     "Nova canalização, base de duche, sanita, lavatório e torneiras, com orçamento por escrito."),
    ("/instalacao-sanitaria", "Instalação sanitária",
     "Instalação de loiças sanitárias, torneiras e ligações de água e esgoto."),
    ("/instalacao-caldeiras", "Caldeiras e aquecimento",
     "Instalação e manutenção de caldeiras e circuitos de aquecimento central."),
]

CARD = "background:#fff;padding:18px;border-radius:8px;border:1px solid #e5e7eb"
LINK = f"color:{OR};font-weight:bold;text-decoration:none"
SEC = "max-width:920px;margin:30px auto;padding:0 20px"
BTN = ("display:inline-block;padding:14px 26px;border-radius:50px;font-size:17px;"
       "font-weight:bold;text-decoration:none;margin:8px;color:#fff;white-space:nowrap")


def load():
    co = {c["slug"]: c for c in json.loads((ROOT / "data/concelhos.json").read_text(encoding="utf-8"))}
    fr = json.loads((ROOT / "data/freguesias.json").read_text(encoding="utf-8"))
    pub = ROOT / "client/public"
    data = {}
    for p in sorted((pub / "concelhos").glob("*.html")):
        slug = p.stem
        if slug in SKIP or slug not in co:
            continue
        freg = [(f"/canalizador-{f['slug']}" if (pub / f"canalizador-{f['slug']}.html").exists() else None, f["name"])
                for f in fr if f["concelho_slug"] == slug]
        data[slug] = {"name": co[slug]["name"], "slug": slug, "freg": freg}
    return data


def faq(c):
    n = c["name"]
    names = [x[1] for x in c["freg"] if x[1] != n][:6]
    lst = f"{', '.join(names[:-1])} ou {names[-1]}" if len(names) > 1 else (names[0] if names else n)
    return [
        (f"Quanto custa um canalizador em {n}?",
         f"Aplicamos a mesma grelha em toda a região: {PRECO}. Cada hora iniciada é devida e o material "
         "é orçamentado à parte. Fazemos sempre " + ORC + "."),
        (f"Trabalham em todas as freguesias do concelho de {n}?",
         f"Sim. Intervimos na sede do concelho e nas freguesias, como {lst}, com a mesma tarifa de deslocação. "
         + DISP),
        ("Atendem à noite e ao fim de semana?",
         "Sim. O atendimento telefónico funciona 24h/24, 7 dias por semana. À noite, aos fins de semana "
         "e feriados aplica-se 100 €/hora + 50 € de deslocação."),
        ("Posso enviar fotos antes de marcar?",
         "Sim. Pelo WhatsApp (928 484 451) pode enviar fotos da fuga, do entupimento ou do equipamento. "
         "Quando as fotos o permitem, damos uma estimativa indicativa; o valor final segue o orçamento por escrito."),
        ("Que garantia e documentos recebo?",
         "Os equipamentos e peças têm a garantia do fabricante. A fatura é emitida com NIF."),
    ]


def body(c):
    n = c["name"]
    wa = "https://wa.me/351928484451?text=" + quote(f"Olá, preciso de um canalizador em {n}.", safe="")
    btns = (f'<a href="tel:{TEL}" style="{BTN};background:{OR}">📞 Ligar 928 484 451</a>\n'
            f'<a href="{wa}" style="{BTN};background:#25D366">💬 Enviar fotos por WhatsApp</a>')
    cards = "\n".join(
        f'<div style="{CARD}"><h3 style="margin:0 0 8px"><a href="{h}" style="{LINK}">{t}</a></h3>'
        f'<p style="margin:0;line-height:1.55">{d}</p></div>' for h, t, d in SERV)
    freg = " · ".join(
        f'<a href="{h}" style="color:{OR};text-decoration:none">{x}</a>' if h else x for h, x in c["freg"])
    faqs = "\n".join(
        f'<details style="margin:10px 0;padding:15px;border:1px solid #ddd;border-radius:8px;background:#fafafa">'
        f'<summary style="font-weight:bold;cursor:pointer;color:{OR}">{q}</summary>'
        f'<p style="margin-top:10px;line-height:1.6">{a}</p></details>' for q, a in faq(c))
    return f"""{START}
<div style="background:{OR};color:#fff;padding:12px 20px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px">
<a href="/" style="color:#fff;font-weight:bold;text-decoration:none">💧 Norte Reparos — Canalizador</a>
<a href="tel:{TEL}" style="color:#fff;font-weight:bold;text-decoration:none">📞 928 484 451</a>
</div>
<nav aria-label="Breadcrumb" style="max-width:920px;margin:12px auto 0;padding:0 20px;font-size:.85rem;color:#666"><a href="/" style="color:#666">Início</a> › <a href="/zona-intervencao" style="color:#666">Zona de intervenção</a> › Canalizador em {n}</nav>
<header style="max-width:920px;margin:0 auto;padding:10px 20px 0">
<h1 style="margin:10px 0 6px">Canalizador em {n}</h1>
<p style="margin:0;font-size:1.05rem">Fugas, entupimentos, esquentadores, instalações e remodelações no concelho de {n}.</p>
</header>
<section style="background:#eef6f9;border:2px solid {OR};border-radius:12px;padding:25px;margin:30px auto;max-width:920px">
<p style="font-size:17px;line-height:1.6;margin:0">A nossa equipa de canalizadores intervém em {n} e nas freguesias do concelho, em casas, apartamentos, lojas e explorações. Preços: {PRECO}. Fazemos sempre {ORC}. {DISP}</p>
<p style="margin:15px 0 0;text-align:center">
{btns}
</p>
</section>
<section style="{SEC}">
<h2 style="color:{OR}">O que fazemos em {n}</h2>
<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px">
{cards}
</div>
</section>
<section style="{SEC}">
<h2 style="color:{OR}">Freguesias do concelho de {n}</h2>
<p style="line-height:1.9">{freg}</p>
</section>
<section style="{SEC}">
<h2 style="color:{OR}">Como funciona</h2>
<ol style="line-height:1.8">
<li>Ligue para o 928 484 451 ou envie fotos por WhatsApp.</li>
<li>Quando as fotos o permitem, damos uma estimativa indicativa.</li>
<li>Antes de começar, recebe o orçamento por escrito.</li>
<li>No fim, recebe a fatura com NIF.</li>
</ol>
{RC if c["slug"] in RC_SLUGS else ""}</section>
<section style="{SEC}">
<h2 style="color:{OR}">Perguntas frequentes — canalizador em {n}</h2>
{faqs}
</section>
<section style="background:#eef6f9;border:2px solid {OR};padding:30px;border-radius:12px;margin:30px auto;max-width:920px;text-align:center">
<h2 style="color:{OR};margin-top:0">Precisa de um canalizador em {n}?</h2>
<p>Atendimento telefónico 24h/24, 7 dias por semana. {ORC[0].upper() + ORC[1:]}.</p>
{btns}
</section>
{END}
"""


def ld(c):
    n = c["name"]
    url = f"{SITE}/concelhos/{c['slug']}"
    biz = {"@context": "https://schema.org", "@type": "Plumber", "name": "Norte Reparos — Canalizador",
           "url": url, "telephone": TEL, "areaServed": {"@type": "AdministrativeArea", "name": f"Concelho de {n}"},
           "priceRange": "€€"}
    bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Início", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Zona de intervenção", "item": SITE + "/zona-intervencao"},
        {"@type": "ListItem", "position": 3, "name": f"Canalizador em {n}", "item": url}]}
    fq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq(c)]}
    return LD_START + "\n" + "\n".join(
        '<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False, separators=(",", ":")) + "</script>"
        for x in (biz, bc, fq)) + "\n" + LD_END


LD_RE = re.compile(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>\s*', re.S)


def fix(h, c):
    n = c["name"]
    title = f"Canalizador em {n} · Fugas, Entupimentos e Instalações | Norte Reparos"
    desc = (f"Canalizador em {n} e freguesias do concelho: fugas, entupimentos, esquentadores, remodelações. "
            "70 €/h + 30 € deslocação (dias úteis). Orçamento por escrito. 928 484 451.")
    if START in h:
        h = re.sub(re.escape(START) + r".*?" + re.escape(END) + r"\n?", lambda m: body(c), h, count=1, flags=re.S)
    else:
        b = re.search(r"<body[^>]*>", h)
        e = h.find('<section class="hub-related"')
        if e < 0:
            m = re.search(r'<p><a href="/canalizador-%s">' % re.escape(c["slug"]), h)
            e = m.start() if m else -1
        if not b or e < b.end():
            raise SystemExit("anchor <body>..hub-related not found: " + c["slug"])
        h = h[:b.end()] + "\n" + body(c) + h[e:]
    # Legacy « concelho-local » sections left after the hub block (Vinhais: response promise, minimum
    # fraction contradicting « cada hora iniciada é devida », electrical wording) are superseded by the body.
    h = re.sub(r'<section class="concelho-local".*?</section>\s*', "", h, flags=re.S)
    if LD_START in h:
        h = re.sub(re.escape(LD_START) + r".*?" + re.escape(LD_END), lambda m: ld(c), h, count=1, flags=re.S)
    else:
        head_end = h.index("</head>")
        head, rest = h[:head_end], h[head_end:]
        head = LD_RE.sub(lambda m: m.group(0) if '"@graph"' in m.group(1) else "", head)
        h = head + ld(c) + "\n" + rest
    h = re.sub(r"<title>[^<]*</title>", lambda m: f"<title>{title}</title>", h, count=1)
    for attr, key, val in (("name", "description", desc), ("property", "og:title", title),
                           ("property", "og:description", desc), ("name", "twitter:title", title),
                           ("name", "twitter:description", desc)):
        h = re.sub(rf'(<meta {attr}="{key}" content=")[^"]*', lambda m: m.group(1) + val, h, count=1)
    return h


def fix_for(name, text, _data=None):
    """Interface for lot_manifest.py: name = repo-relative path."""
    data = _data or load()
    m = re.fullmatch(r"client/public/concelhos/([a-z0-9-]+)\.html", name)
    if m and m.group(1) in data:
        return fix(text, data[m.group(1)])
    return text


def main():
    data = load()
    changed = 0
    for slug in data:
        rel = f"client/public/concelhos/{slug}.html"
        p = ROOT / rel
        old = p.read_text(encoding="utf-8")
        new = fix_for(rel, old, data)
        if new != old:
            p.write_text(new, encoding="utf-8")
            changed += 1
    print(f"changed {changed}/{len(data)}")


if __name__ == "__main__":
    main()
