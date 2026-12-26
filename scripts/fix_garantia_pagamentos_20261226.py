#!/usr/bin/env python3
"""CNR — conformité garanties/paiements, faits Filipe du 2026-12-26.

--check : aucune écriture ; code 1 si une correction est nécessaire ou une
promesse non attribuée demeure. --apply : réécritures idempotentes, puis même
contrôle. Aucun prix, service, contact, téléphone, url ou moyen de paiement
n'est retiré. Les sources brutes et leurs copies HTML restent synchronisées.
Population : client/public/**/*.html, client/src/**/*.{ts,tsx,md},
content/blog/*.md. Les générateurs CNR n'émettent pas les anciennes promesses ;
les archives, audits, rapports, PAA et admin restent hors écriture.
"""
from __future__ import annotations

import argparse
import difflib
import html
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXCLUDED = {"_archive", "_audit", "_reports", "paa", "admin"}
CARD = "A garantia dos equipamentos e peças é a do fabricante."
PAYMENT = "Pagamento em dinheiro, Multibanco, MB Way, transferência bancária ou cartão. Fatura com NIF."
OLD_FAQ = "Sim, 2 anos garantia e fatura com NIF. MB Way e cartão aceites."
PERIOD = r"\d+(?:\s*[–-]\s*\d+)?\s*(?:anos?|mes(?:es)?)"
PRODUCT = re.compile(r"caldeira|esquentador|termoacumulador|torneira|autoclismo|máquina|equipamento|material|peça|bomba|marca", re.I)
NUMBERED = re.compile(rf"(?<![-\w])garantia\s+(?:de\s+|por\s+)?({PERIOD})(?![\w-])|({PERIOD})\s*(?:de\s+)?garantia(?!\s+do\s+fabricante)", re.I)


def population() -> list[Path]:
    files = [p for p in (ROOT / "client/public").rglob("*.html")]
    for folder in ("client/src", "content/blog"):
        files.extend(p for p in (ROOT / folder).rglob("*") if p.suffix in {".tsx", ".ts", ".md"})
    return sorted(p for p in files if p.is_file() and not set(p.relative_to(ROOT).parts) & EXCLUDED)


def protect_numbers(text: str) -> str:
    def period(m: re.Match) -> str:
        n = m.group(1) or m.group(2)
        n = re.sub(r"\s+", " ", n)
        prefix = text[max(0, m.start() - 180):m.start()]
        prefix = re.split(r"[.;!?<>\n]", prefix)[-1]
        # Une durée sans équipement, pièce ou marque ne confirme aucun délai.
        return f"garantia do fabricante ({n})" if PRODUCT.search(prefix) else "garantia do fabricante"
    text = NUMBERED.sub(period, text)
    # Les listes commerciales donnent une durée à un produit sans répéter « garantia ».
    return re.sub(r"((?:<(?:li|p)\b[^>]*>|[ \t]*(?:[-*][ \t]+)?[^\n<>:]{0,120}(?:esquentadores|torneiras|autoclismos):\s*))(\d+(?:\s*[–-]\s*\d+)?\s*anos)(?!\s*garantia)([^<\n]*)", lambda m: m.group(1) + f"garantia do fabricante ({m.group(2)})" + m.group(3), text, flags=re.I)


def replace_case(text: str, old: str, new: str) -> str:
    # Préserve la casse initiale du libellé de section, sans toucher au contenu.
    pattern = r"(?i)" + re.escape(old)
    def repl(m: re.Match) -> str:
        return new if m.group().isupper() else new[0].lower() + new[1:]
    return re.sub(pattern, repl, text)


