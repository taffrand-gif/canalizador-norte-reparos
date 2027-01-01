#!/usr/bin/env python3
"""Lot 2 CNR (2027-01-01) : supprime les chevrons résiduels dans <head> et un
</script> orphelin laissés par des scripts one-shot non versionnés (commit
41c2714e76, 2026-08-13). Idempotent : --apply une 2e fois ne change rien.

Usage: python3 scripts/fix_r145_cnr_20270101.py [--check|--apply]
Exit 0 = rien à faire / appliqué ; 1 = --check a trouvé des motifs.
"""
import argparse
import glob
import re
import sys

ROOT = "client/public"
R1 = re.compile(r'(">\s*)>(\s*<)')  # "> [>] <  (chevron résiduel dans <head>)
R2 = '" /><<link rel="stylesheet" href="/styles.css">'
R2_FIX = '" /><link rel="stylesheet" href="/styles.css">'
R3 = '</script>\n\n</script><script'
R3_FIX = '</script><script'


def split_head(t):
    b = t.lower().find("<body")
    return (t[:b], t[b:]) if b >= 0 else (t, "")


def fix(text):
    """Returns (new_text, counts)."""
    head, rest = split_head(text)
    n1 = len(R1.findall(head))
    head = R1.sub(r"\1\2", head)
    n2 = head.count(R2)
    head = head.replace(R2, R2_FIX)
    n3 = (head + rest).count(R3)
    rest = rest.replace(R3, R3_FIX)
    head = head.replace(R3, R3_FIX)
    return head + rest, {"R1": n1, "R2": n2, "R3": n3}


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--check", action="store_true", help="liste sans écrire (défaut)")
    g.add_argument("--apply", action="store_true", help="écrit les corrections")
    a = ap.parse_args()

    files = 0
    tot = {"R1": 0, "R2": 0, "R3": 0}
    for f in sorted(glob.glob(f"{ROOT}/**/*.html", recursive=True)):
        t = open(f, encoding="utf-8").read()
        new, c = fix(t)
        if any(c.values()):
            files += 1
            for k in tot:
                tot[k] += c[k]
            print(("FIXED " if a.apply else "TODO  ") + f + " " + str(c))
            if a.apply:
                with open(f, "w", encoding="utf-8", newline="") as fh:
                    fh.write(new)
    mode = "applied" if a.apply else "check"
    print(f"{mode}: {files} fichier(s), R1={tot['R1']} R2={tot['R2']} R3={tot['R3']}")
    return 0 if a.apply or files == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
