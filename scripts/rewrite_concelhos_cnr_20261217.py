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

# Apparence alignée sur ENR (2026-12-18) : classes cz-* + feuille ci-dessous, à la place des styles inline.
CSS = """<style>
@font-face{font-family:Poppins;font-weight:400;font-display:swap;src:url(/fonts/poppins-400.woff2) format("woff2")}
@font-face{font-family:Poppins;font-weight:700;font-display:swap;src:url(/fonts/poppins-700.woff2) format("woff2")}
@font-face{font-family:Poppins;font-weight:900;font-display:swap;src:url(/fonts/poppins-900.woff2) format("woff2")}
body{font-family:Poppins,system-ui,-apple-system,"Segoe UI",Arial,sans-serif;max-width:none;margin:0;padding:0;background:#F4F5F7;color:#16191D;line-height:1.7}
.cz-top{background:#fff;color:#16191D;padding:14px 20px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;box-shadow:0 1px 3px rgba(0,0,0,.08)}
.cz-top a{color:#16191D;font-weight:700;text-decoration:none}
.cz-top .cz-tel{background:#1E5F8C;color:#fff;padding:.55rem 1.1rem;border-radius:999px}
.cz-bc{max-width:920px;margin:12px auto 0;padding:0 20px;font-size:.85rem;color:#5B6470}
.cz-bc a{color:#5B6470}
.cz-hero{background:linear-gradient(135deg,#144865 0%,#1E5F8C 100%);color:#fff;text-align:center;padding:3.5rem 20px 3rem;margin-top:12px}
.cz-hero h1{font-size:clamp(2rem,4.6vw,3.2rem);line-height:1.1;font-weight:900;letter-spacing:-.02em;margin:0 auto .8rem;max-width:920px;border:0;padding:0;color:#fff;background:linear-gradient(180deg,#fff 35%,#BFDDF2);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent}
.cz-hero p{margin:0 auto;max-width:760px;font-size:1.1rem;color:#E6EEF4}
.cz-card,.cz-sec{max-width:920px;margin:24px auto;background:#fff;border-radius:20px;box-shadow:0 4px 20px rgba(0,0,0,.06);padding:2rem}
.cz-card p{font-size:17px;line-height:1.6;margin:0}
.cz-sec h2,.cz-card h2{color:#16191D;font-weight:900;letter-spacing:-.01em;text-align:center;margin:0 0 1rem;font-size:clamp(1.5rem,3vw,2rem)}
.cz-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px}
.cz-item{background:#fff;padding:1.3rem;border-radius:18px;border:1px solid #E3E6EA;box-shadow:0 2px 10px rgba(0,0,0,.04)}
.cz-item h3{margin:0 0 8px;font-size:1.05rem}
.cz-item a,.cz-freg a{color:#1E5F8C;font-weight:700;text-decoration:none}
.cz-item p{margin:0;line-height:1.55;color:#5B6470}
.cz-freg{line-height:1.9}
.cz-sec ol{line-height:1.8}
.cz-faq{margin:10px 0;padding:15px 18px;border:1px solid #E3E6EA;border-radius:16px;background:#fff}
.cz-faq summary{font-weight:700;cursor:pointer;color:#144865}
.cz-faq p{margin-top:10px;line-height:1.6}
.cz-cta{text-align:center;margin:15px 0 0}
.cz-btn{display:inline-block;padding:14px 26px;border-radius:14px;font-size:17px;font-weight:700;text-decoration:none;margin:8px;color:#fff;white-space:nowrap;background:#1E5F8C;box-shadow:0 8px 24px rgba(30,95,140,.25)}
.cz-btn.cz-wa{background:#25D366}
.cz-final{text-align:center;background:linear-gradient(135deg,#144865,#1E5F8C);color:#fff}
.cz-final h2{color:#fff}
.cz-final .cz-btn{background:#fff;color:#144865}
.cz-final .cz-btn.cz-wa{background:#25D366;color:#fff}
@media(max-width:640px){.cz-card,.cz-sec{margin:16px 10px;padding:1.4rem 1.1rem;border-radius:16px}.cz-btn{display:block;white-space:normal}}
</style>"""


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
    btns = (f'<a href="tel:{TEL}" class="cz-btn">📞 Ligar 928 484 451</a>\n'
            f'<a href="{wa}" class="cz-btn cz-wa">💬 Enviar fotos por WhatsApp</a>')
    cards = "\n".join(
        f'<div class="cz-item"><h3><a href="{h}">{t}</a></h3>'
        f'<p>{d}</p></div>' for h, t, d in SERV)
    freg = " · ".join(
        f'<a href="{h}">{x}</a>' if h else x for h, x in c["freg"])
    faqs = "\n".join(
        f'<details class="cz-faq">'
        f'<summary>{q}</summary>'
        f'<p>{a}</p></details>' for q, a in faq(c))
    return f"""{START}
{CSS}
<div class="cz-top">
<a href="/">💧 Norte Reparos — Canalizador</a>
<a href="tel:{TEL}" class="cz-tel">📞 928 484 451</a>
</div>
<nav aria-label="Breadcrumb" class="cz-bc"><a href="/">Início</a> › <a href="/zona-intervencao">Zona de intervenção</a> › Canalizador em {n}</nav>
<header class="cz-hero">
<h1>Canalizador em {n}</h1>
<p>Fugas, entupimentos, esquentadores, instalações e remodelações no concelho de {n}.</p>
</header>
<section class="cz-card">
<p>A nossa equipa de canalizadores intervém em {n} e nas freguesias do concelho, em casas, apartamentos, lojas e explorações. Preços: {PRECO}. Fazemos sempre {ORC}. {DISP}</p>
<p class="cz-cta">
{btns}
</p>
</section>
<section class="cz-sec">
<h2>O que fazemos em {n}</h2>
<div class="cz-grid">
{cards}
</div>
</section>
<section class="cz-sec">
<h2>Freguesias do concelho de {n}</h2>
<p class="cz-freg">{freg}</p>
</section>
<section class="cz-sec">
<h2>Como funciona</h2>
<ol>
<li>Ligue para o 928 484 451 ou envie fotos por WhatsApp.</li>
<li>Quando as fotos o permitem, damos uma estimativa indicativa.</li>
<li>Antes de começar, recebe o orçamento por escrito.</li>
<li>No fim, recebe a fatura com NIF.</li>
</ol>
{RC if c["slug"] in RC_SLUGS else ""}</section>
<section class="cz-sec">
<h2>Perguntas frequentes — canalizador em {n}</h2>
{faqs}
</section>
<section class="cz-sec cz-final">
<h2>Precisa de um canalizador em {n}?</h2>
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
