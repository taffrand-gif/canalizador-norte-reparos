#!/usr/bin/env python3
"""CNR — liens internes morts (post-#837) : correction href-only, idempotente.

Réutilise le modèle de production de scripts/ci/check_links.py (vercel.json +
cleanUrls + rewrites + shell SPA App.tsx + NFC) : un lien est « mort » quand sa
cible ne finit pas en 200. Pour chaque lien mort de client/public/*.html :
  - cible /canal-<x>           -> /canalizador-<x>   si 200, sinon lien désactivé ;
  - cible /canal-urgente-<x>
    ou /canalizador-urgente-<x> -> /canalizador-urgente si 200, sinon désactivé ;
  - toute autre cible morte    -> lien désactivé.
« Lien désactivé » = <a href=… target=… rel=…>texte</a> -> <span style=…>texte</span>
(texte et attributs de présentation conservés). Aucun nouveau 301, aucun texte
modifié. Les <script>/<style> (JSON-LD, GA) sont ignorés (CDATA d'html.parser).

Usage:
  python3 -I scripts/fix-cnr-links-morts-20270102.py --check   # exit 1 si reste à corriger
  python3 -I scripts/fix-cnr-links-morts-20270102.py           # corrige (idempotent)
  python3 -I scripts/fix-cnr-links-morts-20270102.py --root DIR
  python3 -I scripts/fix-cnr-links-morts-20270102.py --selftest
Exit: 0 rien à faire / corrigé, 1 --check avec corrections requises, 2 erreur.
"""
import os
import re
import sys
from collections import Counter
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts", "ci"))
from check_links import SERVED_ROOT, Vercel, norm, page_url, vercel_files  # noqa: E402

URGENTE_GENERIC = "/canalizador-urgente"
DROP_ATTR_RX = re.compile(r'\s(?:href|target|rel|download|hreflang|type|referrerpolicy|ping)="[^"]*"', re.I)


class Anchors(HTMLParser):
    """Positions of <a …> open tags and </a> close tags (script/style skipped)."""

    def __init__(self, text):
        super().__init__(convert_charrefs=False)
        self.text = text
        self.line_starts = [0]
        for m in re.finditer("\n", text):
            self.line_starts.append(m.end())
        self.opens, self.closes = [], []
        self.feed(text)
        self.close()

    def _idx(self):
        line, col = self.getpos()
        return self.line_starts[line - 1] + col

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            href = dict(attrs).get("href")
            self.opens.append((self._idx(), self.get_starttag_text() or "", href))

    def handle_endtag(self, tag):
        if tag == "a":
            self.closes.append(self._idx())


def files_of(root):
    base = os.path.join(root, SERVED_ROOT)
    out = []
    for dp, _dn, fns in os.walk(base):
        for fn in fns:
            if fn.lower().endswith(".html"):
                out.append(os.path.relpath(os.path.join(dp, fn), root).replace(os.sep, "/"))
    return sorted(out)


def disable_tag(tag):
    span = re.sub(r"^<a\b", "<span", tag)
    return DROP_ATTR_RX.sub("", span)


def plan(text, cur, v):
    """-> (new_text, counter, errors)"""
    a = Anchors(text)
    # stack: unmatched open stays unpaired -> error (never rewrite its close)
    pairs, stack, orphan = {}, [], []
    for pos, tag, _href in a.opens:
        stack.append(pos)
    # walk events in order to pair properly
    events = [(p, "o") for p, _, _ in a.opens] + [(p, "c") for p in a.closes]
    stack = []
    for pos, kind in sorted(events):
        if kind == "o":
            stack.append(pos)
        elif stack:
            pairs[stack.pop()] = pos
        else:
            orphan.append(pos)
    tags = {pos: tag for pos, tag, _ in a.opens}
    edits, cnt = [], Counter()
    for pos, tag, href in a.opens:
        if href is None:
            continue
        t = norm(href, cur)
        if t is None:
            continue
        if v.resolve(t)[1] == 200:
            continue
        cand = None
        if t.startswith("/canal-urgente-") or t.startswith("/canalizador-urgente-"):
            cand = URGENTE_GENERIC
        elif t.startswith("/canal-"):
            cand = "/canalizador-" + t[len("/canal-"):]
        if cand and v.resolve(cand)[1] == 200:
            new_tag = tag.replace(f'href="{href}"', f'href="{cand}"', 1)
            if new_tag != tag:
                edits.append((pos, pos + len(tag), new_tag))
                cnt["repoint " + ("urgente" if cand == URGENTE_GENERIC else "canalizador")] += 1
                continue
        end = pairs.get(pos)
        if end is None:
            cnt["ERREUR <a> sans </a>"] += 1
            continue
        edits.append((pos, pos + len(tag), disable_tag(tag)))
        edits.append((end, end + len("</a>"), "</span>"))
        cnt["désactivé"] += 1
    out = text
    for s, e, new in sorted(edits, reverse=True):
        out = out[:s] + new + out[e:]
    return out, cnt, len(orphan)


