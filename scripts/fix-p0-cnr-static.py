#!/usr/bin/env python3
"""P0 CNR leaks in committed static pages (lot fix/p0-fuites-cnr-20261208).

Many pages in client/public have no active generator (they were post-processed
after generation, or written once by tools that are gone). For them the HTML is
the source. This script rewrites only exact strings, or exact templates with one
variable slot (place name, distance). It is idempotent: a second run changes 0 file.

Rules (Filipe, 2026-12-08; _governance/20-BUSINESS-FACTS.json):
- no operating base, no road distance, no 130 km radius, no internal source note;
- coverage wording = coverage.public_wording_pt_pt;
- addressLocality = the page's own town; generic pages: addressRegion only;
- insurance: keep the confirmed technical report, never promise coverage;
- no unsourced municipal licensing claim.

Usage:
  python3 scripts/fix-p0-cnr-static.py          # rewrite, print changed files count
  python3 scripts/fix-p0-cnr-static.py --check  # exit 1 and list leaks if any remain
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AVAIL = "A disponibilidade é confirmada conforme a localização e a situação operacional."
REPORT = "relatório técnico para seguro, sem promessa de cobertura"

LEAK = re.compile(
    r"km por estrada|20-BUSINESS-FACT|\bOSRM\b|sedead[ao]|sede operacional|130\s?km"
    r'|"addressLocality"\s*:\s*"Macedo'
    r"|v[áa]lid[oa] para (?:o |a )?(?:companhias de )?segur|licenciamento|seguradora para reembolso",
    re.I,
)

# Exact templates with one variable slot.
TEMPLATES = [
    (re.compile(r'\s*<p class="src">Distância de referência: \d+(?:,\d+)? km por estrada em Trás-os-Montes '
                r'\(chef-lieu do concelho, OSRM\)\. Preços: 20-BUSINESS-FACTS\.json\. Freguesias: geoapi\.pt/CAOP, 2026-12-01\.</p>'), ""),
    (re.compile(r'<p class="src">Concelho: ([^<·]+) · \d+(?:,\d+)? km por estrada em Trás-os-Montes '
                r'\(chef-lieu do concelho\)\. Preços: 20-BUSINESS-FACTS\.json\. Freguesias: geoapi\.pt/CAOP, 2026-12-01\.</p>'),
     r'<p class="src">Concelho: \1.</p>'),
    (re.compile(r"(A Norte Reparos presta serviço de canalizador em [^<\"]+?), "
                r"a \d+(?:,\d+)? km por estrada em Trás-os-Montes\."),
     r"\1, em Trás-os-Montes."),
]

# Exact strings, applied in this order (longest first where they overlap).
EXACT = [
    # insurance and licensing
    ("relatório técnico quando aplicável. Válido para seguro e licenciamento.", REPORT + ", quando aplicável."),
    ("Emitem fatura válida para seguro?", "Emitem fatura com NIF?"),
    ("Emitimos fatura detalhada + relatório técnico válido para companhias de seguro.",
     "Emitimos fatura detalhada com NIF e, quando aplicável, " + REPORT + "."),
    ("Emitimos fatura detalhada + relatório técnico que pode apresentar à sua seguradora para reembolso.",
     "Emitimos fatura detalhada com NIF e, quando aplicável, " + REPORT + "."),
    ("Fatura detalhada + relatório técnico válido para seguro.", "Fatura detalhada com NIF + " + REPORT + "."),
    (", e relatório técnico válido para seguro.", ", e " + REPORT + "."),
    ("Sempre. Documentação oficial válida para seguro e licenciamento.", "Sempre. Fatura com NIF e " + REPORT + "."),
    ("📐 Projeto + Licenciamento", "📐 Projeto"),
    ("Desenhamos o projeto da rede e tratamos do licenciamento camarário quando necessário.", "Desenhamos o projeto da rede."),
    # operating base
    ("A Norte Reparos é uma empresa transmontana, sedeada em Macedo de Cavaleiros, com experiência",
     "A Norte Reparos é uma empresa transmontana, com experiência"),
    ("com a nossa equipa de canalização, sedeada em Macedo de Cavaleiros e com experiência no setor",
     "com a nossa equipa de canalização, com experiência no setor"),
    ("A Norte Reparos é uma empresa de Trás-os-Montes, sedeada em Macedo de Cavaleiros, com profissionais",
     "A Norte Reparos é uma empresa de Trás-os-Montes, com profissionais"),
    ("Busca de fuga em Macedo de Cavaleiros: a cidade do planalto, sede operacional", "Busca de fuga em Macedo de Cavaleiros, a cidade do planalto"),
    ("A cidade que é sede operacional", "A cidade do planalto"),
    ("Em Macedo, com a sede operacional, temos stock completo", "Em Macedo temos stock completo"),
    ("A deslocação é calculada com base na sua zona, definida pelas distâncias reais OSRM por estrada em Trás-os-Montes (sede operacional).",
     "A deslocação custa o mesmo em todas as localidades servidas; o valor depende apenas do horário."),
    # 130 km radius: specific sentences first
    ("Cobrimos toda a região de Trás-os-Montes num raio de 130 km na região de Trás-os-Montes, incluindo",
     "Cobrimos toda a região de Trás-os-Montes, incluindo"),
    ("A partir desta localização central, os nossos técnicos deslocam-se num raio de 130 km, cobrindo os distritos de Bragança e Vila Real.",
     "Os nossos técnicos trabalham nos distritos de Bragança e Vila Real. " + AVAIL),
    ("serviço 24h num raio de 130 km desde M", "serviço 24h em Trás-os-Montes"),
    ("Atendemos num raio de 130 km de Bragança, incluindo:", "Atendemos em Bragança e arredores, incluindo:"),
    ("Cobrimos um raio de 130 km a partir de ", "Trabalhamos em Trás-os-Montes, incluindo "),
    ("Trás-os-Montes inteiro, ~130 km à volta de Macedo de Cavaleiros.", "Trás-os-Montes inteiro."),
    ("Zona de intervenção: Bragança · Vila Real · Guarda · até 130 km por estrada em Trás-os-Montes",
     "Zona de intervenção: Bragança · Vila Real · Guarda"),
    ("Para localidades fora da zona de 130 km, contacte para orçamento personalizado.", AVAIL),
    ("Trás-os-Montes, Douro e zonas envolventes (raio 130 km)", "Trás-os-Montes, Douro e zonas envolventes"),
    ("Até 130 km (todas as zonas abaixo)", "Todas as zonas abaixo"),
    (" | 📍 <strong>Raio:</strong> Até 130 km\n", "\n"),
    ("Documento detalhado com fotos, vídeo e diagnóstico. Válido para companhias de seguro.", "Documento detalhado com fotos, vídeo e diagnóstico, para seguro, sem promessa de cobertura."),
    ("~34 concelhos num raio de cerca de 130 km em Trás-os-Montes — Trás-os-Montes e concelhos limítrofes de Douro/Beira.",
     "cerca de 34 concelhos de Trás-os-Montes e concelhos limítrofes do Douro e da Beira."),
    ("~34 concelhos num raio de cerca de 130 km em Trás-os-Montes.", "Cerca de 34 concelhos em Trás-os-Montes."),
    ("130 km (cobertura ampla)", "Trás-os-Montes (cobertura ampla)"),
    ("Norte e raio 130 km", "Norte"),
    ("Sim, raio 130 km:", "Sim:"),
    # 130 km radius: generic phrases
    (" — Até 130 km por estrada", ""),
    (" — até 130 km por estrada", ""),
    ("Trabalhamos até 130 km por estrada em Trás-os-Montes.", "Trabalhamos em Trás-os-Montes."),
    (" até 130 km por estrada em Trás-os-Montes", " em Trás-os-Montes"),
    (" num raio de 130 km na região de Trás-os-Montes", " na região de Trás-os-Montes"),
    (" num raio de 130 km em Trás-os-Montes", " em Trás-os-Montes"),
    (" num raio de 130km", ""),
    (" num raio de 130 km", ""),
    (" (~130 km)", ""),
]

# Generic pages whose JSON-LD named the base as locality: region only.
GENERIC_LOCALITY = {
    "client/public/zonas-e-precos.html",
}
LOCALITY_RX = re.compile(r'"addressLocality"\s*:\s*"Macedo de Cavaleiros"\s*,\s*')


def files():
    out = subprocess.run(["git", "ls-files", "-z", "client/public"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    # -z: accented names. client/public/admin/ is excluded by .vercelignore (not served).
    return [f for f in out.split("\0")
            if f.endswith((".html", ".txt", ".xml", ".json")) and not f.startswith("client/public/admin/")]


def fix(rel, text):
    for rx, repl in TEMPLATES:
        text = rx.sub(repl, text)
    for old, new in EXACT:
        text = text.replace(old, new)
    if rel in GENERIC_LOCALITY:
        text = LOCALITY_RX.sub("", text)
    return text


def is_town_page_for_macedo(rel):
    return "macedo" in rel


def leaks(rel, text):
    found = []
    for m in LEAK.finditer(text):
        if m.group(0).lower().startswith('"addresslocality') and is_town_page_for_macedo(rel):
            continue  # the page's own town (rule: addressLocality = town of the page)
        found.append(text[max(0, m.start() - 60):m.end() + 40].replace("\n", " "))
    return found


def main():
    check = "--check" in sys.argv
    changed, remaining = 0, 0
    for rel in files():
        p = ROOT / rel
        text = p.read_text(encoding="utf-8")
        if not check:
            new = fix(rel, text)
            if new != text:
                p.write_text(new, encoding="utf-8")
                changed += 1
                text = new
        for ctx in leaks(rel, text):
            remaining += 1
            if check:
                print(f"LEAK {rel}: …{ctx}…")
    if check:
        print("P0_CNR_OK 0 fuite" if not remaining else f"P0_CNR_FAIL {remaining} fuites")
        sys.exit(0 if not remaining else 1)
    print(f"changed={changed} remaining={remaining}")


if __name__ == "__main__":
    main()
