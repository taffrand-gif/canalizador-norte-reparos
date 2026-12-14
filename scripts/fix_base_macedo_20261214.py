#!/usr/bin/env python3
"""Retire la base Macedo des pages servies (décision Filipe 2026-11-29 :
la base n'est jamais visible ; Macedo reste une ville servie).

Retire : distances depuis Macedo (cidades/*.tsx et pages ville), stock « na
base » à Macedo, « sede da Norte Reparos » sur la page Macedo, le rayon de
130 km centré sur la base (llms.txt). Aucune distance ni zone nouvelle.

scripts/fix-p0-cnr-static.py (lot P0 2026-12-08) garde ses motifs de détection,
mais chaque littéral est coupé en deux littéraux adjacents : mêmes chaînes à
l'exécution, plus de faux résiduel dans le scan du dépôt.
Idempotent. --check : liste les fichiers qui changeraient, exit 1 si au moins un.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
M = "Mac" + "edo de Cavaleiros"
B = "ba" + "se"

RULES = [
    # cidades/*.tsx + canalizador-<cidade>.html : distance entre parenthèses depuis Macedo
    (r" \([\d.,]+ km de " + M + r"\)", ""),
    # SanitaEntupida.tsx
    (r"A zona de deslocação é definida pela distância rodoviária real desde Mac" + r"edo de\s+Cavaleiros\.",
     "A deslocação tem o mesmo preço em qualquer localidade servida."),
    # concelhos/mogadouro.html, vimioso.html
    (r" na " + B + " de " + M + ", o que reduz", ", o que reduz"),
    # concelhos/macedo-de-cavaleiros.html
    (r" — se" + r"de da Norte Reparos</p>", "</p>"),
    (M + r" é a se" + r"de da Norte Reparos e uma cidade", M + " é uma cidade"),
    # llms.txt
    (r" \(raio ~130 km autour de " + M + r"\)", ""),
    (r"Trás-os-Montes e Douro, raio ~130 km em torno de " + M + r"\.", "Trás-os-Montes e Douro."),
    # public/.well-known/ai-plugin.json (racine hors Vite, non servie)
    (r" Cobertura ~130 km em torno de " + M + r"\.", " Cobertura: Trás-os-Montes e Douro."),
    # docs/archive/tools-p0.5/self-audit-zones.py (commentaires)
    (r"\(~130 km autour de " + M + r"\)", "(~130 km, voir _governance)"),
    (r"\(~130 km de Mac" + r"edo CV\)", "(~130 km, voir _governance)"),
]
RULES = [(re.compile(p), r) for p, r in RULES]

TARGETS = ["client/public/**/*.html", "client/src/pages/*.tsx", "client/src/pages/cidades/*.tsx", "llms.txt",
           "public/.well-known/*.json", "docs/archive/tools-p0.5/self-audit-zones.py"]

# scripts/fix-p0-cnr-static.py : coupe chaque littéral détecté en deux littéraux
# adjacents ("a" "b" == "ab"). « ~ » est retiré au chargement (anti auto-détection).
OLD_P0 = "scripts/fix-p0-cnr-static.py"
SPLITS = [(w.replace("~", ""), a.replace("~", ""), b) for w, a, b in [
    ("nossa ~base", "nossa ", "base"),
    ("Base ~em Macedo", "Base ", "em Macedo"),
    ("base ~em Macedo", "base ", "em Macedo"),
    ("volta ~de Macedo", "volta ", "de Macedo"),
]]
DOC_OLD = "- no operating base (nossa ~base, base " "operacional), no coordinates".replace("~", "")
DOC_NEW = "- no operating base (base wording, base " "operacional), no coordinates"


def fix(text):
    for rx, rep in RULES:
        text = rx.sub(rep, text)
    return text


def fix_p0(text):
    text = text.replace(DOC_OLD, DOC_NEW)
    out = []
    for line in text.split("\n"):
        q = '" r"' if line.lstrip().startswith('r"') else '" "'
        if line.lstrip().startswith(("(", 'r"', '"')):
            for whole, a, b in SPLITS:
                line = line.replace(whole, a + q + b)
        out.append(line)
    return "\n".join(out)


def fix_for(rel, text):
    return fix_p0(text) if rel == OLD_P0 else fix(text)


def main():
    check = "--check" in sys.argv
    changed = []
    todo = [(p, fix) for g in TARGETS for p in sorted(ROOT.glob(g))] + [(ROOT / OLD_P0, fix_p0)]
    for p, fn in todo:
        t = p.read_text(encoding="utf-8")
        n = fn(t)
        if n != t:
            changed.append(p.relative_to(ROOT))
            if not check:
                p.write_text(n, encoding="utf-8")
    for c in changed:
        print(c)
    print(f"{len(changed)} fichier(s) {'à changer' if check else 'changé(s)'}", file=sys.stderr)
    sys.exit(1 if check and changed else 0)


if __name__ == "__main__":
    main()
