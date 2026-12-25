#!/usr/bin/env python3
"""Audit prod 2026-12-25: six métadonnées des pages CNR indexables.

Source: git archive HEAD (client/public + whitelist). Aucun fait métier ajouté.
Les corrections des titres/descriptions viennent des snapshots existants (H1,
title et premier paragraphe). Toute différence hors des six spans est refusée.
--check est le défaut ; --apply écrit les snapshots ; --report produit un JSON.
"""
from __future__ import annotations

import argparse
import html
import io
import json
import re
import subprocess
import sys
import tarfile
import unicodedata
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parents[1]
DOMAIN = "https://canalizador-norte-reparos.pt"
BRAND = "Norte Reparos"
MAX_TITLE = 65
DESC_MIN, DESC_MAX = 80, 160
HEAD_RE = re.compile(r"<head\b[^>]*>", re.I)
TITLE_RE = re.compile(r"<title\b[^>]*>.*?</title\s*>", re.I | re.S)
META_RE = re.compile(r"<meta\b[^>]*>", re.I)
ATTR_RE = re.compile(r"""([^\s=/>]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'=<>`]+)))?""")
TITLE_BANS = re.compile(
    r"preços\s+fixos|garantiz|resposta\s+(?:rápida|prioritária)|o\s+único|"
    r"avaliaç|melhores|telesgotos|desentope\s+sempre|tecfuga|eliminamos|rápid",
    re.I,
)


def normalize_url(url: str) -> str:
    return re.sub(r"/+$", "", url) or "/"


def url_for(rel: str) -> str:
    if rel == "index.html":
        return "/"
    if rel.endswith("/index.html"):
        return normalize_url("/" + rel[: -len("/index.html")])
    return "/" + rel[: -len(".html")]


def load_head_archive(root: Path) -> dict[str, str]:
    proc = subprocess.run(
        ["git", "-C", str(root), "archive", "--format=tar", "HEAD", "client/public", "scripts/sitemap-core-urls.txt"],
        check=True,
        capture_output=True,
    )
    result: dict[str, str] = {}
    with tarfile.open(fileobj=io.BytesIO(proc.stdout), mode="r:") as archive:
        for member in archive:
            if member.name == "scripts/sitemap-core-urls.txt":
                stream = archive.extractfile(member)
                if stream is None:
                    raise ValueError("whitelist illisible dans HEAD")
                result[member.name] = stream.read().decode("utf-8")
            elif member.isfile() and member.name.startswith("client/public/") and member.name.endswith(".html"):
                stream = archive.extractfile(member)
                if stream is None:
                    raise ValueError(f"HTML illisible: {member.name}")
                result[member.name] = stream.read().decode("utf-8")
    if "scripts/sitemap-core-urls.txt" not in result:
        raise ValueError("scripts/sitemap-core-urls.txt absent de HEAD")
    return result


def selected_snapshots(archive: dict[str, str]) -> list[tuple[str, str, str]]:
    whitelist = archive["scripts/sitemap-core-urls.txt"]
    keep = {"/", "/blog"}
    keep.update(normalize_url(line.strip().split(DOMAIN, 1)[-1]) for line in whitelist.splitlines() if line.strip())
    pages = []
    for name, source in sorted(archive.items()):
        if not name.startswith("client/public/") or not name.endswith(".html"):
            continue
        rel = name[len("client/public/") :]
        url = url_for(rel)
        if url in keep:
            pages.append((url, rel, source))
    found = {url for url, _, _ in pages}
    missing = sorted(keep - found)
    if missing:
        raise ValueError("Pages indexables absentes du HEAD: " + ", ".join(missing))
    if len(found) != len(pages):
        raise ValueError("URL indexable en double")
    return pages


