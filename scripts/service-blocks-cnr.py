#!/usr/bin/env python3
"""Injecte le modèle « page service » (bloc prix + CTA) sur 4 pages CNR."""
import os
import re
import sys

ROOT = "/Users/admin/work/Sites/_worktrees/t-service-cnr-20261203/client/public"
MARKER = 'data-service-block="cnr-2026-12"'

PRICE = (
    "Mão de obra 70 €/h + 30 € de deslocação (dias úteis, 09h–18h), TTC, IVA incluído. "
    "Fora desse horário, aos fins de semana e feriados: 100 €/h + 50 € de deslocação."
)
FOOT = (
    "Atendimento telefónico 24h/24, 7 dias por semana. A disponibilidade é confirmada conforme "
    "a localização e a situação operacional. Seguro de responsabilidade civil profissional até 50.000 €."
)

PAGES = {
    "deteccao-fugas.html": {
        "aria": "Pedir deteção de fugas",
        "h2": "Pedir deteção de fugas",
        "p": (
            "Localizamos a origem da fuga sem demolir: câmara endoscópica, detetor de humidade e "
            "corante fluorescente quando ajuda ao diagnóstico. O trabalho é feito pela nossa equipa."
        ),
        "note": "O valor final depende da origem da fuga e do acesso à canalização. Orçamento por escrito antes de qualquer intervenção.",
    },
    "desentupimento.html": {
        "aria": "Pedir desentupimento",
        "h2": "Pedir desentupimento",
        "p": (
            "Desentupimos canos, ralos e esgotos com serpente motorizada ou alta pressão, conforme o "
            "diagnóstico. A alta pressão serve para desobstruir, não para detetar fugas."
        ),
        "note": "O valor final depende do acesso e do tipo de obstrução. Orçamento por escrito antes de qualquer intervenção.",
    },
    "camera-inspecao-canalizacao.html": {
        "aria": "Pedir inspeção com câmara",
        "h2": "Pedir inspeção com câmara",
        "p": (
            "Inspecionamos o interior da canalização com câmara endoscópica e mostramos o percurso "
            "filmado antes de abrir qualquer parede ou pavimento."
        ),
        "note": "O valor final depende do comprimento e do acesso à tubagem. Orçamento por escrito antes de qualquer intervenção.",
    },
    "precos.html": {
        "aria": "Pedir orçamento",
        "h2": "Pedir orçamento",
        "p": (
            "Estes são os valores que aplicamos: mão de obra e deslocação, TTC, IVA incluído. O "
            "orçamento é escrito antes de qualquer intervenção, para não haver surpresas no fim."
        ),
        "note": "O valor final depende do trabalho a realizar. Orçamento por escrito antes de qualquer intervenção.",
    },
}


def block(cfg):
    return f"""<section {MARKER} aria-label="{cfg['aria']}" style="background:linear-gradient(135deg,#eff6ff 0%,#dbeafe 100%);border:2px solid #dc2626;border-radius:10px;padding:22px 24px;margin:24px 0 28px 0;">
<h2 style="margin-top:0;border-bottom:none;padding-bottom:0;font-size:1.3rem;">{cfg['h2']}</h2>
<p style="margin-bottom:10px;">{cfg['p']}</p>
<p style="font-size:1.15rem;font-weight:700;color:#1e40af;margin:6px 0 4px 0;">{PRICE}</p>
<p style="font-size:.92rem;color:#57534e;margin-bottom:14px;">{cfg['note']}</p>
<p style="margin:0;">
<a href="tel:+351928484451" onclick="if(window.trackTelClick)window.trackTelClick('+351928484451')" style="background:#dc2626;color:#fff;text-decoration:none;font-weight:700;padding:14px 22px;border-radius:8px;display:inline-block;margin:0 8px 8px 0;">📞 Ligar 928 484 451</a>
<a href="https://wa.me/351928484451" onclick="if(window.trackWhatsAppClick)window.trackWhatsAppClick('service-block')" style="background:#16a34a;color:#fff;text-decoration:none;font-weight:700;padding:14px 22px;border-radius:8px;display:inline-block;margin:0 0 8px 0;">💬 WhatsApp</a>
</p>
<p style="font-size:.88rem;color:#57534e;margin:10px 0 0 0;">{FOOT}</p>
</section>"""


def main():
    done, skipped, problems = 0, 0, []
    for name, cfg in PAGES.items():
        p = os.path.join(ROOT, name)
        if not os.path.exists(p):
            problems.append((name, "absent"))
            continue
        h = open(p, encoding="utf-8").read()
        if MARKER in h:
            skipped += 1
            continue
        m = re.search(r"</h1>", h, re.I)
        if not m:
            problems.append((name, "pas de </h1>"))
            continue
        h = h[: m.end()] + "\n" + block(cfg) + h[m.end():]
        open(p, "w", encoding="utf-8").write(h)
        done += 1
    print("[service-blocks-cnr] pages=%d injectees=%d deja_ok=%d problemes=%d" % (len(PAGES), done, skipped, len(problems)))
    for x in problems:
        print("   ", x)
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