def rewrite(text: str) -> str:
    text = text.replace(OLD_FAQ, PAYMENT)
    text = re.sub(r"\*\*Garantia\*\*\s+de\s+1\s+ano\s+mínimo\s+nos\s+trabalhos", CARD, text, flags=re.I)
    text = re.sub(r"Garantia\s+(?:até|mínima)\s+2\s+anos", CARD, text, flags=re.I)
    text = re.sub(r"Garantia\s+\(1-2\s+anos\)", CARD, text, flags=re.I)
    text = re.sub(r"\*\*Sim,\s*12\s+meses\*\*\s*\.\s*", CARD + " ", text, flags=re.I)
    text = re.sub(r"garantia\s+(?:de\s+)?12\s+meses\s+(?:em\s+(?:toda\s+a\s+)?)?mão\s+de\s+obra", CARD, text, flags=re.I)
    text = re.sub(r"12\s+meses\s+em\s+toda\s+a\s+mão\s+de\s+obra", CARD, text, flags=re.I)
    text = re.sub(r"12\s+meses(?:\*\*)?\s*(?:em\s+toda\s+a\s+)?mão\s+de\s+obra", CARD, text, flags=re.I)
    text = protect_numbers(text)
    text = re.sub(r"Trabalho executado com garantia(?:\.|;)?\s*", "", text, flags=re.I)
    # Ligne HTML / ligne Markdown dédiée à l'ancienne garantie labor.
    text = re.sub(r"^[ \t]*(?:[-*][ \t]+)?(?:garantia\s+(?:trabalho|de\s+mão\s+de\s+obra)|serviço\s+garantido\s+12\s+meses)[^\n]*\n?", "", text, flags=re.I | re.M)
    text = re.sub(r"<strong>Garantia\s+nos\s+trabalhos</strong>\s*—\s*Todos\s+os\s+serviços\s+incluem\s+garantia\s+de\s+mão\s+de\s+obra", CARD, text, flags=re.I)
    text = re.sub(r"<li\b[^>]*>[ \t]*(?:[•*-][ \t]+)?(?:Garantia\s+(?:trabalho|de\s+mão\s+de\s+obra|nos\s+trabalhos)|Serviço\s+garantido\s+12\s+meses)[ \t]*</li>", "", text, flags=re.I)
    text = replace_case(text, "garantia escrita", CARD)
    text = replace_case(text, "garantia por escrito", CARD)
    text = re.sub(r"garantia\s+de\s+mão\s+de\s+obra", CARD, text, flags=re.I)
    text = re.sub(r"Sim,\s*mesma\s+garantia\.", "Sim. " + CARD, text, flags=re.I)
    text = re.sub(r"(?:a\s+)?mesma\s+garantia", CARD, text, flags=re.I)
    text = re.sub(r"urgência\s+não\s+reduz\s+garantia", CARD, text, flags=re.I)
    # Garanties de confort propres à Norte, sans durée commerciale annoncée.
    text = re.sub(r"[Gg]arantia\s+(?:do\s+(?:serviço|trabalho\s+realizado|trabalho)|nos\s+(?:trabalhos|serviços)|na\s+arranjo|total|incluída|profissional|real|de\s+qualidade)", CARD, text)
    # Évite une double phrase dans le texte déjà attribué.
    text = re.sub(r"(?:Os\s+equipamentos\s+e\s+peças\s+têm\s+a\s+garantia\s+do\s+fabricante\.\s*){2,}", CARD + " ", text)
    text = re.sub(r"(A garantia dos equipamentos e peças é a do fabricante\.)\.+", r"\1", text)
    # Absence de promesse de délai ; formulation de fenêtre validée centrale.
    text = re.sub(r"\s*(?:—\s*)?[Gg]arantimos\s+resposta[^.!?<>]*[.!?]?", " A janela de chegada é confirmada por telefone e depende da situação operacional.", text)
    text = re.sub(r"[Gg]arantimos\s+atenção\s+imediata", "falamos sempre consigo ao telefone", text)
    text = re.sub(r"[Gg]arantimos\s+resposta[^.!?<>]*", "A janela de chegada é confirmada por telefone e depende da situação operacional.", text)
    text = re.sub(r"resposta rápida", "em resumo", text, flags=re.I)
    text = re.sub(r"tempos?\s+de\s+resposta\s+rápidos?\s+e\s+preços\s+fixos", "preços publicados", text, flags=re.I)
    text = replace_case(text, "preços fixos", "preços publicados")
    text = re.sub(r"\bmultibanco\b", "Multibanco", text)
    text = re.sub(r"\bnif\b", "NIF", text)
    text = re.sub(r"\bMBWAY\b", "MB Way", text)
    text = re.sub(r'(<div class="text-3xl font-black mb-2">)12 meses(</div>\s*<div class="text-white/80">)Garantia (?:Instalações|Arranjos)(</div>)', r'\1Equipamentos e peças\2Garantia do fabricante\3', text)
    return text


def compose(before: str) -> str:
    after = rewrite(before)
    trim = lambda line: re.sub(r"[ \t]+(?=\n|$)", "", line)
    old_lines = before.splitlines(keepends=True)
    new_lines = after.splitlines(keepends=True)
    output = []
    # Aligner sur le contenu normalisé distingue l'ordre des lignes vides.
    matcher = difflib.SequenceMatcher(None, [trim(line) for line in old_lines], [trim(line) for line in new_lines], autojunk=False)
    for tag, i, j, k, l in matcher.get_opcodes():
        if tag == "equal":
            output.extend(old_lines[i:j])
            continue
        chunk = new_lines[k:l]
        if tag == "replace" and (j - i) == (l - k):
            # Une ligne blanche réécrite reste la ligne blanche d'origine (skeleton hash FAQ CNR).
            chunk = [old_lines[i + t] if not old_lines[i + t].strip() and not chunk[t].strip() else trim(chunk[t]) for t in range(len(chunk))]
        else:
            chunk = [trim(line) for line in chunk]
        output.extend(chunk)
    return "".join(output)