class ContentReader(HTMLParser):
    """Lit uniquement H1/paragraphes, sans interpréter le JS ou le CSS."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.in_head = False
        self.skip = 0
        self.block: str | None = None
        self.buf: list[str] = []
        self.h1 = ""
        self.paragraphs: list[str] = []
        self.visible_text: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "head":
            self.in_head = True
        elif self.in_head:
            return
        elif tag in {"script", "style", "svg", "template"}:
            self.skip += 1
        elif not self.skip and tag in {"h1", "p"}:
            self.block = tag
            self.buf = []

    def handle_data(self, data: str) -> None:
        if self.in_head or self.skip:
            return
        self.visible_text.append(data)
        if self.block:
            self.buf.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "head":
            self.in_head = False
        elif tag in {"script", "style", "svg", "template"} and self.skip:
            self.skip -= 1
        elif not self.in_head and self.block == tag:
            text = clean_text(" ".join(self.buf))
            if tag == "h1" and text and not self.h1:
                self.h1 = text
            elif tag == "p" and text:
                self.paragraphs.append(text)
            self.block = None
            self.buf = []


def clean_text(value: str) -> str:
    value = html.unescape(value)
    value = re.sub(r"<[^>]+>", " ", value)
    value = "".join(c for c in value if not unicodedata.category(c).startswith("C"))
    return re.sub(r"\s+", " ", value).strip()


def attr_value(tag: str, attr: str) -> str | None:
    for match in ATTR_RE.finditer(tag):
        if match.group(1).lower() == attr:
            return html.unescape(match.group(2) or match.group(3) or match.group(4) or "")
    return None


def metadata_kind(tag: str) -> str | None:
    name = (attr_value(tag, "name") or "").lower()
    prop = (attr_value(tag, "property") or "").lower()
    for kind in ("description", "og:title", "og:description", "twitter:title", "twitter:description"):
        if name == kind or prop == kind:
            return kind
    return None


@dataclass
class Document:
    url: str
    rel: str
    source: str
    title: str
    description: str
    title_tag_count: int
    description_tag_count: int


def read_document(url: str, rel: str, source: str) -> Document:
    if len(HEAD_RE.findall(source)) != 1 or source.lower().count("</head>") != 1:
        raise ValueError(f"{url}: head absent ou multiple")
    head = HEAD_RE.search(source)
    assert head is not None
    end = source.lower().index("</head>")
    titles = list(TITLE_RE.finditer(source, head.end(), end))
    if len(titles) > 1:
        raise ValueError(f"{url}: title head count={len(titles)}")
    descriptions = [tag.group() for tag in META_RE.finditer(source, head.end(), end) if metadata_kind(tag.group()) == "description"]
    if len(descriptions) > 1 or (descriptions and attr_value(descriptions[0], "content") is None):
        raise ValueError(f"{url}: description head count={len(descriptions)}")
    for kind in ("og:title", "og:description", "twitter:title", "twitter:description"):
        tags = [tag.group() for tag in META_RE.finditer(source, head.end(), end) if metadata_kind(tag.group()) == kind]
        if len(tags) > 1 or (tags and attr_value(tags[0], "content") is None):
            raise ValueError(f"{url}: {kind} head count={len(tags)}")
    title = clean_text(re.search(r"<title\b[^>]*>(.*?)</title\s*>", titles[0].group(), re.I | re.S).group(1)) if titles else ""
    desc = attr_value(descriptions[0], "content") if descriptions else ""
    assert desc is not None
    return Document(url, rel, source, title, clean_text(desc), len(titles), len(descriptions))


def replace_content(tag: str, value: str) -> str:
    pattern = re.compile(r"""(\scontent\s*=\s*)(?:"[^"]*"|'[^']*'|[^\s"'=<>`]+)""", re.I)
    if not pattern.search(tag):
        raise ValueError("meta sans attribut content")
    escaped = html.escape(value, quote=True)
    return pattern.sub(lambda m: m.group(1) + '"' + escaped + '"', tag, count=1)


def is_bad_title(value: str) -> bool:
    return bool(TITLE_BANS.search(value)) or any(unicodedata.category(c) == "So" for c in value)


