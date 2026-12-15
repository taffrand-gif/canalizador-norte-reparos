#!/usr/bin/env python3
"""CNR: client/public/llms-full.txt devient une copie exacte de client/public/llms.txt.

Constat 2026-12-15 : llms-full.txt (1,5 Ko, date 2026-11-03) était plus pauvre que
llms.txt (7,3 Ko, à jour 2026-12-10). Même règle que ENR/EU : les deux fichiers
sont identiques. Idempotent.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "client/public/llms.txt"
DST = ROOT / "client/public/llms-full.txt"


def fix_for(name, text):
    if name == "client/public/llms-full.txt":
        return SRC.read_text(encoding="utf-8")
    return text


def main():
    new = SRC.read_text(encoding="utf-8")
    if DST.read_text(encoding="utf-8") != new:
        DST.write_text(new, encoding="utf-8")
        print("llms-full.txt mis à jour")
    else:
        print("llms-full.txt déjà identique")


if __name__ == "__main__":
    main()
