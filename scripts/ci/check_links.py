#!/usr/bin/env python3
"""CI guard: no broken internal link on the served CNR pages (stdlib only).

Population: tracked by git at HEAD under client/public (the Vite publicDir, served
as-is by Vercel; outputDirectory dist/public), minus .vercelignore. Every <a href>
of every served *.html is resolved against vercel.json exactly like production:
  1. redirects (301/302/307/308/410, rules with has/missing skipped) — internal
     locations are followed up to 5 hops;
  2. filesystem with cleanUrls (x.html -> 308 /x ; /x serves x.html ; /dir/ serves
     dir/index.html), Unicode NFC on both sides (the redirects target NFC slugs);
  3. rewrites after the filesystem (exact and :param sources included);
  4. a rewrite to the SPA entry (/app -> dist/public/app.html, renamed from
     index.html by spa-entry-rename.mjs) is 200 only when the path is an exact,
     colon-free <Route path> of client/src/App.tsx: since #837 any other path is a
     real 404, and the React NotFound would be a soft 404;
  5. otherwise the custom 404.
Two more families are resolved the same way: the destinations of the
301/302/307/308 redirects of vercel.json (410 redirects have no destination),
and every <link rel="canonical"> of a served page.
A link is broken when the final status is not 200 (404 or 410). mailto:, tel:,
assets, /api/ and /r/ are out of scope.
Known issues go to a ratchet baseline (scripts/ci/links-baseline.json); the list
can only shrink: an entry that is no longer broken is reported, a new one fails.

Usage:
  python3 -I scripts/ci/check_links.py --baseline scripts/ci/links-baseline.json
  python3 -I scripts/ci/check_links.py --write-baseline scripts/ci/links-baseline.json
  python3 -I scripts/ci/check_links.py --selftest   # witnesses: broken links must fail
  python3 -I scripts/ci/check_links.py --root DIR   # another tree (worktree)
Exit: 0 OK, 1 broken links outside the baseline, 2 setup error.
"""
import json
import os
import re
import sys
import unicodedata
from collections import Counter
from html.parser import HTMLParser
from urllib.parse import unquote, urljoin, urlsplit

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_static import is_served, load_ignore, tracked  # noqa: E402

SKIP_SCHEME = ("mailto:", "tel:", "javascript:", "#", "data:", "whatsapp:", "sms:", "ftp:")
ASSET_RX = re.compile(r"\.(png|jpe?g|webp|svg|pdf|xml|txt|ico|css|js|mjs|json|avif|gif|mp4|woff2?)$", re.I)
DEFAULT_HOSTS = ("canalizador-norte-reparos.pt", "www.canalizador-norte-reparos.pt")
SERVED_ROOT = "client/public"
APP_TSX = "client/src/App.tsx"
SPA_ENTRY = "/app"  # rewrite destination; spa-entry-rename.mjs makes it dist/public/app.html
VIRTUAL = {"sitemap.xml"}  # generated at build (prebuild: sync-client-sitemap.mjs from public/sitemap.xml)
ROUTE_RX = re.compile(r'<Route\s+path=(?:\{)?["\']([^"\']+)["\']')


def nfc(s):
    return unicodedata.normalize("NFC", s)


def ptr(src):
    """path-to-regexp (Vercel subset) -> python regex."""
    out, i = "", 0
    while i < len(src):
        m = re.match(r":(\w+)(\*|\+|\?)?", src[i:])
        if m:
            out += f"(?P<{m.group(1)}>.*)" if m.group(2) in ("*", "+") else f"(?P<{m.group(1)}>[^/]+?)"
            i += m.end()
            continue
        if src[i] == "(":
            j = src.index(")", i)
            out += "(" + src[i + 1:j] + ")"
            i = j + 1
            continue
        if src[i] == "\\" and i + 1 < len(src):
            out += re.escape(src[i + 1])
            i += 2
            continue
        out += re.escape(src[i])
        i += 1
    return re.compile("^" + out + "/?$")


