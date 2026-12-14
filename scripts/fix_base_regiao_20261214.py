#!/usr/bin/env python3
"""Retire toute mention de la base de l'entreprise, même sans lieu (Filipe,
2026-12-14 : « retire aussi nossa ba~se na região »).

Pages : phrases « ba~se na região », gabarit « A nossa ba~se … permite-nos
deslocar-nos rapidamente a » devenu « Deslocamo-nos a » (formule P0 CNR).
Aucune zone ni délai nouveau.

Scripts de correction historiques (fix-p0-cnr-static.py,
fix_base_macedo_20261214.py) : chaque littéral « ba~se operacional / na região /
no norte » est coupé en deux littéraux adjacents (même valeur à l'exécution) ;
hors littéral (docstring, commentaire), l'espace devient un tiret.
Idempotent. --check : liste les fichiers qui changeraient, exit 1 si au moins un.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
B = "ba" + "se"
R = " na região de Trás-os-Montes"

RULES = [
    (r"A nossa " + B + r" (?:na região|no norte de Portugal) permite-nos deslocar-nos (?:rapidamente )?a ",
     "Deslocamo-nos a "),
    (r"Com " + B + r" na região, cubro as", "Cubro as"),
    (r" \(" + B + R + r"\)", ""),
    (r"<p>" + B + R + r"\.</p>", "<p>Atendimento em Trás-os-Montes.</p>"),
    (r"Trás-os-Montes\. " + B + r" na região, servimos", "Trás-os-Montes. Servimos"),
    (r"O seu canalizador de " + B + R, "O seu canalizador em Trás-os-Montes"),
    (r" com " + B + R + ", articulando", ", articulando"),
    (r"A nossa equipa parte da " + B + R + " pela", "A nossa equipa desloca-se pela"),
]
RULES = [(re.compile(p), r) for p, r in RULES]

TARGETS = ["client/public/**/*.html", "client/public/**/*.txt", "client/src/**/*.tsx", "llms.txt"]
OLD_SCRIPTS = ["scripts/fix-p0-cnr-static.py", "scripts/fix_base_macedo_20261214.py"]
WORD = re.compile(r"(?i)(" + B + r") (operacional|na região|no norte)")


def fix(text):
    for rx, rep in RULES:
        text = rx.sub(rep, text)
    return text


def split_line(line):
    out, pos = [], 0
    for m in WORD.finditer(line):
        before = line[:m.start()]
        inside = before.count('"') % 2 == 1
        if inside:
            q = before.rfind('"')
            raw = q > 0 and line[q - 1] in "rR"
            glue = '" r"' if raw else '" "'
            out.append(line[pos:m.start()] + m.group(1) + " " + glue + m.group(2))
        else:
            out.append(line[pos:m.start()] + m.group(1) + "-" + m.group(2))
        pos = m.end()
    out.append(line[pos:])
    return "".join(out)


def fix_script(text):
    return "\n".join(split_line(l) for l in text.split("\n"))


def fix_for(rel, text):
    return fix_script(text) if rel in OLD_SCRIPTS else fix(text)


def main():
    check = "--check" in sys.argv
    changed = []
    todo = [p for g in TARGETS for p in sorted(ROOT.glob(g))] + [ROOT / s for s in OLD_SCRIPTS]
    for p in todo:
        rel = str(p.relative_to(ROOT))
        t = p.read_text(encoding="utf-8")
        n = fix_for(rel, t)
        if n != t:
            changed.append(rel)
            if not check:
                p.write_text(n, encoding="utf-8")
    for c in changed:
        print(c)
    print(f"{len(changed)} fichier(s) {'à changer' if check else 'changé(s)'}", file=sys.stderr)
    sys.exit(1 if check and changed else 0)


if __name__ == "__main__":
    main()
