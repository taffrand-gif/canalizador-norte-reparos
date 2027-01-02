#!/usr/bin/env python3
"""CNR — map des href SPA sûrs (service × ville CITIES) -> client/src/data/prerenderedLinks.ts.

Le SPA (ServiceHub, RelatedServices) ne doit lier que des cibles 200 : depuis #837
toute route non servie (pas de .html, pas de rewrite) renvoie 404. Pour chaque
service de SERVICES_NORTE_REPAROS et chaque ville de CITIES (shared/serviceConfig.ts) :
  1. /<service>-<slug>   si 200 (page service-ville prérendue) ;
  2. sinon /canalizador-<slug> si 200 (page ville) ;
  3. sinon la combinaison est omise (pas de lien).
Statut = modèle de scripts/ci/check_links.py (vercel.json + cleanUrls + rewrites +
shell SPA App.tsx + NFC).

Usage:
  python3 -I scripts/gen-prerendered-links-cnr.py           # écrit le fichier
  python3 -I scripts/gen-prerendered-links-cnr.py --check   # exit 1 si dérive (CI)
  python3 -I scripts/gen-prerendered-links-cnr.py --selftest
Exit: 0 OK, 1 dérive (--check), 2 erreur.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts", "ci"))
from check_links import SERVED_ROOT, Vercel, vercel_files  # noqa: E402

OUT = os.path.join("client", "src", "data", "prerenderedLinks.ts")
# Segments tronqués des pages service-ville prérendues (<service>-macedo, -alfandega…).
# Seuls les hrefs 200 du modèle sont retenus : un alias mort est simplement ignoré.
CITY_ALIAS = {
    "macedo-de-cavaleiros": ("macedo",),
    "alfandega-da-fe": ("alfandega",),
    "miranda-do-douro": ("miranda-douro",),
    "torre-de-moncorvo": ("torre-moncorvo",),
}
OBJ_RX = re.compile(r"\{\s*name:\s*'([^']+)',\s*slug:\s*'([^']+)'[^{}]*\}")
SVC_RX = re.compile(r"\{\s*id:\s*'[^']*',\s*slug:\s*'([^']+)'|\{\s*slug:\s*'([^']+)'")


def cities(root=ROOT):
    s = open(os.path.join(root, "shared", "serviceConfig.ts"), encoding="utf-8").read()
    s = s[s.index("export const CITIES"):]
    return [(slug, "parentCity" in block) for block in
            (m.group(0) for m in OBJ_RX.finditer(s))
            for slug in [re.search(r"slug:\s*'([^']+)'", block).group(1)]]


def services(root=ROOT):
    s = open(os.path.join(root, "shared", "cityServiceMatrix.ts"), encoding="utf-8").read()
    s = s[s.index("export const SERVICES_NORTE_REPAROS"):]
    end = s.find("\n];")
    s = s[:end if end > 0 else len(s)]
    return [m.group(1) or m.group(2) for m in SVC_RX.finditer(s)]


def build(root=ROOT):
    base = os.path.join(root, SERVED_ROOT)
    served = ["client/public/" + os.path.relpath(os.path.join(dp, fn), base).replace(os.sep, "/")
              for dp, _dn, fns in os.walk(base) for fn in fns]
    v = Vercel(root, vercel_files(served))
    out = {}
    for svc in services(root):
        row = {}
        for slug, _ in cities(root):
            cands = [f"/{svc}-{slug}"] + [f"/{svc}-{a}" for a in CITY_ALIAS.get(slug, ())]
            for href in cands + [f"/canalizador-{slug}"]:
                if v.resolve(href)[1] == 200:
                    row[slug] = href
                    break
        if row:
            out[svc] = row
    return out


def render(map_):
    lines = [
        "// Généré par scripts/gen-prerendered-links-cnr.py — NE PAS ÉDITER.",
        "// href SPA sûrs (cible 200 au modèle Vercel de scripts/ci/check_links.py) :",
        "// page service-ville prérendue, sinon page ville ; combinaison omise si aucune.",
        "// Parité vérifiée en CI : python3 -I scripts/gen-prerendered-links-cnr.py --check",
        "export const SERVICE_CITY_HREF: Record<string, Record<string, string>> = {",
    ]
    for svc, row in map_.items():
        lines.append(f"  '{svc}': {{")
        for slug, href in row.items():
            lines.append(f"    '{slug}': '{href}',")
        lines.append("  },")
    lines.append("};")
    lines.append("")
    return "\n".join(lines)


def main(argv):
    root = ROOT
    if "--root" in argv:
        root = os.path.abspath(argv[argv.index("--root") + 1])
    if "--selftest" in argv:
        return selftest()
    m = build(root)
    text = render(m)
    path = os.path.join(root, OUT)
    n_city_svc = sum(len(r) for r in m.values())
    if "--check" in argv:
        cur = open(path, encoding="utf-8").read() if os.path.exists(path) else ""
        if cur != text:
            print(f"gen-prerendered-links: DÉRIVE — régénérer : python3 -I {OUT} -> {path}")
            return 1
        print(f"gen-prerendered-links: à jour ({n_city_svc} combinaisons, {len(m)} services)")
        return 0
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"gen-prerendered-links: écrit {n_city_svc} combinaisons, {len(m)} services -> {path}")
    return 0


def selftest():
    import json
    import shutil
    import subprocess
    import tempfile
    d = tempfile.mkdtemp()
    P = os.path.join(d, SERVED_ROOT)
    os.makedirs(P)
    for f in ("canalizador-braganca.html", "fugas-agua-braganca.html", "canalizador-chaves.html"):
        open(os.path.join(P, f), "w").write("x")
    os.makedirs(os.path.join(d, "shared"))
    open(os.path.join(d, "shared", "serviceConfig.ts"), "w").write(
        "export const CITIES = [\n { name: 'Bragança', slug: 'braganca', district: 'B'},\n"
        " { name: 'Chaves', slug: 'chaves', district: 'V'},\n"
        " { name: 'Izeda', slug: 'izeda', district: 'B', parentCity: 'Bragança' },\n];\n")
    open(os.path.join(d, "shared", "cityServiceMatrix.ts"), "w").write(
        "export const SERVICES_NORTE_REPAROS = [\n { id: 'a', slug: 'fugas-agua' },\n"
        " { id: 'b', slug: 'casas-banho' },\n];\n")
    open(os.path.join(d, "vercel.json"), "w").write(json.dumps({"cleanUrls": True, "rewrites": [
        {"source": "/fugas-agua-:city", "destination": "/fugas-agua-:city.html"},
        {"source": "/canalizador-:city", "destination": "/canalizador-:city.html"}]}))
    m = build(d)
    fails = 0

    def expect(name, cond):
        nonlocal fails
        fails += 0 if cond else 1
        print(f"  {'OK ' if cond else 'KO '} {name}")

    expect("fugas-agua: braganca -> page service-ville", m["fugas-agua"]["braganca"] == "/fugas-agua-braganca")
    expect("fugas-agua: chaves -> page ville (fallback)", m["fugas-agua"]["chaves"] == "/canalizador-chaves")
    expect("fugas-agua: izeda omis (aucune page)", "izeda" not in m["fugas-agua"])
    expect("casas-banho: fallback page ville", m["casas-banho"] == {"braganca": "/canalizador-braganca",
                                                                   "chaves": "/canalizador-chaves"})
    shutil.rmtree(d)
    print("SELFTEST", "PASS" if not fails else f"FAIL {fails}")
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
