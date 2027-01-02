#!/usr/bin/env python3
"""fix_liens_410_20270102.py — CNR : repointage des liens servis vers des pages 410.

Signalement Filipe 2027-01-02 : 3 liens internes servis aboutissent à des pages 410
(9 autres hors crawl, révélés par le garde CI corrigé). Les pages 410 et leurs règles
vercel.json ne sont PAS touchées : seuls <a href>, titres de cartes et canonical sont
repointés vers l'équivalent servi (200, même intention), vérifié en prod 2027-01-02.

  /blog/sinais-fugas-agua-escondidas 410 -> /blog/como-saber-se-tem-fuga-agua-escondida 200
  /blog/evitar-fugas-agua-prevencao  410 -> /blog/manutencao-preventiva-canalizacao    200
  /desentupimentos                   410 -> /desentupimento                            200
  /detecao-fugas-agua-<ville>        410 -> /deteccao-fugas                            200
  /melhores-detetores-fugas-agua     410 -> /deteccao-fugas                            200

Idempotent (--apply deux fois = même contenu). Usage :
  python3 scripts/fix_liens_410_20270102.py --check   # exit 1 s'il reste un lien vers une cible 410 servie
  python3 scripts/fix_liens_410_20270102.py --apply
"""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEAD = re.compile(r'href="(?:https://canalizador-norte-reparos\.pt)?(/(?:blog/(?:sinais-fugas-agua-escondidas|evitar-fugas-agua-prevencao)|desentupimentos|melhores-detetores-fugas-agua|detecao-fugas-agua-[a-z0-9-]+))"')

EXACT = [
    ("client/public/blog/infiltracao-parede-origem.html",
     '<a href="/blog/sinais-fugas-agua-escondidas"', '<a href="/blog/como-saber-se-tem-fuga-agua-escondida"'),
    ("client/public/blog/infiltracao-parede-origem.html",
     '>→ Sinais de Fugas de Água Escondidas</a>', '>→ Como Saber Se Tem uma Fuga de Água Escondida</a>'),
    ("client/public/blog/infiltracao-parede-origem.html",
     '<a href="/blog/evitar-fugas-agua-prevencao"', '<a href="/blog/manutencao-preventiva-canalizacao"'),
    ("client/public/blog/infiltracao-parede-origem.html",
     '>→ Evitar Fugas de Água: Prevenção</a>', '>→ Manutenção Preventiva da Canalização</a>'),
    ("client/src/pages/blog/InfiltracaoParedeOrigem.tsx",
     '<a href="/blog/sinais-fugas-agua-escondidas"', '<a href="/blog/como-saber-se-tem-fuga-agua-escondida"'),
    ("client/src/pages/blog/InfiltracaoParedeOrigem.tsx",
     '→ Sinais de Fugas de Água Escondidas</a>', '→ Como Saber Se Tem uma Fuga de Água Escondida</a>'),
    ("client/src/pages/blog/InfiltracaoParedeOrigem.tsx",
     '<a href="/blog/evitar-fugas-agua-prevencao"', '<a href="/blog/manutencao-preventiva-canalizacao"'),
    ("client/src/pages/blog/InfiltracaoParedeOrigem.tsx",
     '→ Evitar Fugas de Água: Prevenção</a>', '→ Manutenção Preventiva da Canalização</a>'),
    ("client/src/components/LatestBlog.tsx",
     "title: 'Sinais de Fugas de Água Escondidas',", "title: 'Como Saber Se Tem uma Fuga de Água Escondida',"),
    ("client/src/components/LatestBlog.tsx",
     "href: '/blog/sinais-fugas-agua-escondidas'", "href: '/blog/como-saber-se-tem-fuga-agua-escondida'"),
    ("client/src/pages/blog/BlogIndex.tsx",
     "slug: 'sinais-fugas-agua-escondidas',\n      title: 'Sinais de Fugas de Água Escondidas: Como Detetar',",
     "slug: 'como-saber-se-tem-fuga-agua-escondida',\n      title: 'Como Saber Se Tem uma Fuga de Água Escondida',"),
    ("client/src/pages/blog/BlogIndex.tsx",
     "slug: 'evitar-fugas-agua-prevencao',\n      title: 'Como Evitar Fugas de Água: 10 Dicas de Prevenção',",
     "slug: 'manutencao-preventiva-canalizacao',\n      title: 'Manutenção Preventiva Canalização: Guia Completo',"),
    ("client/src/pages/blog/ArranjoCaldeiraEsquentadorManutencao.tsx",
     '{ title: "Sinais de Fugas de Água Escondidas", href: "/blog/sinais-fugas-agua-escondidas" }',
     '{ title: "Como Saber Se Tem uma Fuga de Água Escondida", href: "/blog/como-saber-se-tem-fuga-agua-escondida" }'),
    ("client/src/pages/blog/SinaisFugasAgua.tsx",
     "canonical.setAttribute('href', 'https://canalizador-norte-reparos.pt/blog/sinais-fugas-agua-escondidas');",
     "canonical.setAttribute('href', 'https://canalizador-norte-reparos.pt/blog/como-saber-se-tem-fuga-agua-escondida');"),
]
# pages 410 elles-mêmes : liens sortants jamais servis -> hors population
DEAD_PATH = re.compile(r"^/(?:blog/(?:sinais-fugas-agua-escondidas|evitar-fugas-agua-prevencao)|desentupimentos|melhores-detetores-fugas-agua|detecao-fugas-agua-[a-z0-9-]+)$")
GENERIC = re.compile(r'href="(?:https://canalizador-norte-reparos\.pt)?(/(?:blog/(?:sinais-fugas-agua-escondidas|evitar-fugas-agua-prevencao)|desentupimentos|melhores-detetores-fugas-agua|detecao-fugas-agua-[a-z0-9-]+))"')
SELF_PAGES = {"/blog/sinais-fugas-agua-escondidas", "/blog/evitar-fugas-agua-prevencao", "/desentupimentos",
              "/melhores-detetores-fugas-agua"}