def run(root, write):
    served = [f for f in files_of(root) if os.path.isfile(os.path.join(root, f))]
    v = Vercel(root, vercel_files(served))
    total, changed_files, orphans = Counter(), 0, 0
    for rel in served:
        p = os.path.join(root, rel)
        text = open(p, encoding="utf-8").read()
        cur = page_url(rel[len(SERVED_ROOT) + 1:])
        new, cnt, orph = plan(text, cur, v)
        orphans += orph
        if sum(cnt.values()):
            total += cnt
            if write and new != text:
                with open(p, "w", encoding="utf-8") as f:
                    f.write(new)
                changed_files += 1
    return total, changed_files, orphans


def selftest():
    import json
    import shutil
    import subprocess
    import tempfile
    d = tempfile.mkdtemp()
    P = os.path.join(d, SERVED_ROOT)
    os.makedirs(P)

    def w(rel, text):
        os.makedirs(os.path.dirname(os.path.join(d, rel)), exist_ok=True)
        with open(os.path.join(d, rel), "w", encoding="utf-8") as f:
            f.write(text)

    page = ('<html><body><a href="https://canalizador-norte-reparos.pt/canal-braganca" style="c">Bragança</a>'
            '<a href="/canal-zz" style="d">Zz</a>'
            '<a href="/canal-urgente-adoufe" target="_blank" rel="noopener">Urg</a>'
            '<a href="/canalizador-urgente-zz">U2</a>'
            '<a href="/canalizador-campo-de-vboras">Campo</a>'
            '<a href="/canalizador-braganca">OK</a>'
            '<script type="application/ld+json">{"x": "<a href=\\"/canal-braganca\\">"}</script>'
            '<a href="tel:+3511">t</a></body></html>')
    w(f"{SERVED_ROOT}/p.html", page)
    w(f"{SERVED_ROOT}/canalizador-braganca.html", "b")
    w("vercel.json", json.dumps({
        "cleanUrls": True,
        "rewrites": [{"source": "/canalizador-urgente", "destination": "/app"},
                     {"source": "/canalizador-:city", "destination": "/canalizador-:city.html"}]}))
    w("client/src/App.tsx", '<Route path={"/canalizador-urgente"} component={X} />')
    subprocess.run(["git", "init", "-q", d], check=True)
    subprocess.run(["git", "-C", d, "add", "-A"], check=True)
    subprocess.run(["git", "-C", d, "-c", "user.email=t@t", "-c", "user.name=t",
                    "commit", "-qm", "fixture"], check=True)
    fails = 0

    def expect(name, cond):
        nonlocal fails
        fails += 0 if cond else 1
        print(f"  {'OK ' if cond else 'KO '} {name}")

    cnt, nf, _ = run(d, False)
    expect("--check : 4 corrections planifiées", cnt["repoint canalizador"] == 1
           and cnt["repoint urgente"] == 2 and cnt["désactivé"] == 2 and nf == 0)
    cnt, nf, orph = run(d, True)
    got = open(os.path.join(P, "p.html"), encoding="utf-8").read()
    expect("fichier réécrit", nf == 1 and orph == 0)
    expect("absolu /canal-braganca -> /canalizador-braganca (style gardé)",
           '<a href="/canalizador-braganca" style="c">Bragança</a>' in got)
    expect("/canal-zz -> <span style> (texte gardé)", '<span style="d">Zz</span>' in got)
    expect("urgente -> /canalizador-urgente (autres attributs gardés)",
           '<a href="/canalizador-urgente" target="_blank" rel="noopener">Urg</a>' in got
           and '<a href="/canalizador-urgente">U2</a>' in got)
    expect("/canalizador-campo-de-vboras -> <span>", '<span>Campo</span>' in got)
    expect("lien 200 intact, tel: intact, JSON-LD intact",
           '<a href="/canalizador-braganca">OK</a>' in got and '<a href="tel:+3511">t</a>' in got
           and '\\"/canal-braganca\\"' in got)
    cnt2, nf2, _ = run(d, False)
    expect("idempotent : 2e passe 0", sum(cnt2.values()) == 0 and nf2 == 0)
    shutil.rmtree(d)
    print("SELFTEST", "PASS" if not fails else f"FAIL {fails}")
    return 0 if not fails else 1


def main(argv):
    if "--selftest" in argv:
        return selftest()
    root = ROOT
    if "--root" in argv:
        root = os.path.abspath(argv[argv.index("--root") + 1])
    check = "--check" in argv
    total, nf, orphans = run(root, write=not check)
    print(f"fix-cnr-links-morts: {dict(total)} · {nf} fichier(s) "
          f"{'à corriger (--check)' if check else 'réécrit(s)'} · {orphans} </a> orphelin(s)")
    if check:
        return 1 if sum(total.values()) else 0
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