def subst(dest, m):
    d = dest
    for k, v in m.groupdict().items():
        d = d.replace(":" + k, v or "")
    for n, g in enumerate(m.groups(), 1):
        d = d.replace(f"${n}", g or "")
    return d


def spa_routes(root):
    """Exact (colon-free) React routes of App.tsx -> set of paths."""
    path = os.path.join(root, APP_TSX)
    if not os.path.exists(path):
        return set()
    txt = open(path, encoding="utf-8").read()
    return {nfc(p) for p in ROUTE_RX.findall(txt) if ":" not in p}


class Vercel:
    """Production routing of a static vercel.json, over a set of served files."""

    def __init__(self, root, served):
        self.root = root
        self.served = {nfc(s) for s in served}
        self.spa = spa_routes(root)
        v = json.loads(open(os.path.join(root, "vercel.json"), encoding="utf-8").read())
        self.clean = bool(v.get("cleanUrls"))
        self.redirects = [(ptr(r["source"]), r["destination"],
                           r.get("statusCode") or (308 if r.get("permanent", True) else 307),
                           r["source"])
                          for r in v.get("redirects", []) if not r.get("has") and not r.get("missing")]
        self.rewrites = [(ptr(r["source"]), r["destination"])
                         for r in v.get("rewrites", []) if not r.get("has") and not r.get("missing")]

    def fs(self, path):
        p = nfc(unquote(path)).lstrip("/")
        for c in [p, p + ".html", p + "/index.html"] if p else ["index.html"]:
            if c in self.served or c in VIRTUAL:
                return c
        return None

    def spa_ok(self, path):
        return (path.rstrip("/") or "/") in self.spa

    def route(self, path):
        """-> (status, served file or redirect location)"""
        path = nfc(path).rstrip("/") or "/"
        if self.clean and path.endswith(".html") and path != "/":
            return 308, path[:-5]
        for rx, dest, code, _src in self.redirects:
            m = rx.match(path)
            if m:
                d = subst(dest, m)
                if code in REDIRECT_OK and (urlsplit(d).path.rstrip("/") or "/") == path and not urlsplit(d).netloc:
                    break  # self-redirect 3xx (trailing slash): served by the filesystem
                # 410 with destination == source: the page is gone even if the file lingers in git
                return code, d
        f = self.fs(path)
        if f:
            return 200, f
        for rx, dest in self.rewrites:
            m = rx.match(path)
            if m:
                d = subst(dest, m)
                if d.startswith("/api"):
                    return 404, None
                dp = urlsplit(d).path
                if dp.rstrip("/") in (SPA_ENTRY, SPA_ENTRY + ".html"):
                    return (200 if self.spa_ok(path) else 404), None
                f = self.fs(dp)
                if f:
                    return 200, f
        return 404, None

    def resolve(self, p, hops=0):
        """Follow internal redirects -> (final path, final status)."""
        code, x = self.route(p)
        if code in (301, 302, 307, 308) and hops < 5:
            u = urlsplit(x)
            loc = nfc(u.path).rstrip("/") or "/"
            if u.netloc and not u.netloc.endswith(DEFAULT_HOSTS):
                return p, code  # off-site redirect: not followed
            if loc == (nfc(p).rstrip("/") or "/"):
                return p, (200 if self.fs(p) else 404)
            return self.resolve(loc, hops + 1)
        return p, code