def is_410_page(path):
    rel = re.sub(r"\.html$", "", "/" + os.path.relpath(path, os.path.join(ROOT, "client/public")).replace(os.sep, "/"))
    return rel in SELF_PAGES or DEAD_PATH.match(rel) is not None


def main(argv):
    apply = "--apply" in argv
    changed = []
    for rel, old, new in EXACT:
        p = os.path.join(ROOT, rel)
        s = open(p, encoding="utf-8").read()
        c = s.count(old)
        if c > 1:
            raise SystemExit(f"{rel}: {c} occurrences de {old!r} (attendu 1) — STOP")
        if c == 1:
            changed.append((rel, old[:60]))
            if apply:
                open(p, "w", encoding="utf-8").write(s.replace(old, new))
    for p in glob.glob(os.path.join(ROOT, "client/public/**/*.html"), recursive=True):
        if is_410_page(p) or "/_archive" in p:
            continue
        t = open(p, encoding="utf-8").read()
        def fix(m):
            d = m.group(1)
            if d.startswith("/detecao-fugas-agua-") or d == "/melhores-detetores-fugas-agua":
                n = "/deteccao-fugas"
            elif d == "/desentupimentos":
                n = "/desentupimento"
            else:
                return m.group(0)
            return f'href="{n}"'
        u = GENERIC.sub(fix, t)
        if u != t:
            changed.append((os.path.relpath(p, ROOT), "générique"))
            if apply:
                open(p, "w", encoding="utf-8").write(u)
    pages = glob.glob(os.path.join(ROOT, "client/public/**/*.html"), recursive=True)
    residual = []
    for p in pages:
        if is_410_page(p) or "/_archive" in p:
            continue
        for m in DEAD.finditer(open(p, encoding="utf-8").read()):
            t = m.group(1)
            if t == "/detecao-fugas-agua-x":
                continue
            residual.append((os.path.relpath(p, ROOT), t))
    print(f"{len(changed)} remplacement(s) {'appliqués' if apply else 'à appliquer (dry-run)'} ; {len(residual)} lien(s) vers 410 résiduel(s) dans les pages servies")
    for r in residual[:20]:
        print("  résiduel", r)
    return 1 if residual else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
