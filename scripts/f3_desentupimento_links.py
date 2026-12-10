#!/usr/bin/env python3
"""F3 (2026-12-10) — liens vers le hub desentupimento mort, remplacés par la page vivante /desentupimento.

/desentupimentos.html (308 vers /desentupimentos, servi 410 par vercel.json) et /servicos/desentupimentos (404)
deviennent /desentupimento (200). Seul l'attribut change : ancre et texte intacts. /desentupimentos/ (200) n'est pas touché.
Périmètre : client/public/**/*.html, client/src/**/*.tsx.
usage: python3 scripts/f3_desentupimento_links.py [--check]   (--check : sortie 1 si un fichier changerait)
"""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEAD = re.compile(r'((?:href=|"item":\s*)")(?:https://canalizador-norte-reparos\.pt)?(/desentupimentos\.html|/servicos/desentupimentos)(")')


def main():
    check = "--check" in sys.argv
    files = glob.glob(os.path.join(ROOT, "client", "public", "**", "*.html"), recursive=True)
    files += glob.glob(os.path.join(ROOT, "client", "src", "**", "*.tsx"), recursive=True)
    dirty, n = [], 0
    for f in sorted(files):
        src = open(f, encoding="utf-8").read()
        new, k = DEAD.subn(lambda m: m.group(1) + ("https://canalizador-norte-reparos.pt" if "item" in m.group(1) else "") + "/desentupimento" + m.group(3), src)
        if k:
            n += k
            dirty.append(os.path.relpath(f, ROOT))
            if not check:
                open(f, "w", encoding="utf-8").write(new)
    print("fichiers=%d liens=%d" % (len(dirty), n))
    for d in dirty:
        print(d)
    sys.exit(1 if (check and dirty) else 0)


if __name__ == "__main__":
    main()
