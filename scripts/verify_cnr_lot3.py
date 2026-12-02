#!/usr/bin/env python3
"""Vérifie les meta descriptions CNR : plage [111,158], dups hors pages redirigées."""
import collections
import json
import os
import re
import urllib.parse

PUB = os.path.join(os.path.dirname(__file__), "..", "client", "public")
PUB = os.path.abspath(PUB)
SKIP = {"admin/preview-carte.html", "admin/index.html", "admin/track.html", "maintenance.html"}

v = json.load(open(os.path.join(os.path.dirname(__file__), "..", "vercel.json"), encoding="utf-8"))
red = {urllib.parse.unquote(r["source"]).lstrip("/") for r in v["redirects"]}

lens = []
miss = []
out = []
descs = collections.defaultdict(list)
for root, _, fs in os.walk(PUB):
    for f in fs:
        if not f.endswith(".html"):
            continue
        path = os.path.join(root, f)
        rel = os.path.relpath(path, PUB)
        if rel in SKIP:
            continue
        s = open(path, encoding="utf-8").read()
        m = re.search(r'<meta\s+name="description"\s+content="([^"]*)"', s, re.I)
        if not m:
            miss.append(rel)
            continue
        d = m.group(1)
        lens.append(len(d))
        if not 111 <= len(d) <= 158:
            out.append((rel, len(d)))
        if rel[:-5] not in red:
            descs[d].append(rel[:-5])

dups = {d: vs for d, vs in descs.items() if len(vs) > 1}
print("pages:", len(lens) + len(miss), "| manquantes:", len(miss), miss[:5])
print("hors plage [111,158]:", len(out), out[:8])
print("min", min(lens), "max", max(lens))
print("descriptions dupliquees (pages non redirigees):", len(dups), "groupes,", sum(len(x) for x in dups.values()), "pages")
for d, vs in sorted(dups.items(), key=lambda x: -len(x[1]))[:10]:
    print(f"  {len(vs)}x {vs} | {d[:90]}")
