#!/usr/bin/env python3
"""P0 CNR leaks in committed static pages (lot fix/p0-fuites-cnr-20261208).

Many pages in client/public have no active generator (they were post-processed
after generation, or written once by tools that are gone). For them the HTML is
the source. This script rewrites only exact strings, or exact templates with one
variable slot (place name, distance). It is idempotent: a second run changes 0 file.

Rules (Filipe, 2026-12-08; _governance/20-BUSINESS-FACTS.json):
- no operating base (base wording, base-operacional), no coordinates, no radius (JSON-LD geo), no road distance, no 130 km radius, no internal source note;
- coverage wording = coverage.public_wording_pt_pt;
- addressLocality = the page's own town; generic pages: addressRegion only;
- insurance: keep the confirmed technical report, never promise coverage;
- no unsourced municipal licensing claim.

Usage:
  python3 scripts/fix-p0-cnr-static.py          # rewrite, print changed files count
  python3 scripts/fix-p0-cnr-static.py --check  # exit 1 and list leaks if any remain
  python3 scripts/fix-p0-cnr-static.py --check --root dist/public  # same check on a build output (JS included)
  python3 scripts/fix-p0-cnr-static.py --selftest  # positive and negative witnesses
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
    r"|v[áa]lid[oa] para (?:o |a )?(?:companhias de )?segur|licenciamento|seguradora para reembolso"
    r"|nossa " r"base|base " r"operacional|base de trabalho|base " r"em Macedo|quil[óo]metros da nossa"
    r'|geoRadius|GeoCircle|GeoCoordinates|"latitude"|"longitude"|41\.538|-6\.961|130000'
    r"|708 freguesias",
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
    ("Trás-os-Montes inteiro, ~130 km à volta " "de Macedo de Cavaleiros.", "Trás-os-Montes inteiro."),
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
    # operating base and distance from it (base never public)
    ("A nossa " "base " "na região permite-nos deslocar-nos rapidamente a ", "Deslocamo-nos a "),
    ("A nossa " "base " "no norte de Portugal permite-nos deslocar-nos rapidamente a ", "Deslocamo-nos a "),
    ("E a nossa " "base — conhecemos cada rua, cada tipo de construcao.", "Conhecemos bem a construcao local."),
    ("aplicada uma única vez por intervenção e inclui ida e volta desde a nossa " "base.", "aplicada uma única vez por intervenção."),
    ("Base " "em Macedo de Cavaleiros. Deslocação a preço único", "Deslocação a preço único"),
    ("Porque é que a deslocação a Lamego é mais cara?", "Quanto custa a deslocação a Lamego?"),
    ("Lamego fica a cerca de 130 quilómetros da nossa " "base " "na região de Trás-os-Montes, o que coloca a deslocação (30€).",
     "A deslocação a Lamego tem o mesmo preço que em qualquer localidade servida (30€)."),
    ("A deslocação a Miranda inclui o tempo de viagem desde a nossa " "base " "na região de Trás-os-Montes (cerca de 90 km, atravessando o planalto).",
     "A deslocação a Miranda tem o mesmo preço que em qualquer localidade servida."),
    ("<br>\nBase " "operacional: Macedo de Cavaleiros</p>", "</p>"),
    ("Quanto mais longe de Trás-os-Montes (nossa " "base), maior a deslocação. Mas atendemos todo Trás-os-Montes sem recusar trabalhos.",
     "A deslocação tem o mesmo preço em qualquer localidade servida. " + AVAIL),
    ("Cidade média do planalto transmontano — base " "operacional da nossa equipa.", "Cidade média do planalto transmontano."),
    ("É no concelho de Macedo de Cavaleiros que fica a nossa " "base " "operacional, pelo que a resposta é particularmente rápida em toda a área concelhia e nas freguesias rurais vizinhas.",
     "Trabalhamos em toda a área concelhia e nas freguesias rurais vizinhas."),
    ("Cidade com cerca de 8 000 habitantes, base " "operacional na região.", "Cidade com cerca de 8 000 habitantes."),
    ("Trabalhamos em todas as 30 freguesias, com base " "operacional na cidade de Macedo, o que se traduz em tempos de resposta curtos — particularmente nas freguesias vizinhas da sede (Amendoeira, Arcas, Bagueixe, Castelãos, Mascarenhas, Podence).",
     "Trabalhamos em todas as 30 freguesias, incluindo Amendoeira, Arcas, Bagueixe, Castelãos, Mascarenhas e Podence."),
    ("Para Miranda do Douro e suas aldeias, o tempo médio de resposta depende da distância a partir da nossa " "base " "na região.",
     "Para Miranda do Douro e suas aldeias, a disponibilidade é confirmada conforme a localização e a situação operacional."),
    ("Onde fica a base de trabalho?", "Onde trabalhamos?"),
    ("a atividade tem base " "em Macedo de Cavaleiros.", "trabalhamos em Trás-os-Montes."),
    ("A taxa de deslocação depende da distância desde a nossa " "base:", "A taxa de deslocação é a mesma em qualquer localidade servida e depende apenas do horário:"),
    (" Zone déterminée par distância routière Macedo de Cavaleiros (base " "operacional).", ""),
    ("Esta página é gerada a partir de <code>precos-zonas.json</code> (961 localitações). Tarifa hors-métier + deslocação: orçamento por escrito",
     "Orçamento por escrito"),
    ("Desde a nossa " "base " "no norte de Portugal, chegamos a Macedo de Cavaleiros mediante confirmação por chamada.",
     "Deslocamo-nos a Macedo de Cavaleiros mediante confirmação por chamada."),
    ("Preços de deslocação desde a nossa " "base:", "Preços de deslocação, iguais em qualquer localidade servida:"),
    ("Canalizadores Profissionais em Trás-os-Montes desde a nossa " "base", "Canalizadores Profissionais em Trás-os-Montes"),
    (" A base de trabalho e a cobertura são confirmadas no contacto.", " A cobertura é confirmada no contacto."),
    (" publicada neste site. A base de trabalho é o ponto de partida das deslocações.", " publicada neste site."),
    ("zonas de intervenção e taxas de deslocação desde a nossa " "base.", "zonas de intervenção e a taxa de deslocação única."),
    # "708 freguesias em 44 concelhos": not a business fact (geoapi/CAOP count in _audit), never published
    ("Provavelmente sim — cobrimos 708 freguesias em 44 concelhos em Trás-os-Montes.", "Trabalhamos em Trás-os-Montes. " + AVAIL),
    (" 708 freguesias em 44 concelhos em Trás-os-Montes.", " Trabalhamos em Trás-os-Montes."),
]

# JSON-LD geo: no coordinates, no radius (Filipe 2026-12-08). areaServed becomes named areas.
AREA_SERVED = ('"areaServed":[{"@type":"AdministrativeArea","name":"Trás-os-Montes"},'
               '{"@type":"AdministrativeArea","name":"Beira Interior Norte"}]')
GEO_CIRCLE_RX = re.compile(r'"areaServed"\s*:\s*\{\s*"@type"\s*:\s*"GeoCircle"\s*,\s*"geoMidpoint"\s*:\s*\{[^{}]*\}'
                           r'\s*,\s*"geoRadius"\s*:\s*"?\d+"?\s*\}')
GEO_AFTER_RX = re.compile(r',\s*"geo"\s*:\s*\{\s*"@type"\s*:\s*"GeoCoordinates"[^{}]*\}')
GEO_FIRST_RX = re.compile(r'"geo"\s*:\s*\{\s*"@type"\s*:\s*"GeoCoordinates"[^{}]*\}\s*,\s*')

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


def built_files(root):
    """Every served text file under a build output such as dist/public (JS bundles included)."""
    root = Path(root).resolve()
    out = []
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root).as_posix()
        if p.is_file() and p.suffix in (".html", ".txt", ".xml", ".json", ".js") and not rel.startswith("admin/"):
            out.append((rel, p))
    return out


WITNESS_LEAK = [
    ("index.html", '{"areaServed":{"@type":"GeoCircle","geoMidpoint":{"@type":"GeoCoordinates","latitude":41.538,"longitude":-6.961},"geoRadius":"130000"}}'),
    ("x.html", '"geo":{"@type":"GeoCoordinates","latitude":"41.5","longitude":"-7.1"}'),
    ("x.html", "<p>A nossa " "base " "na região permite-nos deslocar-nos rapidamente a Chaves.</p>"),
    ("x.html", '"addressLocality":"Macedo de Cavaleiros"'),
]
WITNESS_CLEAN = [
    ("x.html", AREA_SERVED),
    ("macedo-de-cavaleiros.html", '"addressLocality":"Macedo de Cavaleiros"'),
    ("x.html", "Relatório técnico para seguro, sem promessa de cobertura."),
]


def selftest():
    bad = [w for w in WITNESS_LEAK if not leaks(*w)] + [w for w in WITNESS_CLEAN if leaks(*w)]
    fixed = fix("x.html", '{"name":"N","geo":{"@type":"GeoCoordinates","latitude":"41.5","longitude":"-7.1"},' + WITNESS_LEAK[0][1][1:])
    if leaks("x.html", fixed):
        bad.append(("fix", fixed))
    print("P0_CNR_SELFTEST_OK" if not bad else f"P0_CNR_SELFTEST_FAIL {bad}")
    sys.exit(0 if not bad else 1)


def fix(rel, text):
    for rx, repl in TEMPLATES:
        text = rx.sub(repl, text)
    for old, new in EXACT:
        text = text.replace(old, new)
    text = GEO_CIRCLE_RX.sub(lambda m: AREA_SERVED, text)
    text = GEO_AFTER_RX.sub("", text)
    text = GEO_FIRST_RX.sub("", text)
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
    if "--selftest" in sys.argv:
        selftest()
    if "--root" in sys.argv:  # check a build output, e.g. --check --root dist/public
        remaining = 0
        for rel, p in built_files(sys.argv[sys.argv.index("--root") + 1]):
            for ctx in leaks(rel, p.read_text(encoding="utf-8", errors="replace")):
                remaining += 1
                print(f"LEAK {rel}: …{ctx}…")
        print("P0_CNR_OK 0 fuite" if not remaining else f"P0_CNR_FAIL {remaining} fuites")
        sys.exit(0 if not remaining else 1)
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