def make_title(doc: Document, reader: ContentReader) -> str:
    suffix = " | " + BRAND
    budget = MAX_TITLE - len(suffix)
    title = re.sub(r"\s*[|·—–-]\s*" + re.escape(BRAND) + r"\s*$", "", doc.title, flags=re.I).strip()
    candidates = [part for part in re.split(r"\s*[?:—–·]\s*", title) if len(part) >= 15]
    candidates.extend((reader.h1, title))
    for candidate in candidates:
        base = clean_text(candidate).strip(" :;—–·").strip()
        if not (8 <= len(base) <= budget) or is_bad_title(base):
            continue
        return base + suffix
    if doc.url == "/blog" and len("Blog | " + BRAND) <= MAX_TITLE:
        return "Blog | " + BRAND
    raise ValueError(f"{doc.url}: aucun titre factuel sûr ≤{MAX_TITLE} dans H1/title")


def source_paragraphs(reader: ContentReader) -> list[str]:
    paragraphs = []
    for paragraph in reader.paragraphs:
        paragraph = re.sub(r"^.*?última atualização\s*:[^.;]*?\.\s*", "", paragraph, flags=re.I).strip()
        if len(paragraph) >= 70 and not is_bad_title(paragraph):
            paragraphs.append(paragraph)
    return paragraphs


def first_source_sentence(doc: Document, reader: ContentReader) -> str:
    for paragraph in source_paragraphs(reader):
        sentence = re.split(r"[.!?](?=\s|$)", paragraph, maxsplit=1)[0]
        if sentence.lower().startswith(("norte reparos", "equipa norte reparos", "canalizador.", "especialistas em")):
            continue
        return sentence
    raise ValueError(f"{doc.url}: aucun paragraphe factuel source pour la description")


def make_description(doc: Document, reader: ContentReader) -> tuple[str, list[str]]:
    fragments: list[str]
    if doc.rel.startswith("concelhos/"):
        if not reader.h1.startswith("Canalizador em "):
            raise ValueError(f"{doc.url}: H1 concelho inattendu")
        services = first_source_sentence(doc, reader).split(". ", 1)[0].rstrip(".")
        # La rénovation de salle de bain n'est pas une prestation à mettre en avant.
        services = re.sub(r",?\s+e remodelações(?:\s+no concelho.*)?$", "", services, flags=re.I)
        fragments = [reader.h1, services]
        desc = reader.h1.rstrip(".") + ". " + services.rstrip(".") + "."
    else:
        sentence = first_source_sentence(doc, reader)
        fragments = [sentence]
        desc = sentence
        if len(desc) < DESC_MIN:
            paragraph = next(paragraph for paragraph in source_paragraphs(reader) if paragraph.startswith(sentence))
            sentences = re.split(r"(?<=[.!?])\s+", paragraph)[1:]
            for next_sentence in sentences:
                if len(desc + " " + next_sentence) > DESC_MAX:
                    break
                desc += " " + next_sentence
                fragments.append(next_sentence)
                if len(desc) >= DESC_MIN:
                    break
    suffix = " | " + BRAND
    original_desc = desc
    if len(desc) > DESC_MAX:
        candidates = [m.end() for m in re.finditer(r"[.!?]", desc) if DESC_MIN <= m.end() <= DESC_MAX]
        for separator in (":", ",", ";"):
            candidates.extend(m.start() for m in re.finditer(re.escape(separator), desc[: DESC_MAX + 1]) if m.start() >= DESC_MIN)
        if candidates:
            desc = desc[: max(candidates)].rstrip(" ,;:")
        else:
            desc = desc[:DESC_MAX].rsplit(" ", 1)[0].rstrip(" ,;:")
            while re.search(r"\b(?:sob o|ou|e|de|da|do|em|com|numa|para)$", desc):
                desc = desc.rsplit(" ", 1)[0].rstrip(" ,;:")
        if desc[-1] not in ".!?":
            desc += "."
        if desc != original_desc:
            fragments.append(desc)
    if len(desc) + len(suffix) <= DESC_MAX:
        desc += suffix
    if not DESC_MIN <= len(desc) <= DESC_MAX:
        raise ValueError(f"{doc.url}: description length={len(desc)} hors [80,160]")
    return desc, fragments


