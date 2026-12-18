#!/usr/bin/env python3
"""Lot D pages internes CNR (2026-12-18, GO Filipe « GO lot D »).

Ajoute <link rel="stylesheet" href="/enr-look.css"> juste avant </head> dans les pages
statiques du sitemap hors lots A (socles), B (styles.css) et C (concelhos). Les trois
piliers reçoivent le lien par scripts/prerender-piliers-cnr.mjs. Idempotent.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LINK = '<link rel="stylesheet" href="/enr-look.css">'
PILIERS = {"canalizador-distrito-de-braganca.html", "canalizador-canalizacao-nova-macedo-de-cavaleiros.html",
           "canalizacao-mirandela.html"}
PAGES = [l.strip() for l in (ROOT / "scripts/enr-look-pages-20261218.txt").read_text().splitlines() if l.strip()]

changed = 0
for rel in PAGES:
    p = ROOT / rel
    if p.name in PILIERS:
        continue
    h = p.read_text(encoding="utf-8")
    if LINK in h:
        continue
    if h.count("</head>") != 1:
        sys.exit(f"</head> absent ou multiple : {rel}")
    p.write_text(h.replace("</head>", LINK + "</head>"), encoding="utf-8")
    changed += 1
print(f"changed {changed}/{len(PAGES)}")