def violations(text: str, path: Path) -> Counter:
    found = Counter()
    for label, pattern in (
        ("garantiz", r"garantiz\w*"),
        ("resposta_rápida", r"resposta\s+rápida"),
        ("iva_isento", r"IVA\s+isento"),
        ("preços_fixos", r"preços\s+fixos"),
        ("mão_obra", r"garantia\s+de\s+mão\s+de\s+obra"),
        ("travail_garanti", r"trabalho\s+executado\s+com\s+garantia"),
    ):
        found[label] = len(re.findall(pattern, text, flags=re.I))
    for m in re.finditer(r"garantia\s+(?:escrita|por\s+escrito)", text, flags=re.I):
        prefix = text[max(0, m.start() - 90):m.start()].lower()
        if "fabricante" not in prefix and not re.search(r"exig(?:ir|e)|[Cc]om\s+garantia", text[max(0, m.start() - 35):m.end()]):
            found["garantie_écrite_non_attribuée"] += 1
    for m in NUMBERED.finditer(text):
        prefix = text[max(0, m.start() - 70):m.start()].lower()
        if "fabricante" not in prefix:
            found["période_non_attribuée"] += 1
    # Cas historiques de promesses de mão de obra/confiance sans période.
    if path.suffix in {".html", ".tsx", ".ts", ".md"}:
        for pattern in (
            r"12\s+meses\s+em\s+toda\s+a\s+mão\s+de\s+obra",
            r"(?:mesma\s+garantia|urgência\s+não\s+reduz\s+garantia)(?!\s+do\s+fabricante)",
            r"todos\s+os\s+serviços\s+incluem\s+garantia(?!\s+do\s+fabricante)",
            r"serviço\s+garantido\s+12\s+meses",
            r'12\s+meses(?:\*\*)?\s*(?:mão\s+de\s+obra|em\s+toda\s+a\s+mão\s+de\s+obra)',
            r'(?:Garantia\s+(?:até|mínima)\s+2\s+anos|Garantia\s+\(1-2\s+anos\))',
            r'12 meses</div>\s*<div class="text-white/80">Garantia (?:Instalações|Arranjos)',
        ):
            found["promesse_labor"] += len(re.findall(pattern, text, flags=re.I))
    if path.suffix == ".html":
        try:
            from html.parser import HTMLParser
            HTMLParser(convert_charrefs=True).feed(text)
        except Exception:
            found["html_invalide"] += 1
    return +found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--apply", action="store_true")
    parser.add_argument("--verify-base", metavar="REV", help="Vérifie que origin/REV + mêmes réécritures = fichiers")
    parser.add_argument("--from-base", metavar="REV", help="Avec --apply : recompose depuis REV, sans autre écriture")
    args = parser.parse_args()
    if not args.check and not args.apply and not args.verify_base:
        parser.error("Choisir --check, --apply ou --verify-base")
    if args.from_base and not args.apply:
        parser.error("--from-base exige --apply")
    files = population()
    results = []
    changes: list[tuple[Path, str, str]] = []
    base_texts = {}
    if args.from_base:
        requested = [f"{args.from_base}:{path.relative_to(ROOT)}" for path in files]
        raw = subprocess.check_output(["git", "cat-file", "--batch"], cwd=ROOT, input=("\n".join(requested) + "\n").encode())
        offset = 0
        for path in files:
            header_end = raw.index(b"\n", offset)
            header = raw[offset:header_end].split()
            if header[-1] == b"missing":
                base_texts[path] = ""
                offset = header_end + 1
                continue
            size = int(header[2])
            start = header_end + 1
            base_texts[path] = raw[start:start + size].decode("utf-8")
            offset = start + size + 1
    for path in files:
        before = base_texts[path] if args.from_base else path.read_text(encoding="utf-8")
        after = compose(before)
        results.append((path, after))
        if after != before:
            changes.append((path, before, after))
    residual = Counter()
    for path, after in results:
        for k, n in violations(after, path).items():
            residual[k] += n
    if args.check or args.verify_base:
        for path, _, _ in changes:
            print(f"CHANGES {path.relative_to(ROOT)}")
    if args.verify_base:
        base = args.verify_base
        requested = [f"{base}:{path.relative_to(ROOT)}" for path, _, _ in changes]
        # git cat-file batch produit un en-tête + contenu + newline par fichier.
        raw = subprocess.check_output(["git", "cat-file", "--batch"], cwd=ROOT, input=("\n".join(requested) + "\n").encode())
        old_texts = []
        offset = 0
        for _ in requested:
            header_end = raw.index(b"\n", offset)
            header = raw[offset:header_end].split()
            size = int(header[2])
            start = header_end + 1
            old_texts.append(raw[start:start + size].decode("utf-8"))
            offset = start + size + 1
        for path, before, after in changes:
            old = old_texts.pop(0)
            if compose(old) != after:
                print(f"BASE_DRIFT {path.relative_to(ROOT)}")
                residual["base_drift"] += 1
    if args.apply:
        for path, _, after in changes:
            path.write_text(after, encoding="utf-8")
    print(f"POPULATION={len(files)} CHANGES={len(changes)} RESIDUAL={sum(residual.values())}")
    print("RESIDUAL_DETAILS=" + repr(dict(residual)))
    print("PUBLIC_HTML=" + str(sum(p.suffix == ".html" for p in files)))
    return 1 if residual or (args.check and changes) else 0


if __name__ == "__main__":
    sys.exit(main())
