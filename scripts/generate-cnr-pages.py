#!/usr/bin/env python3
"""Generate CNR zone pages, freguesia pages and pillar pages.

Source of truth:
- data/concelhos.json (44 concelhos, CONCELHOS-ZONE-2026-12-01.md)
- data/freguesias.json (708 official freguesias, geoapi.pt/CAOP 2026-12-01)
- _governance business facts JSON (prices, zone, equipment)
- _audit/2026-12-01-cnr-zones/GATES-zones-20261201.md

Run:
  python3 scripts/generate-cnr-pages.py          # write pages + sitemap + vercel + indexnow
  python3 scripts/generate-cnr-pages.py --check  # verify, exit 0 with CHECK_OK
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
PUBLIC = BASE / "client/public"
DATA = BASE / "data"
SITEMAP = BASE / "public/sitemap.xml"
# Editorial core: only these URLs stay indexable and listed in the sitemap;
# curate-core-noindex.mjs noindexes every other page at build time.
CORE_URLS = BASE / "scripts/sitemap-core-urls.txt"
# Public availability wording from _governance (availability.wording_pt_pt): allowed.
AVAILABILITY_OK = "atendimento telefónico 24h/24"
VERCEL = BASE / "vercel.json"
INDEXNOW = PUBLIC / "canalizador-norte-reparos-indexnow-urls.txt"

SITE = "https://canalizador-norte-reparos.pt"
PHONE_DISPLAY = "+351 928 484 451"
PHONE_TEL = "tel:+351928484451"
WA = "https://wa.me/351928484451"
TODAY = "2026-12-01"
PRICE_DAY = "70 €/h"
PRICE_NIGHT = "100 €/h"
TRAVEL_DAY = "30 €"
TRAVEL_NIGHT = "50 €"
AVAILABILITY = "A disponibilidade é confirmada conforme a localização e a situação operacional."

GONE = {
    "baldos": "Moimenta da Beira (137,8 km)",
    "borba-de-godim": "Felgueiras (137,1 km)",
    "colo-de-pito": "Castro Daire (136,5 km)",
    "mezio": "Castro Daire (136,5 km)",
    "monteiras": "Castro Daire (136,5 km)",
    "vila-garcia": "Guarda, freguesia sul (143,8 km)",
    "cepelos": "Vale de Cambra (209 km; coordenadas 40.8431,-8.3442)",
}

# Concelho pages that duplicate a richer legacy page: 301 to the legacy URL.
# torre-de-moncorvo is generated as a thin concelho page while
# canalizador-torre-moncorvo.html is the richer hand-built page (5 JSON-LD,
# 50 internal links, in the 121-URL core sitemap).
ALIASED = {"torre-de-moncorvo": "torre-moncorvo"}

# The 33 pages that were live before this lot. They are rewritten with the clean
# template. When the slug is an official freguesia slug, the page is the official
# page; otherwise it is listed as a "localidade" on the concelho page.
EXISTING_LOCALITIES = {
    # Amarante (18)
    "mancelos": "amarante",
    "fregim": "amarante",
    "lufrei": "amarante",
    "freixo-de-cima": "amarante",
    "freixo-de-baixo": "amarante",
    "gatao": "amarante",
    "sanche": "amarante",
    "vila-cha-do-marao": "amarante",
    "chapa": "amarante",
    "fridao": "amarante",
    "olo": "amarante",
    "canadelo": "amarante",
    "salvador-do-monte": "amarante",
    "padronelo": "amarante",
    "jazente": "amarante",
    "carvalho-de-rei": "amarante",
    "folhada": "amarante",
    "gouveia-sao-simao": "amarante",
    # Trancoso (12)
    "carnicaes": "trancoso",
    "freches": "trancoso",
    "vale-do-seixo": "trancoso",
    "cogula": "trancoso",
    "tamanhos": "trancoso",
    "ribeira-do-freixo": "trancoso",
    "moreira-de-rei": "trancoso",
    "castaide": "trancoso",
    "rio-de-mel": "trancoso",
    "terrenho": "trancoso",
    "torre-do-terrenho": "trancoso",
    "valdujo": "trancoso",
    # Aguiar da Beira (2)
    "pena-verde": "aguiar-da-beira",
    "eirado": "aguiar-da-beira",
    # Fornos de Algodres (1)
    "casal-do-monte": "fornos-de-algodres",
}

LOCALITY_NAMES = {
    "mancelos": "Mancelos",
    "fregim": "Fregim",
    "lufrei": "Lufrei",
    "freixo-de-cima": "Freixo de Cima",
    "freixo-de-baixo": "Freixo de Baixo",
    "gatao": "Gatão",
    "sanche": "Sanche",
    "vila-cha-do-marao": "Vila Chã do Marão",
    "chapa": "Chapa",
    "fridao": "Fridão",
    "olo": "Olo",
    "canadelo": "Canadelo",
    "salvador-do-monte": "Salvador do Monte",
    "padronelo": "Padronelo",
    "jazente": "Jazente",
    "carvalho-de-rei": "Carvalho de Rei",
    "folhada": "Folhada",
    "gouveia-sao-simao": "Gouveia (São Simão)",
    "carnicaes": "Carnicães",
    "freches": "Freches",
    "vale-do-seixo": "Vale do Seixo",
    "cogula": "Cogula",
    "tamanhos": "Tamanhos",
    "ribeira-do-freixo": "Ribeira do Freixo",
    "moreira-de-rei": "Moreira de Rei",
    "castaide": "Castainço",
    "rio-de-mel": "Rio de Mel",
    "terrenho": "Terrenho",
    "torre-do-terrenho": "Torre do Terrenho",
    "valdujo": "Valdujo",
    "pena-verde": "Pena Verde",
    "eirado": "Eirado",
    "casal-do-monte": "Casal do Monte",
}

PILLARS = [
    {
        "slug": "deteccao-fugas",
        "title": "Deteção de fugas de água não destrutiva | Norte Reparos",
        "h1": "Deteção de fugas de água não destrutiva",
        "description": "Deteção acústica, câmara endoscópica, fluoresceína e UV quando pertinente, detetor de humidade e ROLeak Aqua 3 Plus Set. Orçamento por escrito. Ligue 928 484 451.",
        "answer": "A Norte Reparos localiza fugas de água com métodos não destrutivos: deteção acústica, câmara endoscópica, fluoresceína com luz UV quando pertinente, detetor de humidade e o kit ROLeak Aqua 3 Plus Set. O objetivo é reduzir quebras desnecessárias e documentar a origem da fuga antes de qualquer reparação.",
        "sections": [
            ("Que métodos usamos?", "Deteção acústica para ouvir o ruído da fuga na canalização; câmara endoscópica para inspecionar o interior de tubos e caixas; fluoresceína com luz UV quando o traçado e o tipo de rede o justificam; detetor de humidade para delimitar a zona afetada; ROLeak Aqua 3 Plus Set para apoio à deteção acústica. O método é escolhido após a primeira avaliação, não é aplicado de forma cega."),
            ("O que não fazemos?", "Não prometemos localizar todas as fugas sem qualquer abertura. Quando a fuga está sob estrutura pesada ou o traçado é desconhecido, pode ser necessário um pequeno acesso de inspeção. O relatório explica o que foi feito e o que ficou por confirmar."),
            ("Como decorre o serviço?", "Primeiro recolhemos a descrição do problema, a localização e o acesso à rede. Depois verificamos pressões e pontos visíveis, aplicamos o método adequado e documentamos a localização. Se a reparação for aceite, o orçamento é escrito antes da intervenção. A deslocação é de 30 € em dias úteis (9h–18h) e 50 € à noite, fins de semana e feriados."),
            ("Que informação recebe?", "Recebe uma descrição da zona provável da fuga, fotografias quando aplicável e uma recomendação de reparação. Quando pedido, preparamos um relatório técnico para seguradora. A aceitação do relatório depende das condições da apólice."),
        ],
        "faqs": [
            ("Quanto custa a deteção de fugas?", "A deslocação é de 30 € em dias úteis (9h–18h) e 50 € à noite, fins de semana e feriados. A mão de obra é de 70 €/h ou 100 €/h, TTC. O orçamento é escrito antes da intervenção."),
            ("É preciso quebrar paredes?", "Por defeito, não. Começamos pelos métodos não destrutivos. Se for necessário um acesso de inspeção, explicamos porquê e pedimos autorização antes de abrir."),
            ("Fazem relatório para a seguradora?", "Sim. Documentamos a ocorrência, a localização, a causa provável e as recomendações. Não garantimos a aceitação pela seguradora; isso depende da apólice e da análise da companhia."),
            ("Cobrem toda a zona de Trás-os-Montes?", "Trabalhamos em Trás-os-Montes. A disponibilidade é confirmada conforme a localização e a situação operacional."),
        ],
    },
    {
        "slug": "relatorio-seguradora",
        "title": "Relatório técnico de fuga de água para seguradora | Norte Reparos",
        "h1": "Relatório técnico de fuga de água para seguradora",
        "description": "Relatório com constatação, fotografias, localização, causa provável e recomendações. Sem promessa de aceitação pela seguradora. Ligue 928 484 451.",
        "answer": "A Norte Reparos prepara relatórios técnicos de fugas de água para apoio a processos de seguro. O relatório descreve a ocorrência, a localização, as verificações realizadas, a causa provável e as recomendações de reparação. A decisão de cobertura pertence sempre à seguradora.",
        "sections": [
            ("O que inclui o relatório?", "Constatação dos factos observados, fotografias da zona afetada, descrição dos métodos de deteção usados, localização da fuga quando confirmada, causa provável, recomendações de reparação e limitações do diagnóstico. O documento é factual e não substitui a peritagem da seguradora."),
            ("Quando faz sentido pedir?", "Quando existe uma fuga de água com danos em casa ou em espaço comercial e o cliente pretende apresentar elementos técnicos à seguradora. Também pode ser útil antes de uma reparação para fixar o estado inicial."),
            ("O relatório garante o pagamento?", "Não. A Norte Reparos não decide nem garante a cobertura. O relatório é um elemento técnico; a seguradora avalia a apólice, as exclusões e as suas próprias condições."),
            ("Como é pedido?", "Ligue para 928 484 451 ou envie mensagem por WhatsApp. Indique a morada, o tipo de fuga e o número da apólice, se tiver. O orçamento do relatório é escrito antes do serviço."),
        ],
        "faqs": [
            ("Quanto custa o relatório?", "O valor depende da deslocação e do trabalho de diagnóstico. A deslocação é de 30 € em dias úteis (9h–18h) e 50 € à noite, fins de semana e feriados. A mão de obra é de 70 €/h ou 100 €/h, TTC, com orçamento escrito."),
            ("O relatório serve para qualquer seguradora?", "É um documento técnico independente. Cada seguradora tem os seus requisitos; pode ser necessário juntar orçamentos, fotografias adicionais ou a participação do sinistro."),
            ("Podem reparar depois do relatório?", "Sim. Se a reparação for aceite, o orçamento é escrito antes da intervenção. O relatório e a reparação são serviços distintos."),
            ("Fazem relatórios em toda a zona?", "Trabalhamos em Trás-os-Montes. A disponibilidade é confirmada conforme a localização e a situação operacional."),
        ],
    },
    {
        "slug": "desentupimento",
        "title": "Desentupimento com FlexShaft K9-102 | Norte Reparos",
        "h1": "Desentupimento com FlexShaft K9-102",
        "description": "Desobstrução de canalizações com FlexShaft K9-102 e alta pressão, conforme o diagnóstico. Orçamento por escrito. Ligue 928 484 451.",
        "answer": "A Norte Reparos desentope canalizações com o FlexShaft K9-102 e, quando o diagnóstico o justifica, com alta pressão. O método é escolhido depois de identificar o tipo de obstrução e o traçado da rede. O orçamento é escrito antes da intervenção.",
        "sections": [
            ("Que tipos de obstrução tratamos?", "Acumulação de gordura e resíduos em cozinhas, cabelos e sabão em lavatórios e duches, papéis e detritos em sanitas, raízes e sedimentos em redes exteriores quando o acesso é seguro. O diagnóstico define se o FlexShaft K9-102 ou a alta pressão é o método adequado."),
            ("O FlexShaft K9-102 parte a canalização?", "É um equipamento de limpeza e desobstrução. A utilização é ajustada ao diâmetro e ao material da tubagem. Quando existe risco de dano, explicamos antes e propomos uma alternativa."),
            ("O que precisam de saber?", "Indique onde está o entupimento, se há vários pontos afetados, se existem caixas de visita acessíveis e se já foram usados produtos químicos. Essas informações ajudam a escolher o método e a evitar danos."),
            ("Como pedir?", "Ligue para 928 484 451 ou envie mensagem por WhatsApp com a morada e uma descrição do problema. A deslocação é de 30 € em dias úteis (9h–18h) e 50 € à noite, fins de semana e feriados."),
        ],
        "faqs": [
            ("Quanto custa o desentupimento?", "A deslocação é de 30 € em dias úteis (9h–18h) e 50 € à noite, fins de semana e feriados. A mão de obra é de 70 €/h ou 100 €/h, TTC. O orçamento é escrito antes da intervenção."),
            ("Usam produtos químicos?", "Não como método principal. Preferimos meios mecânicos e alta pressão, conforme o diagnóstico, para reduzir riscos para a tubagem e para o ambiente."),
            ("Cobrem a minha zona?", "Trabalhamos em Trás-os-Montes. A disponibilidade é confirmada conforme a localização e a situação operacional."),
        ],
    },
    {
        "slug": "substituicao-esquentadores",
        "title": "Substituição de esquentadores e termoacumuladores | Norte Reparos",
        "h1": "Substituição de esquentadores e termoacumuladores",
        "description": "Substituição de esquentadores a gás e termoacumuladores elétricos, com verificação de ligação, ventilação e segurança. Orçamento por escrito.",
        "answer": "A Norte Reparos substitui esquentadores a gás e termoacumuladores elétricos. O serviço inclui a verificação da ligação de água e gás, da ventilação e dos dispositivos de segurança, além da remoção do aparelho antigo quando as condições o permitem. O orçamento é escrito antes da intervenção.",
        "sections": [
            ("Esquentador ou termoacumulador?", "O esquentador a gás aquece a água no momento do uso; o termoacumulador elétrico armazena água quente num depósito. A escolha depende do número de pontos de consumo, do espaço disponível, da potência elétrica e da existência de gás. Explicamos as diferenças antes de propor a substituição."),
            ("Que verificações fazemos?", "Verificamos a ligação de água, a ligação de gás quando aplicável, a evacuação de fumos, a ventilação do local, a proteção elétrica e os dispositivos de segurança. Se o local não reunir condições, não avançamos sem corrigir o que for necessário."),
            ("O aparelho antigo é removido?", "Sim, quando o acesso e as condições de segurança o permitem. A remoção e o destino do aparelho são indicados no orçamento. Não inventamos valores: o orçamento é feito caso a caso."),
            ("Como pedir?", "Ligue para 928 484 451 ou envie mensagem por WhatsApp com fotografias do local e do aparelho. A deslocação é de 30 € em dias úteis (9h–18h) e 50 € à noite, fins de semana e feriados."),
        ],
        "faqs": [
            ("Quanto custa substituir um esquentador?", "O valor depende do aparelho, da potência, das ligações e das condições do local. A deslocação é de 30 € em dias úteis (9h–18h) e 50 € à noite, fins de semana e feriados. A mão de obra é de 70 €/h ou 100 €/h, TTC, com orçamento escrito."),
            ("Trabalham com esquentadores a gás?", "Sim, com as verificações de ventilação e segurança exigidas. A instalação é feita conforme as condições do local e a legislação aplicável."),
            ("Podem instalar termoacumulador elétrico?", "Sim, depois de verificar a potência disponível, a proteção elétrica e o espaço de instalação."),
            ("Cobrem a minha zona?", "Trabalhamos em Trás-os-Montes. A disponibilidade é confirmada conforme a localização e a situação operacional."),
        ],
    },
    {
        "slug": "assistencia-redes",
        "title": "Assistência técnica a redes e seguradoras | Norte Reparos",
        "h1": "Assistência técnica a redes e seguradoras",
        "description": "Prestação de assistência técnica no âmbito de redes de assistência e seguradoras, incluindo a AXA, segundo os procedimentos de cada rede.",
        "answer": "A Norte Reparos presta assistência técnica no âmbito de redes de assistência e seguradoras, incluindo a AXA, seguindo os procedimentos e as condições de cada rede. O acionamento depende da apólice, da cobertura contratada e da autorização da rede. Não prometemos cobertura nem prazos que não estejam confirmados.",
        "sections": [
            ("Como funciona o acionamento?", "O cliente contacta a sua seguradora ou rede de assistência e abre o pedido. A rede avalia a cobertura e encaminha o serviço para um prestador. Quando o pedido chega à Norte Reparos, confirmamos a morada, o tipo de intervenção e as condições de acesso."),
            ("Que serviços podem ser acionados?", "Deteção de fugas, reparações de canalização, desentupimentos e substituição de esquentadores ou termoacumuladores, conforme o âmbito definido pela rede. O serviço é executado dentro das condições autorizadas."),
            ("O cliente paga alguma coisa?", "Depende da apólice e da rede. Algumas coberturas incluem a intervenção; outras preveem franquias ou limites. A rede informa o cliente antes do serviço. A Norte Reparos não decide a cobertura."),
            ("Trabalham com que redes?", "Trabalhamos no âmbito de redes de assistência e seguradoras, incluindo a AXA. A lista de redes ativas pode mudar; confirme o encaminhamento com a sua seguradora."),
        ],
        "faqs": [
            ("A Norte Reparos é uma seguradora?", "Não. Somos um prestador de serviços de canalização. A cobertura é decidida pela seguradora e pela rede de assistência."),
            ("Posso pedir assistência diretamente?", "Pode contactar-nos para um serviço particular. Para acionar o seguro, o pedido deve ser aberto na seguradora ou na rede."),
            ("Que zona cobrem?", "Trabalhamos em Trás-os-Montes. A disponibilidade é confirmada conforme a localização e a situação operacional."),
            ("Emitem fatura?", "Sim. A fatura é emitida com NIF e os valores são os acordados no orçamento ou no âmbito da rede."),
        ],
    },
]


def esc(value: str) -> str:
    return html.escape(value, quote=True)


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


LOCAL_VILLES = (
    load_json(DATA / "villes-10-local.json")
    if (DATA / "villes-10-local.json").exists()
    else {}
)


def concelho_map(concelhos):
    return {c["slug"]: c for c in concelhos}


def official_by_concelho(freguesias):
    out = defaultdict(list)
    for f in freguesias:
        out[f["concelho_slug"]].append(f)
    return out


def build_page_sets(concelhos, freguesias):
    """Return official pages to generate, localities, and the set of all page slugs."""
    c_by_slug = concelho_map(concelhos)
    official = official_by_concelho(freguesias)
    official_slugs = {f["slug"] for f in freguesias}
    pages = {}
    for f in freguesias:
        if f["slug"] in GONE:
            continue
        if f["page_kind"] != "freguesia":
            continue
        pages[f["slug"]] = {
            "slug": f["slug"],
            "name": f["name"],
            "concelho_slug": f["concelho_slug"],
            "concelho_name": f["concelho_name"],
            "route_km": f["route_km"],
            "kind": "freguesia",
        }
    localities = {}
    for slug, cslug in EXISTING_LOCALITIES.items():
        c = c_by_slug[cslug]
        # If the slug is an official freguesia in the same concelho, the page is
        # already generated as an official freguesia page.
        if slug in official_slugs and any(
            f["slug"] == slug and f["concelho_slug"] == cslug for f in official[cslug]
        ):
            continue
        localities[slug] = {
            "slug": slug,
            "name": LOCALITY_NAMES[slug],
            "concelho_slug": cslug,
            "concelho_name": c["name"],
            "route_km": c["route_km"],
            "kind": "localidade",
        }
    # Every page that existed before this lot must be rewritten, even when its
    # concelho is above 110 km. Otherwise the old 24h/urgent wording survives.
    for slug, cslug in EXISTING_LOCALITIES.items():
        if slug in pages or slug in localities:
            continue
        c = c_by_slug[cslug]
        match = next((f for f in official[cslug] if f["slug"] == slug), None)
        if match is not None:
            pages[slug] = {
                "slug": slug,
                "name": match["name"],
                "concelho_slug": cslug,
                "concelho_name": c["name"],
                "route_km": c["route_km"],
                "kind": "freguesia",
            }
        else:
            localities[slug] = {
                "slug": slug,
                "name": LOCALITY_NAMES[slug],
                "concelho_slug": cslug,
                "concelho_name": c["name"],
                "route_km": c["route_km"],
                "kind": "localidade",
            }
    return pages, localities, official


HEAD_SCRIPTS = """<!-- RGPD — Consent Mode v2 default denied -->
<script>
window.dataLayer = window.dataLayer || [];
function gtag(){dataLayer.push(arguments);}
gtag('consent', 'default', {
  ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied',
  analytics_storage: 'denied', functionality_storage: 'denied',
  personalization_storage: 'denied', security_storage: 'granted', wait_for_update: 500
});
</script>
<!-- GA4 gtag.js : chargé seulement après consentement explicite (bandeau RGPD) -->
<script>
window.dataLayer = window.dataLayer || [];
function gtag(){dataLayer.push(arguments);}window.trackTelClick = function(phone) { gtag('event', 'click_tel', {'event_category': 'conversion', 'event_label': phone, 'value': 1}); };
window.trackWhatsAppClick = function(source) { gtag('event', 'click_whatsapp', {'event_category': 'conversion', 'event_label': source, 'value': 1}); };
</script>"""

CSS = """*{margin:0;padding:0;box-sizing:border-box}
body{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Arial,sans-serif;color:#222;background:#f4f6f8;line-height:1.65}
header{background:#0a4d68;color:#fff;padding:1rem 1.5rem;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:.75rem}
header .brand{font-weight:800;font-size:1.1rem} header .phone{font-size:1rem;font-weight:700;text-decoration:none;color:#fff}
.wrap{max-width:980px;margin:1.5rem auto;padding:0 1.25rem}
h1{font-size:1.55rem;font-weight:900;color:#0a4d68;margin:.25rem 0 1rem}
h2{color:#0a4d68;font-size:1.2rem;margin-bottom:.6rem}
h3{color:#0a4d68;font-size:1rem;margin-bottom:.3rem}
.answer{background:#0a4d68;color:#fff;padding:1.25rem 1.5rem;border-radius:12px;font-size:1.05rem;margin-bottom:1.25rem}
.answer strong{color:#ffd9a8}
.transp{background:#f5f9fc;border-left:4px solid #0a4d68;padding:1.1rem 1.4rem;border-radius:8px;margin-bottom:1.25rem}
.price-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:.6rem;margin:.6rem 0 .25rem}
.price-grid div{background:#fff;padding:.6rem .7rem;border-radius:6px;font-size:.92rem;border:1px solid #d8e3eb}
.card{background:#fff;border-radius:12px;padding:1.3rem 1.5rem;margin-bottom:1.25rem;box-shadow:0 2px 8px rgba(0,0,0,.06)}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:.75rem}
.grid .svc{border:1px solid #d8e3eb;border-radius:8px;padding:.8rem;background:#fbfdff}
.grid .svc p{font-size:.9rem;color:#445}
ul.links{columns:2;column-gap:1.5rem;list-style:disc;padding-left:1.2rem;font-size:.94rem}
ul.links li{margin:.15rem 0;break-inside:avoid}
ul.plain{list-style:none;padding:0;display:flex;flex-wrap:wrap;gap:.4rem}
ul.plain li a,ul.plain li span{display:inline-block;background:#eef5f9;border:1px solid #d8e3eb;border-radius:20px;padding:.2rem .65rem;font-size:.88rem;text-decoration:none;color:#0a4d68}
.cta{display:inline-block;background:#fff;color:#0a4d68;padding:.75rem 1.4rem;border-radius:50px;font-weight:800;text-decoration:none;margin:.25rem .25rem 0 0}
.cta.wa{background:#15803d;color:#fff}
.footer{background:#222;color:#bbb;padding:1.25rem;text-align:center;font-size:.82rem;margin-top:1.5rem}
.footer small{display:block;opacity:.75;font-size:.72rem;margin-top:.35rem}
.src{font-size:.78rem;color:#56606b;margin-top:.4rem}
@media(max-width:600px){ul.links{columns:1}}
"""

BANNER = """<script>
(function(){
var KEY="rgpd-consent-cnr-v1";
var saved=null;try{saved=localStorage.getItem(KEY);}catch(e){}
if(saved==="granted"||saved==="denied"){var v=saved;gtag("consent","update",{ad_storage:v,ad_user_data:v,ad_personalization:v,analytics_storage:v,functionality_storage:v,personalization_storage:v});if(v==="granted"&&!window.__ga4Loaded){window.__ga4Loaded=1;var g=document.createElement("script");g.async=true;g.onload=function(){gtag("js",new Date());gtag("config","G-VWSWFQB71H",{"send_page_view":true,"anonymize_ip":true,"cookie_flags":"SameSite=None;Secure"});};g.src="https://www.googletagmanager.com/gtag/js?id=G-VWSWFQB71H";document.head.appendChild(g);}return;}
function applyChoice(v){try{localStorage.setItem(KEY,v);}catch(e){}gtag("consent","update",{ad_storage:v,ad_user_data:v,ad_personalization:v,analytics_storage:v,functionality_storage:v,personalization_storage:v});if(v==="granted"&&!window.__ga4Loaded){window.__ga4Loaded=1;var g=document.createElement("script");g.async=true;g.onload=function(){gtag("js",new Date());gtag("config","G-VWSWFQB71H",{"send_page_view":true,"anonymize_ip":true,"cookie_flags":"SameSite=None;Secure"});};g.src="https://www.googletagmanager.com/gtag/js?id=G-VWSWFQB71H";document.head.appendChild(g);}var el=document.getElementById("rgpd-banner-cnr");if(el)el.remove();}
function showBanner(){if(document.getElementById("rgpd-banner-cnr"))return;var b=document.createElement("div");b.id="rgpd-banner-cnr";b.setAttribute("role","dialog");b.setAttribute("aria-label","Consentimento de cookies");b.style.cssText="position:fixed;bottom:0;left:0;right:0;background:#1a1a2e;color:#fff;padding:14px 18px;display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap;font:14px/1.4 -apple-system,BlinkMacSystemFont,Segoe UI,Arial,sans-serif;z-index:999999;box-shadow:0 -2px 10px rgba(0,0,0,.3)";b.innerHTML="<div style=\\"flex:1;min-width:220px\\"><strong>Cookies e análise de utilização.</strong> Utilizamos cookies para analisar a utilização do site (Google Analytics) e melhorar o serviço. Pode aceitar ou recusar — a sua escolha é livre. <a href=\\"/politica-cookies\\" style=\\"color:#7dd3fc;text-decoration:underline;margin-left:4px\\">Política de cookies</a></div><div style=\\"display:flex;gap:10px;flex-shrink:0\\"><button id=\\"rgpd-accept-cnr\\" type=\\"button\\" style=\\"background:#1E5F8C;color:#fff;border:0;padding:10px 18px;border-radius:6px;font-weight:700;cursor:pointer;font-size:14px\\">Aceitar</button><button id=\\"rgpd-reject-cnr\\" type=\\"button\\" style=\\"background:#1E5F8C;color:#fff;border:0;padding:10px 18px;border-radius:6px;font-weight:700;cursor:pointer;font-size:14px\\">Recusar</button></div>";document.body.appendChild(b);document.getElementById("rgpd-accept-cnr").addEventListener("click",function(){applyChoice("granted");});document.getElementById("rgpd-reject-cnr").addEventListener("click",function(){applyChoice("denied");});}
function init(){setTimeout(showBanner,400);}
if(document.readyState==="loading"){document.addEventListener("DOMContentLoaded",init);}else{init();}
})();
</script>"""


def jsonld_plumber(name: str, area_name: str, is_concelho: bool) -> str:
    area = [{"@type": "AdministrativeArea", "name": f"Concelho de {area_name}"}]
    if not is_concelho:
        area.append({"@type": "City", "name": name})
    data = {
        "@context": "https://schema.org",
        "@type": "Plumber",
        "name": f"Norte Reparos — Canalizador {name}",
        "description": f"Canalizador em {name}. Preços de referência: 70 €/h + 30 € de deslocação em dias úteis (9h–18h); 100 €/h + 50 € à noite, fins de semana e feriados. Valores TTC, com orçamento escrito.",
        "telephone": "+351928484451",
        "areaServed": area,
        "priceRange": "€€",
        "sameAs": [SITE, "https://canalizador-urgente.pt", "https://eletricista-urgente.pt", "https://eletricista-norte-reparos.pt"],
    }
    return json.dumps(data, ensure_ascii=False)


def jsonld_service(name: str, area_name: str, is_concelho: bool) -> str:
    area = [{"@type": "AdministrativeArea", "name": f"Concelho de {area_name}"}]
    if not is_concelho:
        area.append({"@type": "City", "name": name})
    data = {
        "@context": "https://schema.org",
        "@type": "Service",
        "serviceType": "Canalizador",
        "name": f"Canalizador em {name}",
        "provider": {"@type": "Plumber", "name": "Norte Reparos", "telephone": "+351928484451"},
        "areaServed": area,
        "offers": {
            "@type": "Offer",
            "priceCurrency": "EUR",
            "description": "Deslocação 30 € em dias úteis (9h–18h) e 50 € à noite, fins de semana e feriados. Mão de obra 70 €/h ou 100 €/h, TTC. Orçamento escrito antes da intervenção.",
        },
    }
    return json.dumps(data, ensure_ascii=False)


def jsonld_faq(faqs) -> str:
    data = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in faqs
        ],
    }
    return json.dumps(data, ensure_ascii=False)


def jsonld_breadcrumb(items) -> str:
    data = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": name, "item": url}
            for i, (name, url) in enumerate(items)
        ],
    }
    return json.dumps(data, ensure_ascii=False)


def head(title: str, description: str, canonical: str, jsonld_blocks) -> str:
    blocks = "\n".join(f'<script type="application/ld+json">{b}</script>' for b in jsonld_blocks)
    return f"""<!DOCTYPE html>
<html lang="pt-PT"><head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{canonical}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{SITE}/og-image.png">
{HEAD_SCRIPTS}
{blocks}
<style>{CSS}</style>
</head>"""


def header() -> str:
    return f'<body><header><span class="brand">Canalizador · Norte Reparos</span><a class="phone" href="{PHONE_TEL}">{PHONE_DISPLAY}</a></header><main class="wrap">'


def footer() -> str:
    return f"""</main><footer class="footer">© 2026 Norte Reparos · Trás-os-Montes · Fatura com NIF · Seguro de responsabilidade civil profissional até 50.000 €, conforme as condições aplicáveis.<small>Preços TTC. A deslocação é única por saída. A disponibilidade é confirmada conforme a localização e a situação operacional.</small></footer>{BANNER}</body></html>"""


def price_block() -> str:
    return f"""<div class="transp"><h2>Preços de referência</h2>
<p>Dias úteis, 9h–18h: mão de obra <strong>{PRICE_DAY}</strong> + deslocação <strong>{TRAVEL_DAY}</strong>. Noite, fins de semana e feriados: mão de obra <strong>{PRICE_NIGHT}</strong> + deslocação <strong>{TRAVEL_NIGHT}</strong>. Valores TTC.</p>
<div class="price-grid"><div><strong>Dias úteis 9h–18h</strong><br>{PRICE_DAY} + deslocação {TRAVEL_DAY}</div><div><strong>Noite, fim de semana, feriado</strong><br>{PRICE_NIGHT} + deslocação {TRAVEL_NIGHT}</div></div>
<p>O orçamento é escrito antes de qualquer intervenção. Não há valores escondidos na fatura.</p></div>"""


def services_block() -> str:
    return """<div class="card"><h2>Serviços Norte Reparos</h2><div class="grid">
<div class="svc"><h3><a href="/deteccao-fugas">Deteção de fugas não destrutiva</a></h3><p>Deteção acústica, câmara endoscópica, fluoresceína e UV quando pertinente, detetor de humidade e ROLeak Aqua 3 Plus Set.</p></div>
<div class="svc"><h3><a href="/relatorio-seguradora">Relatório para seguradora</a></h3><p>Constatação, fotografias, localização, causa provável e recomendações. A aceitação depende da apólice.</p></div>
<div class="svc"><h3><a href="/desentupimento">Desentupimento</a></h3><p>Desobstrução com FlexShaft K9-102 e alta pressão, conforme o diagnóstico.</p></div>
<div class="svc"><h3><a href="/substituicao-esquentadores">Esquentadores e termoacumuladores</a></h3><p>Substituição de aparelhos elétricos e a gás, com verificação de ligação, ventilação e segurança.</p></div>
<div class="svc"><h3><a href="/assistencia-redes">Assistência a redes e seguradoras</a></h3><p>Prestação de assistência técnica no âmbito de redes de assistência e seguradoras, incluindo a AXA.</p></div>
<div class="svc"><h3><a href="/servicos">Todos os serviços</a></h3><p>Reparação de canalização, substituição de equipamentos, instalação e manutenção.</p></div>
</div></div>"""


def faq_block(faqs) -> str:
    rows = "\n".join(f'<p><strong style="color:#0a4d68">{esc(q)}</strong><br>{esc(a)}</p>' for q, a in faqs)
    return f'<div class="card"><h2>Perguntas frequentes</h2>{rows}</div>'


def cta_block(name: str) -> str:
    return f"""<div class="card" style="text-align:center;background:#0a4d68;color:#fff"><h2 style="color:#fff">Canalizador em {esc(name)}?</h2><a class="cta" href="{PHONE_TEL}">{PHONE_DISPLAY}</a><a class="cta wa" href="{WA}">WhatsApp</a><p>Orçamento escrito antes da intervenção. Fatura com NIF.</p></div>"""


def concelho_answer(c) -> str:
    return (f"A Norte Reparos presta serviço de canalizador em {c['name']}, em Trás-os-Montes. "
            f"A deslocação é de {TRAVEL_DAY} em dias úteis (9h–18h) e {TRAVEL_NIGHT} à noite, fins de semana e feriados. "
            f"A mão de obra é de {PRICE_DAY} ou {PRICE_NIGHT}, TTC, com orçamento por escrito antes de qualquer intervenção. {AVAILABILITY}")


def freguesia_answer(f) -> str:
    return (f"A Norte Reparos presta serviço de canalizador em {f['name']}, no concelho de {f['concelho_name']}, em Trás-os-Montes. "
            f"A deslocação é de {TRAVEL_DAY} em dias úteis (9h–18h) e {TRAVEL_NIGHT} à noite, fins de semana e feriados. "
            f"A mão de obra é de {PRICE_DAY} ou {PRICE_NIGHT}, TTC, com orçamento por escrito. {AVAILABILITY}")


def concelho_faqs(c, official) -> list[tuple[str, str]]:
    names = [f["name"] for f in official if f["concelho_slug"] == c["slug"]]
    sample = ", ".join(names[:8]) + (" e outras" if len(names) > 8 else "")
    return [
        (f"Quanto custa um canalizador em {c['name']}?", f"A deslocação é de {TRAVEL_DAY} em dias úteis (9h–18h) e {TRAVEL_NIGHT} à noite, fins de semana e feriados. A mão de obra é de {PRICE_DAY} ou {PRICE_NIGHT}, TTC. O orçamento é escrito antes da intervenção."),
        (f"Que freguesias de {c['name']} cobrem?", f"Servimos as freguesias do concelho, incluindo {sample}. A lista completa está nesta página. A disponibilidade é confirmada conforme a localização e a situação operacional."),
        ("Fazem deteção de fugas não destrutiva?", "Sim. Usamos deteção acústica, câmara endoscópica, fluoresceína e UV quando pertinente, detetor de humidade e ROLeak Aqua 3 Plus Set. O método é escolhido após a primeira avaliação."),
        ("Como pedir orçamento?", f"Ligue para {PHONE_DISPLAY} ou envie mensagem por WhatsApp com a morada e uma descrição do problema. O orçamento é escrito antes da intervenção."),
    ]


def freguesia_faqs(f) -> list[tuple[str, str]]:
    return [
        (f"Quanto custa um canalizador em {f['name']}?", f"A deslocação é de {TRAVEL_DAY} em dias úteis (9h–18h) e {TRAVEL_NIGHT} à noite, fins de semana e feriados. A mão de obra é de {PRICE_DAY} ou {PRICE_NIGHT}, TTC. O orçamento é escrito antes da intervenção."),
        (f"Cobrem {f['name']} e as freguesias vizinhas?", f"Sim. Trabalhamos em {f['name']} e no concelho de {f['concelho_name']}. A disponibilidade é confirmada conforme a localização e a situação operacional."),
        ("Fazem deteção de fugas não destrutiva?", "Sim. Usamos deteção acústica, câmara endoscópica, fluoresceína e UV quando pertinente, detetor de humidade e ROLeak Aqua 3 Plus Set. O método é escolhido após a primeira avaliação."),
        ("Como pedir orçamento?", f"Ligue para {PHONE_DISPLAY} ou envie mensagem por WhatsApp com a morada e uma descrição do problema. O orçamento é escrito antes da intervenção."),
    ]


def link_or_text(slug: str, label: str, existing: set[str], href_prefix: str = "/canalizador-") -> str:
    if slug in existing:
        return f'<li><a href="{href_prefix}{slug}">{esc(label)}</a></li>'
    return f"<li>{esc(label)}</li>"


UF_PREFIXES = (
    "União das freguesias de ",
    "União das freguesias das ",
    "União de freguesias de ",
    "União de freguesias das ",
    "União das Freguesias de ",
    "União das Freguesias das ",
)


def page_title(name: str, concelho: str) -> str:
    """Título com no máximo 65 caracteres (abrevia União de freguesias)."""
    n = name
    for prefix in UF_PREFIXES:
        if n.startswith(prefix):
            n = n[len(prefix):]
            break
    n = re.sub(r"\s*\(União (das )?freguesias? de [^)]*\)$", "", n)
    candidates = []
    if concelho:
        candidates = [f"Canalizador em {n} ({concelho})", f"Canalizador {n} ({concelho})", f"Canalizador em {n}"]
    else:
        candidates = [f"Canalizador em {n}"]
    for t in candidates:
        if len(t) <= 65:
            return t
    base = n.split(",")[0].split(" (")[0].strip()
    short = [f"Canalizador em {base} ({concelho})", f"Canalizador em {base}"] if concelho else [f"Canalizador em {base}"]
    for t in short:
        if len(t) <= 65:
            return t
    return t[:65].rsplit(" ", 1)[0]


def freguesia_description(f) -> str:
    """Meta description <= 158 caracteres, telefone completo visível cedo."""
    n = f["name"]
    for prefix in UF_PREFIXES:
        if n.startswith(prefix):
            n = n[len(prefix):]
            break
    n = re.sub(r"\s*\(União (das )?freguesias? de [^)]*\)$", "", n).strip()
    phone = "Ligue 928 484 451."
    candidates = [
        f"Canalizador em {n}, {f['concelho_name']}: {phone} Deslocação 30 €/50 €, mão de obra 70/100 €/h TTC, orçamento por escrito.",
        f"Canalizador em {n}: {phone} Deslocação 30 €/50 €, mão de obra 70/100 €/h TTC, orçamento por escrito.",
        f"Canalizador em {n}: {phone} Deslocação 30 €/50 €, mão de obra 70/100 €/h TTC.",
        f"Canalizador em {n}: {phone} Deslocação 30 €/50 €.",
    ]
    for d in candidates:
        if len(d) <= 158:
            return d
    return candidates[-1]


def concelho_page(c, official, localities, existing_slugs) -> str:
    canonical = f"{SITE}/canalizador-{c['slug']}"
    local = LOCAL_VILLES.get(c["slug"])
    title = local["title"] if local else page_title(c["name"], "")
    description = local["description"] if local else (
        f"Canalizador em {c['name']}: deslocação {TRAVEL_DAY} ou {TRAVEL_NIGHT}, mão de obra {PRICE_DAY} ou {PRICE_NIGHT}, TTC. "
        f"Orçamento por escrito. Ligue {PHONE_DISPLAY}.")
    faqs = concelho_faqs(c, official)
    if local:
        faqs = faqs + [tuple(f) for f in local["faqs"]]
    local_html = ""
    if local:
        paras = "".join(f"<p>{esc(p)}</p>" for p in local["local_paragraphs"])
        reperes = "".join(f"<li>{esc(r)}</li>" for r in local["reperes"])
        local_html = (f'<div class="card"><h2>{esc(local["local_title"])}</h2>{paras}'
                      f'<p><strong>Referências locais:</strong></p><ul class="links">{reperes}</ul></div>')
    rows = []
    for f in official:
        if f["concelho_slug"] != c["slug"]:
            continue
        if f["slug"] in GONE:
            rows.append(f'<li>{esc(f["name"])} (fora da zona de serviço)</li>')
            continue
        if f["page_kind"] == "concelho":
            rows.append(f'<li><a href="/canalizador-{c["slug"]}">{esc(f["name"])} (sede do concelho)</a></li>')
        else:
            rows.append(link_or_text(f["slug"], f["name"], existing_slugs))
    loc_rows = []
    for l in localities.values():
        if l["concelho_slug"] == c["slug"]:
            loc_rows.append(f'<li><a href="/canalizador-{l["slug"]}">{esc(l["name"])}</a></li>')
    loc_html = ""
    if loc_rows:
        loc_html = f'<div class="card"><h2>Localidades com página própria</h2><p>Estas localidades pertencem ao concelho de {esc(c["name"])} e têm página de serviço própria.</p><ul class="links">{"".join(loc_rows)}</ul></div>'
    body = f"""{header()}
<h1>Canalizador em {esc(c['name'])}</h1>
<div class="answer">{esc(concelho_answer(c))}</div>
{price_block()}{local_html}
{services_block()}
<div class="card"><h2>Freguesias servidas em {esc(c['name'])}</h2><p>O concelho tem {len(rows)} freguesias na base oficial. Quando existe página própria, o nome está ligado; as restantes são servidas a partir desta página.</p><ul class="links">{"".join(rows)}</ul></div>
{loc_html}
{faq_block(faqs)}
{cta_block(c['name'])}
{footer()}"""
    jsonld = [
        jsonld_plumber(c["name"], c["name"], True),
        jsonld_service(c["name"], c["name"], True),
        jsonld_faq(faqs),
        jsonld_breadcrumb([("Início", SITE + "/"), ("Canalizador", SITE + "/servicos"), (c["name"], canonical)]),
    ]
    return head(title, description, canonical, jsonld) + body


def freguesia_page(f, c, official, existing_slugs) -> str:
    canonical = f"{SITE}/canalizador-{f['slug']}"
    title = page_title(f["name"], f["concelho_name"])
    description = freguesia_description(f)
    faqs = freguesia_faqs(f)
    siblings = [x for x in official if x["concelho_slug"] == f["concelho_slug"] and x["slug"] != f["slug"]]
    sib_rows = "".join(link_or_text(x["slug"], x["name"], existing_slugs) for x in siblings[:8])
    service_links = []
    for prefix, label in [("busca-de-fuga-", "Busca de fuga"), ("canalizador-desentupimento-", "Desentupimento"), ("desentupimento-", "Desentupimento"), ("caldeira-", "Caldeira")]:
        if (PUBLIC / f"{prefix}{f['slug']}.html").exists():
            service_links.append(f'<li><a href="/{prefix}{f["slug"]}">{label} em {esc(f["name"])}</a></li>')
    service_html = ""
    if service_links:
        service_html = f'<div class="card"><h2>Serviços em {esc(f["name"])}</h2><ul class="links">{"".join(service_links)}</ul></div>'
    body = f"""{header()}
<h1>Canalizador em {esc(f['name'])} ({esc(f['concelho_name'])})</h1>
<div class="answer">{esc(freguesia_answer(f))}</div>
{price_block()}
{services_block()}
{service_html}
<div class="card"><h2>Outras freguesias de {esc(f['concelho_name'])}</h2><p>Servimos todo o concelho. Algumas freguesias próximas:</p><ul class="links">{sib_rows}</ul><p style="margin-top:.6rem"><a href="/canalizador-{f['concelho_slug']}">Ver a página do concelho de {esc(f['concelho_name'])}</a></p></div>
{faq_block(faqs)}
{cta_block(f['name'])}
<p class="src">Concelho: {esc(f['concelho_name'])}.</p>
{footer()}"""
    jsonld = [
        jsonld_plumber(f["name"], f["concelho_name"], False),
        jsonld_service(f["name"], f["concelho_name"], False),
        jsonld_faq(faqs),
        jsonld_breadcrumb([("Início", SITE + "/"), (f["concelho_name"], f"{SITE}/canalizador-{f['concelho_slug']}"), (f["name"], canonical)]),
    ]
    return head(title, description, canonical, jsonld) + body


def pillar_page(p) -> str:
    canonical = f"{SITE}/{p['slug']}"
    sections = "".join(f'<div class="card"><h2>{esc(h)}</h2><p>{esc(t)}</p></div>' for h, t in p["sections"])
    body = f"""{header()}
<h1>{esc(p['h1'])}</h1>
<div class="answer">{esc(p['answer'])}</div>
{price_block()}
{sections}
{faq_block(p['faqs'])}
{cta_block(p['h1'])}
<p class="src">Serviço Norte Reparos em Trás-os-Montes. Preços TTC. Fatura com NIF. Seguro de responsabilidade civil profissional até 50.000 €, conforme as condições aplicáveis.</p>
{footer()}"""
    jsonld = [
        jsonld_service(p["h1"], "Trás-os-Montes", True).replace("Concelho de Trás-os-Montes", "Trás-os-Montes"),
        jsonld_faq(p["faqs"]),
        jsonld_breadcrumb([("Início", SITE + "/"), ("Serviços", SITE + "/servicos"), (p["h1"], canonical)]),
    ]
    return head(p["title"], p["description"], canonical, jsonld) + body


def generate_pages(concelhos, freguesias):
    pages, localities, official = build_page_sets(concelhos, freguesias)
    c_by_slug = concelho_map(concelhos)
    existing_slugs = set(pages) | set(localities)
    written = []
    # Concelho pages
    for c in concelhos:
        if c["slug"] in ALIASED:
            continue
        content = concelho_page(c, official[c["slug"]], localities, existing_slugs)
        path = PUBLIC / f"canalizador-{c['slug']}.html"
        path.write_text(content, encoding="utf-8")
        written.append(path)
    # Freguesia pages (official, priority_110)
    for slug, f in sorted(pages.items()):
        c = c_by_slug[f["concelho_slug"]]
        content = freguesia_page(f, c, official[f["concelho_slug"]], existing_slugs)
        path = PUBLIC / f"canalizador-{slug}.html"
        path.write_text(content, encoding="utf-8")
        written.append(path)
    # Localities (the 33 existing pages that are not official freguesia pages)
    for slug, l in sorted(localities.items()):
        c = c_by_slug[l["concelho_slug"]]
        content = freguesia_page(l, c, official[l["concelho_slug"]], existing_slugs)
        path = PUBLIC / f"canalizador-{slug}.html"
        path.write_text(content, encoding="utf-8")
        written.append(path)
    # Pillars
    for p in PILLARS:
        path = PUBLIC / f"{p['slug']}.html"
        path.write_text(pillar_page(p), encoding="utf-8")
        written.append(path)
    return pages, localities, written


def expected_urls(concelhos, pages, localities):
    urls = []
    for c in concelhos:
        if c["slug"] in ALIASED:
            continue
        urls.append(f"{SITE}/canalizador-{c['slug']}")
    for slug in pages:
        urls.append(f"{SITE}/canalizador-{slug}")
    for slug in localities:
        urls.append(f"{SITE}/canalizador-{slug}")
    for p in PILLARS:
        urls.append(f"{SITE}/{p['slug']}")
    return urls


def sitemap_urls(concelhos, pages, localities):
    core = {line.strip().rstrip("/") for line in CORE_URLS.read_text(encoding="utf-8").splitlines() if line.strip()}
    return [u for u in expected_urls(concelhos, pages, localities) if u.rstrip("/") in core]


def update_sitemap(concelhos, pages, localities):
    text = SITEMAP.read_text(encoding="utf-8")
    gone_urls = {f"{SITE}/canalizador-{slug}" for slug in GONE} | {f"{SITE}/canalizador-{slug}.html" for slug in GONE}
    gone_urls |= {f"{SITE}/canalizador-{slug}" for slug in ALIASED}

    def repl(match):
        block = match.group(0)
        loc = re.search(r"<loc>(.*?)</loc>", block, re.S)
        if loc and loc.group(1).strip() in gone_urls:
            return ""
        return block

    text = re.sub(r"<url>.*?</url>", repl, text, flags=re.S)
    existing = set(re.findall(r"<loc>(.*?)</loc>", text, re.S))
    additions = []
    for url in sitemap_urls(concelhos, pages, localities):
        if url in existing:
            continue
        priority = "0.7" if url.endswith(tuple(p["slug"] for p in PILLARS)) else ("0.6" if url.count("/") == 4 else "0.5")
        additions.append(f"<url><loc>{url}</loc><lastmod>{TODAY}</lastmod><priority>{priority}</priority></url>")
        existing.add(url)
    if additions:
        text = text.replace("</urlset>", "\n".join(additions) + "\n</urlset>")
    SITEMAP.write_text(text, encoding="utf-8")
    return len(additions), len(gone_urls)


def update_indexnow(concelhos, pages, localities):
    lines = [line.strip() for line in INDEXNOW.read_text(encoding="utf-8").splitlines() if line.strip()]
    gone = {f"{SITE}/canalizador-{slug}" for slug in GONE}
    gone |= {f"{SITE}/canalizador-{slug}" for slug in ALIASED}
    kept = [line for line in lines if line not in gone and not any(line.startswith(g + "?") for g in gone)]
    existing = set(kept)
    for url in expected_urls(concelhos, pages, localities):
        if url not in existing:
            kept.append(url)
            existing.add(url)
    INDEXNOW.write_text("\n".join(kept) + "\n", encoding="utf-8")
    return len(kept)


def update_vercel(concelhos, pages, localities):
    data = load_json(VERCEL)
    redirects = data.get("redirects", [])
    gone_paths = {f"/canalizador-{slug}" for slug in GONE} | {f"/canalizador-{slug}.html" for slug in GONE}
    expected_paths = (
        {f"/canalizador-{c['slug']}" for c in concelhos}
        | {f"/canalizador-{slug}" for slug in pages}
        | {f"/canalizador-{slug}" for slug in localities}
        | {f"/{p['slug']}" for p in PILLARS}
    )
    cleaned = []
    for r in redirects:
        src = r.get("source", "")
        dst = r.get("destination", "")
        # A stale 410 must not block a page that is now generated (e.g. Queiriz,
        # a Fornos de Algodres freguesia that re-entered the coverage zone).
        if r.get("statusCode") == 410 and src.removesuffix(".html") in expected_paths:
            continue
        if src in gone_paths:
            continue
        if dst in gone_paths:
            # A redirect that pointed to a removed page becomes a 410 on its source.
            cleaned.append({"source": src, "destination": "/", "statusCode": 410})
            continue
        cleaned.append(r)
    rules = []
    for slug in GONE:
        rules.append({"source": f"/canalizador-{slug}", "destination": "/", "statusCode": 410})
        rules.append({"source": f"/canalizador-{slug}.html", "destination": "/", "statusCode": 410})
    alias_rules = []
    for slug, target in ALIASED.items():
        alias_rules.append({"source": f"/canalizador-{slug}", "destination": f"/canalizador-{target}", "statusCode": 301})
        alias_rules.append({"source": f"/canalizador-{slug}.html", "destination": f"/canalizador-{target}", "statusCode": 301})
    # Remove any pre-existing 301/410 rule for the same sources to stay idempotent.
    rule_sources = {r["source"] for r in alias_rules + rules}
    cleaned = [r for r in cleaned if not (r.get("statusCode") in (301, 410) and r.get("source") in rule_sources)]
    data["redirects"] = alias_rules + rules + cleaned
    VERCEL.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return len(rules)


def check(concelhos, freguesias):
    errors = []
    pages, localities, official = build_page_sets(concelhos, freguesias)
    c_by_slug = concelho_map(concelhos)
    expected = []
    for c in concelhos:
        if c["slug"] in ALIASED:
            continue
        expected.append(PUBLIC / f"canalizador-{c['slug']}.html")
    for slug in pages:
        expected.append(PUBLIC / f"canalizador-{slug}.html")
    for slug in localities:
        expected.append(PUBLIC / f"canalizador-{slug}.html")
    for p in PILLARS:
        expected.append(PUBLIC / f"{p['slug']}.html")
    for path in expected:
        if not path.exists():
            errors.append(f"missing {path.name}")
            continue
        text = path.read_text(encoding="utf-8")
        if "<h1>" not in text:
            errors.append(f"no h1 {path.name}")
        if 'application/ld+json' not in text:
            errors.append(f"no jsonld {path.name}")
        low = text.lower().replace(AVAILABILITY_OK, "")
        for bad in ["24h", "Canalizador urgente", "raio", "g\u00e1s tra\u00e7ador"]:
            if bad.lower() in low:
                errors.append(f"forbidden {bad!r} in {path.name}")
    for slug in GONE:
        path = PUBLIC / f"canalizador-{slug}.html"
        if path.exists():
            errors.append(f"GONE still exists {path.name}")
    sitemap = SITEMAP.read_text(encoding="utf-8")
    for slug in GONE:
        if f"/canalizador-{slug}<" in sitemap or f"/canalizador-{slug}.html" in sitemap:
            errors.append(f"GONE in sitemap {slug}")
    for url in sitemap_urls(concelhos, pages, localities):
        if url not in sitemap:
            errors.append(f"missing sitemap {url}")
    vercel = load_json(VERCEL)
    for slug in GONE:
        found = any(r.get("source") == f"/canalizador-{slug}" and r.get("statusCode") == 410 and r.get("destination") == "/" for r in vercel.get("redirects", []))
        if not found:
            errors.append(f"no 410 {slug}")
    for slug, target in ALIASED.items():
        found = any(r.get("source") == f"/canalizador-{slug}" and r.get("statusCode") == 301 and r.get("destination") == f"/canalizador-{target}" for r in vercel.get("redirects", []))
        if not found:
            errors.append(f"no 301 {slug} -> {target}")
    for path in [PUBLIC / "zona-intervencao.html", PUBLIC / "zonas.html", PUBLIC / "zonas-e-precos.html", PUBLIC / "zonas-deslocacao.html", PUBLIC / "areas-atuacao.html", PUBLIC / "404.html"]:
        if path.exists():
            text = path.read_text(encoding="utf-8")
            if "raio" in text.lower():
                errors.append(f"raio in {path.name}")
            if "24h" in text.lower().replace(AVAILABILITY_OK, ""):
                errors.append(f"24h in {path.name}")
    if errors:
        print("CHECK_FAILED")
        for e in errors[:80]:
            print("-", e)
        return 1
    print("CHECK_OK")
    print(f"pages={len(expected)} concelhos={len(concelhos)} freguesias={len(freguesias)} official_pages={len(pages)} localities={len(localities)} gone={len(GONE)}")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    concelhos = load_json(DATA / "concelhos.json")
    freguesias = load_json(DATA / "freguesias.json")
    if args.check:
        return check(concelhos, freguesias)
    pages, localities, written = generate_pages(concelhos, freguesias)
    added, gone_count = update_sitemap(concelhos, pages, localities)
    index_count = update_indexnow(concelhos, pages, localities)
    rules = update_vercel(concelhos, pages, localities)
    print(f"WRITE_OK pages={len(written)} official_pages={len(pages)} localities={len(localities)} sitemap_added={added} gone={gone_count} indexnow={index_count} 410_rules={rules}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
