#!/usr/bin/env python3
"""Retire la promesse « Sem custo: Se voltar entupir » et les garanties de 30-90 dias
des deux articles prix CNR (aucune gratuité ; garantie du fabricant seulement,
_governance 20-BUSINESS-FACTS.json warranty, Filipe 2026-10-13 et 2026-12-15).
"""
import pathlib, sys

FAB = "<li><strong>Garantia:</strong> do fabricante nos materiais e equipamentos</li>"
REPL = {
    "client/public/blog/quanto-custa-desentupimento.html": [
        ("<li><strong>Garantia:</strong> Mínimo 30 " + "dias</li>", FAB),
        ("<h2>✅ Garantia</h2><p><strong>Serviço profissional deve garantir:</strong></p><ul style=\"font-size:16px\">"
         "<li><strong>Mínimo 30 " + "dias:</strong> Mesmo problema</li><li><strong>Sem " + "custo:</strong> Se voltar entupir</li>"
         "<li><strong>Por escrito:</strong> Na fatura</li><li><strong>Exceções:</strong> Mau uso, objeto novo</li></ul>",
         "<h2>✅ Garantia</h2><ul style=\"font-size:16px\"><li><strong>Materiais e equipamentos:</strong> garantia do fabricante</li>"
         "<li><strong>Fatura:</strong> com NIF</li></ul>"),
    ],
    "client/public/blog/quanto-custa-reparar-fuga-agua.html": [
        ("<li><strong>Garantia:</strong> Mínimo 30 " + "dias</li>", FAB),
        ("<h2>✅ Garantia Arranjo</h2><p><strong>Profissional sério garante:</strong></p><ul style=\"font-size:16px\">"
         "<li><strong>Mínimo 30 " + "dias:</strong> Mesma fuga</li><li><strong>Ideal 60-90 " + "dias:</strong> Melhor</li>"
         "<li><strong>Materiais:</strong> Garantia fabricante</li><li><strong>Mão obra:</strong> Garantia " + "empresa</li>"
         "<li><strong>Por escrito:</strong> Na fatura</li></ul>",
         "<h2>✅ Garantia</h2><ul style=\"font-size:16px\"><li><strong>Materiais e equipamentos:</strong> garantia do fabricante</li>"
         "<li><strong>Fatura:</strong> com NIF</li></ul>"),
    ],
}


def fix_for(name, text):
    for path, pairs in REPL.items():
        if name.endswith(path):
            for old, new in pairs:
                text = text.replace(old, new)
    return text


def main():
    for path in REPL:
        p = pathlib.Path(path)
        t = p.read_text(encoding="utf-8")
        n = fix_for(path, t)
        if n != t:
            p.write_text(n, encoding="utf-8")
            print("modifié", path)


if __name__ == "__main__":
    sys.exit(main())