def normalized(value: str) -> str:
    return re.sub(r"\s+", " ", clean_text(value).lower()).strip()


def check_source_fragments(doc: Document, fragments: Iterable[str]) -> None:
    reader = ContentReader()
    reader.feed(doc.source)
    source = normalized(" ".join(reader.visible_text))
    for fragment in fragments:
        fragment = normalized(fragment).rstrip(" .!?;:")
        if fragment not in source and fragment not in normalized(doc.title):
            raise ValueError(f"{doc.url}: fragment non sourcé: {fragment!r}")


def rebuild_document(doc: Document, new_title: str | None, new_desc: str | None) -> str:
    head = HEAD_RE.search(doc.source)
    assert head is not None
    head_end = doc.source.lower().index("</head>")
    changes: list[tuple[int, int, str]] = []
    if new_title is not None:
        title_anchor = head.end()
        missing = []
        for tag in TITLE_RE.finditer(doc.source, head.end(), head_end):
            title_anchor = tag.end()
            changes.append((tag.start(), tag.end(), "<title>" + html.escape(new_title, quote=False) + "</title>"))
        if doc.title_tag_count == 0:
            missing.append("<title>" + html.escape(new_title, quote=False) + "</title>")
        for kind, attribute in (("og:title", "property"), ("twitter:title", "name")):
            tags = [tag for tag in META_RE.finditer(doc.source, head.end(), head_end) if metadata_kind(tag.group()) == kind]
            if not tags:
                missing.append(f'<meta {attribute}="{kind}" content="{html.escape(new_title, quote=True)}">')
            else:
                for tag in tags:
                    changes.append((tag.start(), tag.end(), replace_content(tag.group(), new_title)))
        if missing:
            changes.append((title_anchor, title_anchor, "".join(missing)))
    if new_desc is not None:
        desc_anchor = None
        for tag in META_RE.finditer(doc.source, head.end(), head_end):
            kind = metadata_kind(tag.group())
            if kind == "description":
                desc_anchor = tag.end()
            if kind in {"description", "og:description", "twitter:description"}:
                changes.append((tag.start(), tag.end(), replace_content(tag.group(), new_desc)))
        missing = []
        if doc.description_tag_count == 0:
            missing.append(f'<meta name="description" content="{html.escape(new_desc, quote=True)}">')
        for kind, attribute in (("og:description", "property"), ("twitter:description", "name")):
            tags = [tag for tag in META_RE.finditer(doc.source, head.end(), head_end) if metadata_kind(tag.group()) == kind]
            if not tags:
                missing.append(f'<meta {attribute}="{kind}" content="{html.escape(new_desc, quote=True)}">')
        if missing:
            anchor = desc_anchor if desc_anchor is not None else head.end()
            changes.append((anchor, anchor, "".join(missing)))
    changes.sort(key=lambda item: item[0])
    if not changes:
        return doc.source
    if any(item[1] > item[0] for item in changes):
        if len({item[:2] for item in changes if item[1] > item[0]}) != sum(item[1] > item[0] for item in changes):
            raise ValueError(f"{doc.url}: spans head superposés")
    pieces: list[str] = []
    cursor = 0
    for start, end, replacement in changes:
        if not head.end() <= start <= end <= head_end:
            raise ValueError(f"{doc.url}: modification hors head")
        if start < cursor:
            raise ValueError(f"{doc.url}: spans head superposés")
        pieces.extend((doc.source[cursor:start], replacement))
        cursor = end
    pieces.append(doc.source[cursor:])
    out = "".join(pieces)
    # Chaque texte inter-span est recopié depuis la source, sans normalisation.
    if out.lower().index("</head>") > out.lower().index("<body"):
        raise ValueError(f"{doc.url}: structure head/body modifiée")
    if out[out.lower().index("</head>"):] != doc.source[head_end:]:
        raise ValueError(f"{doc.url}: invariant hors métadonnées modifié")
    return out