class Links(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.hrefs = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            for k, v in attrs:
                if k == "href" and v is not None:
                    self.hrefs.append(v.strip())


def page_url(rel):
    p = "/" + rel
    p = re.sub(r"(^|/)index\.html$", "/", p)
    return p


def norm(href, cur):
    if not href or href.lower().startswith(SKIP_SCHEME):
        return None
    u = urlsplit(urljoin("https://" + DEFAULT_HOSTS[0] + cur, href))
    if u.netloc and not u.netloc.endswith(DEFAULT_HOSTS):
        return None
    p = nfc(unquote(u.path))
    if p.startswith(("/api/", "/r/")) or ASSET_RX.search(p):
        return None
    return p or "/"


CANON_RX = re.compile(r'<link\s+rel="canonical"\s+href="([^"]+)"', re.I)
REDIRECT_OK = (301, 302, 307, 308)


def meta_issues(root, files, v):
    """Redirect destinations (301/302/307/308, internal) and page canonicals must
    end on a 200 page -> [(page, href, target, code)]"""
    out = []
    for _rx, dest, code, src in v.redirects:
        if code not in REDIRECT_OK:
            continue  # 410: Vercel ignores the destination
        u = urlsplit(dest)
        if u.netloc and not u.netloc.endswith(DEFAULT_HOSTS):
            continue
        p = nfc(unquote(u.path)).rstrip("/") or "/"
        _, st = v.resolve(p)
        if st != 200:
            out.append(("vercel.json", f"redirect {src} {code}", p, st))
    for rel in [f for f in files if f.lower().endswith(".html")]:
        if v.resolve(re.sub(r"\.html$", "", page_url(rel[len(SERVED_ROOT) + 1:])))[1] != 200:
            continue  # retired page (410/404): not served, canonical irrelevant
        txt = open(os.path.join(root, rel), encoding="utf-8", errors="replace").read()
        for href in CANON_RX.findall(txt):
            u = urlsplit(href)
            if u.netloc and not u.netloc.endswith(DEFAULT_HOSTS):
                out.append((rel, "canonical", href, 0))  # canonical on a foreign host
                continue
            p = nfc(unquote(u.path)).rstrip("/") or "/"
            _, st = v.resolve(p)
            if st != 200:
                out.append((rel, "canonical", p, st))
    return out


def served_files(root):
    pats = load_ignore(os.path.join(root, ".vercelignore"))
    prefix = SERVED_ROOT + "/"
    # present on disk: the tree Vercel deploys (a file removed in the index is not served)
    return [rel for rel in tracked(root)
            if rel.startswith(prefix) and is_served(rel, pats)
            and os.path.isfile(os.path.join(root, rel))]


def vercel_files(files):
    """repo-relative served files -> paths as Vercel sees them (publicDir root)."""
    prefix = SERVED_ROOT + "/"
    return {nfc(f[len(prefix):]) for f in files if f.startswith(prefix)}


def broken_links(root, files=None):
    """-> (issues [(page, href, target, code)], counters)"""
    files = served_files(root) if files is None else files
    pages = [f for f in files if f.lower().endswith(".html")]
    prefix = SERVED_ROOT + "/"
    v = Vercel(root, vercel_files(files))
    cache, issues, n = {}, [], 0
    issues.extend(meta_issues(root, files, v))
    for rel in pages:
        h = Links()
        h.feed(open(os.path.join(root, rel), encoding="utf-8", errors="replace").read())
        cur = page_url(rel[len(prefix):])
        if v.resolve(re.sub(r"\.html$", "", cur))[1] != 200:
            continue  # page itself 410/404 (retired): its links are not served
        for href in h.hrefs:
            t = norm(href, cur)
            if t is None:
                continue
            n += 1
            if t not in cache:
                cache[t] = v.resolve(t)
            _, code = cache[t]
            if code != 200:
                issues.append((rel, href, t, code))
    return issues, {"pages": len(pages), "liens": n, "cibles_resolues": len(cache)}


def key(page, target):
    return f"{page}|{target}"


def main(argv):
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    if "--root" in argv:
        root = os.path.abspath(argv[argv.index("--root") + 1])
    try:
        issues, c = broken_links(root)
    except Exception as e:  # setup error: missing vercel.json, git tree, ...
        print(f"check_links: erreur de préparation : {e}")
        return 2
    print(f"check_links: {c['pages']} pages servies, {c['liens']} liens internes, "
          f"{len(issues)} lien(s) cassé(s)")
    base_path = None
    for opt in ("--baseline", "--write-baseline"):
        if opt in argv:
            base_path = os.path.join(root, argv[argv.index(opt) + 1])
    entries = sorted({key(p, t) for p, _, t, _ in issues})
    if "--write-baseline" in argv:
        with open(base_path, "w", encoding="utf-8") as f:
            json.dump({"_note": "Liens internes cassés connus (ratchet : ne peut que diminuer ; "
                                "régénérer avec --write-baseline après correction).",
                       "entries": entries}, f, ensure_ascii=False, indent=1)
            f.write("\n")
        print(f"check_links: baseline écrite, {len(entries)} entrée(s) -> {base_path}")
        return 0
    known = set()
    if base_path and os.path.exists(base_path):
        known = set(json.load(open(base_path, encoding="utf-8"))["entries"])
    new = [i for i in issues if key(i[0], i[2]) not in known]
    fixed = sorted(known - {key(p, t) for p, _, t, _ in issues})
    if fixed:
        print(f"check_links: {len(fixed)} entrée(s) de baseline corrigée(s) — régénérer la baseline :")
        for k in fixed[:10]:
            print(f"  - {k}")
    by_page = Counter(p for p, _, _, _ in new)
    for page, n in by_page.most_common(20):
        ex = [t for p, _, t, _ in new if p == page][:3]
        print(f"  {n:4d}  {page}  ex: {', '.join(ex)}")
    by_target = Counter(t for _, _, t, _ in new)
    for t, n in by_target.most_common(10):
        print(f"  cible {n:4d}  {t}")
    print(f"check_links: {len(known)} toléré(s) par la baseline, {len(new)} hors baseline")
    return 1 if new or fixed else 0


def selftest():
    """Witnesses: a broken link fails, clean links pass, ratchet semantics hold."""
    import shutil
    import subprocess
    import tempfile
    d = tempfile.mkdtemp()
    P = SERVED_ROOT

    def w(rel, text):
        p = os.path.join(d, rel)
        if os.path.dirname(p):
            os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write(text)

    w("client/src/App.tsx", '<Route path={"/canalizador-urgente"} component={X} />'
      '<Route path={"/hub"} component={Y} />'
      '<Route path={"/:service-:city"} component={Z} />')
    w(f"{P}/index.html", '<a href="/ok">a</a><a href="/dead">b</a><a href="/old">c</a>'
      '<a href="/ok.html">d</a><a href="/gone">e</a><a href="tel:1">f</a>'
      '<a href="/sub/">g</a><a href="/canalizador-urgente">h</a><a href="/canalizador-zzz">i</a>'
      '<a href="https://canalizador-norte-reparos.pt/canal-braganca">j</a>'
      '<a href="/canalizador-alf%C3%A2ndega-da-f%C3%A9">k</a>'
      '<a href="https://www.canalizador-norte-reparos.pt/ok">l</a>')
    w(f"{P}/ok.html", '<a href="/">i</a>')
    w(f"{P}/canalizador-alfândega-da-fé.html", '<a href="/ok">m</a>')  # NFC file name
    w(f"{P}/canal.html", '<a href="/ok">n</a>')  # served, but the link /canal-braganca does not match it
    w(f"{P}/gone.html", '<a href="/ok">o</a>')  # file present but 410 self-redirect: broken
    w(f"{P}/can.html", '<link rel="canonical" href="https://canalizador-norte-reparos.pt/ok"><a href="/ok">l</a>')
    w(f"{P}/can2.html", '<link rel="canonical" href="/nope"><a href="/ok">m</a>')
    w(f"{P}/404.html", "404")
    w(f"{P}/sub/index.html", '<a href="/sub">j</a>')
    w(f"{P}/old/dup.html", '<a href="/dead">k</a>')  # not served: under /client/public/old (vercelignore)
    w("scripts/x.html", '<a href="/dead">k</a>')  # outside publicDir: not served
    w(".vercelignore", "/client/public/old\n")
    w("vercel.json", json.dumps({
        "cleanUrls": True,
        "redirects": [{"source": "/old", "destination": "/ok", "statusCode": 301},
                      {"source": "/gone", "destination": "/", "statusCode": 410},
                      {"source": "/r410", "destination": "/gone", "statusCode": 301},
                      {"source": "/gone", "destination": "/gone", "statusCode": 410}],
        "rewrites": [{"source": "/canalizador-urgente", "destination": "/app"},
                     {"source": "/hub", "destination": "/app"},
                     {"source": "/canalizador-:city", "destination": "/canalizador-:city.html"}]}))
    subprocess.run(["git", "init", "-q", d], check=True)
    subprocess.run(["git", "-C", d, "add", "-A"], check=True)
    subprocess.run(["git", "-C", d, "-c", "user.email=t@t", "-c", "user.name=t",
                    "commit", "-qm", "fixture"], check=True)
    fails = 0

    def expect(name, cond):
        nonlocal fails
        fails += 0 if cond else 1
        print(f"  {'OK ' if cond else 'KO '} {name}")

    v = Vercel(d, vercel_files(served_files(d)))
    expect("/ok -> 200", v.resolve("/ok")[1] == 200)
    expect("/ok.html -> 308 cleanUrls -> 200", v.resolve("/ok.html")[1] == 200)
    expect("/old -> 301 -> 200", v.resolve("/old")[1] == 200)
    expect("/dead -> 404", v.resolve("/dead")[1] == 404)
    expect("/gone -> 410 (redirection comptée cassée)", v.resolve("/gone")[1] == 410)
    expect("/r410 -> 301 -> 410 (chaîne cassée)", v.resolve("/r410")[1] == 410)
    expect("/gone 410 self-redirect prime sur gone.html -> 410", v.resolve("/gone")[1] == 410)
    expect("page 410 elle-même : liens non scannés", "gone.html|/ok" not in
           {key(p, h) for p, h, _t, _c in broken_links(d)[0]})
    expect("/sub/ -> 200 (index.html de dossier)", v.resolve("/sub/")[1] == 200)
    expect("/canalizador-urgente -> SPA /app, route exacte -> 200", v.resolve("/canalizador-urgente")[1] == 200)
    expect("/canalizador-zzz -> SPA /app, route inconnue -> 404 (anti soft-404)", v.resolve("/canalizador-zzz")[1] == 404)
    expect("/canal-braganca -> 404 (pas de catch-all)", v.resolve("/canal-braganca")[1] == 404)
    expect("NFD href -> fichier NFC -> 200", v.resolve(norm("/canalizador-alfa\u0302ndega-da-f\u00e9", "/"))[1] == 200)
    expect("scripts/x.html hors publicDir", "scripts/x.html" not in served_files(d))
    issues, _ = broken_links(d)
    got = sorted(key(p, t) for p, _, t, _ in issues)
    exp = ["client/public/can2.html|/nope", "client/public/index.html|/canal-braganca",
           "client/public/index.html|/canalizador-zzz", "client/public/index.html|/dead",
           "client/public/index.html|/gone", "vercel.json|/gone"]
    expect("cassés = dead + gone + 301->410 + canonical /nope + /canal-braganca + /canalizador-zzz"
           + ("" if got == exp else f" (got={got})"), got == exp)
    bl = os.path.join(d, "bl.json")
    sys_argv = sys.argv
    try:
        sys.argv = ["check_links.py", "--root", d, "--write-baseline", "bl.json"]
        rc = main(sys.argv)
        sys.argv = ["check_links.py", "--root", d, "--baseline", "bl.json"]
        rc2 = main(sys.argv)
        with open(os.path.join(d, P, "index.html"), "a", encoding="utf-8") as f:
            f.write('<a href="/dead2">x</a>')
        sys.argv = ["check_links.py", "--root", d, "--baseline", "bl.json"]
        rc3 = main(sys.argv)
    finally:
        sys.argv = sys_argv
    expect("baseline écrite -> exit 0", rc == 0)
    expect("baseline respectée -> exit 0", rc2 == 0)
    expect("nouveau lien cassé hors baseline -> exit 1", rc3 == 1)
    shutil.rmtree(d)
    print("SELFTEST", "PASS" if not fails else f"FAIL {fails}")
    return 0 if not fails else 1


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(selftest())
    sys.exit(main(sys.argv))