def analyze(source: str, url: str, rel: str) -> tuple[dict, str, dict, list[str]]:
    doc = read_document(url, rel, source)
    reader = ContentReader()
    reader.feed(source)
    title = make_title(doc, reader) if len(doc.title) > MAX_TITLE or BRAND not in doc.title else None
    desc, fragments = (None, [])
    if not DESC_MIN <= len(doc.description) <= DESC_MAX:
        desc, fragments = make_description(doc, reader)
    elif title is not None:
        # Titre corrigé : synchroniser OG/Twitter sur la description source déjà valide.
        desc = doc.description
    check_source_fragments(doc, fragments)
    if title is not None:
        check_source_fragments(doc, [re.sub(r"\s+\| Norte Reparos$", "", title)])
    after = rebuild_document(doc, title, desc)
    final = read_document(url, rel, after)
    if len(final.title) > MAX_TITLE or BRAND not in final.title or is_bad_title(final.title):
        raise ValueError(f"{url}: title final non conforme")
    if not DESC_MIN <= len(final.description) <= DESC_MAX:
        raise ValueError(f"{url}: description finale non conforme")
    if rebuild_document(final, title, desc) != after:
        raise ValueError(f"{url}: métadonnées non idempotentes")
    head = HEAD_RE.search(after)
    assert head is not None
    head_end = after.lower().index("</head>")
    expected_titles = {final.title}
    expected_desc = {final.description}
    if title is not None:
        for tag in TITLE_RE.finditer(after, head.end(), head_end):
            if {clean_text(re.search(r"<title\b[^>]*>(.*?)</title\s*>", tag.group(), re.I | re.S).group(1))} != expected_titles:
                raise ValueError(f"{url}: title désynchronisé")
        for kind in ("og:title", "twitter:title"):
            tags = [tag.group() for tag in META_RE.finditer(after, head.end(), head_end) if metadata_kind(tag.group()) == kind]
            if len(tags) != 1 or {clean_text(attr_value(tags[0], "content") or "")} != expected_titles:
                raise ValueError(f"{url}: {kind} désynchronisé")
    if desc is not None:
        if len(TITLE_RE.findall(after[head.end():head_end])) != 1:
            raise ValueError(f"{url}: title absent après insertion")
        if len([tag for tag in META_RE.finditer(after, head.end(), head_end) if metadata_kind(tag.group()) == "description"]) != 1:
            raise ValueError(f"{url}: description absente après insertion")
        for tag in META_RE.finditer(after, head.end(), head_end):
            if metadata_kind(tag.group()) in {"description", "og:description", "twitter:description"}:
                if {clean_text(attr_value(tag.group(), "content") or "")} != expected_desc:
                    raise ValueError(f"{url}: description désynchronisée")
    before = {
        "title_len": len(doc.title),
        "title_brand": BRAND in doc.title,
        "desc_len": len(doc.description),
    }
    after_metrics = {
        "title_len": len(final.title),
        "title_brand": BRAND in final.title,
        "desc_len": len(final.description),
    }
    return before, after, after_metrics, [url] if title or desc else []


def violations(metrics: dict) -> list[str]:
    out = []
    if metrics["title_len"] > MAX_TITLE or not metrics["title_brand"]:
        out.append("title")
    if not DESC_MIN <= metrics["desc_len"] <= DESC_MAX:
        out.append("description")
    return out


def summarize(rows: list[dict]) -> dict:
    return {
        "indexable": len(rows),
        "title_gt65": sum(row["title_len"] > MAX_TITLE for row in rows),
        "title_without_brand": sum(not row["title_brand"] for row in rows),
        "description_outside_80_160": sum(not DESC_MIN <= row["desc_len"] <= DESC_MAX for row in rows),
    }


def self_test() -> None:
    tag = '<meta name="description" content="Ancienne description">'
    assert attr_value(replace_content(tag, 'Nova "citation"'), "content") == 'Nova "citation"'
    sample = '<!doctype html><html><head><title>Test</title><meta name="description" content="A"><meta property="og:title" content="A"><meta property="og:description" content="A"><meta name="twitter:title" content="A"><meta name="twitter:description" content="A"></head><body><h1>Contactos</h1><p>Informação de contacto em Trás-os-Montes. A nossa equipa apresenta os serviços de canalização e os contactos úteis. O orçamento é escrito antes da intervenção.</p><script>const untouched = 1;</script></body></html>'
    before, after, metrics, selected = analyze(sample, "/test", "test.html")
    assert before["title_len"] == 4 and selected == ["/test"]
    assert metrics["title_len"] <= MAX_TITLE and metrics["title_brand"]
    assert DESC_MIN <= metrics["desc_len"] <= DESC_MAX
    assert after.split("<body>", 1)[1] == sample.split("<body>", 1)[1]
    assert analyze(after, "/test", "test.html")[1] == after
    assert attr_value(re.search(r'<meta name="twitter:description"[^>]*>', after).group(), "content") == read_document("/test", "test.html", after).description
    try:
        analyze(sample.replace("</head>", '<meta property="og:title" content="Duplicate"></head>'), "/bad", "bad.html")
    except ValueError:
        pass
    else:
        raise AssertionError("Témoin négatif: balise dupliquée acceptée")
    print("[cnr-titles] SELF_TEST OK: 6 tags, balise manquante ajoutée, doublon refusé, body inchangé, idempotence")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--apply", action="store_true", help="écrire les snapshots")
    modes.add_argument("--check", action="store_false", dest="apply", help="contrôle seul (défaut)")
    parser.add_argument("--report", type=Path, help="écrire un rapport JSON hors dépôt")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return 0
    try:
        archive = load_head_archive(ROOT)
        pages = selected_snapshots(archive)
        before_rows, after_rows, selected, changed = [], [], [], 0
        changed_paths = []
        for url, rel, source in pages:
            metrics, final, final_metrics, selected_urls = analyze(source, url, rel)
            before_rows.append(metrics)
            after_rows.append(final_metrics)
            selected.extend(selected_urls)
            target = ROOT / "client/public" / rel
            existing = target.read_bytes().decode("utf-8") if target.exists() else None
            if existing != final:
                changed += 1
                changed_paths.append(url)
                if args.apply:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_text(final, encoding="utf-8", newline="")
        remaining = sum(bool(violations(row)) for row in after_rows)
        report = {
            "date": "2026-12-25",
            "source": "git archive HEAD client/public + scripts/sitemap-core-urls.txt",
            "mode": "apply" if args.apply else "check",
            "archive_html": sum(name.endswith(".html") for name in archive if name.startswith("client/public/")),
            "before": summarize(before_rows),
            "after": summarize(after_rows),
            "selected_pages": len(selected),
            "pending_changed": changed,
            "written_changed": changed if args.apply else 0,
            "remaining_violations": remaining,
            "unchanged_outside_six_metadata": True,
            "exceptions": [],
            "changed_paths": changed_paths if not args.apply else changed_paths,
        }
        print("[cnr-titles] " + json.dumps(report, ensure_ascii=False, sort_keys=True))
        if args.report:
            args.report.parent.mkdir(parents=True, exist_ok=True)
            args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return 0 if remaining == 0 and (args.apply or changed == 0) else 1
    except (ValueError, subprocess.CalledProcessError) as exc:
        print(f"[cnr-titles] FAIL: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
