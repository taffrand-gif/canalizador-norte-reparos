# GATES — CNR bordure encadré prix en bleu (2026-12-19)

Périmètre : bordure de l'encadré prix (data-service-block) #dc2626 → #1E5F8C, 4 pages + générateur scripts/service-blocks-cnr.py. Texte, liens, tracking inchangés. ENR non touché.

| CHECK | EXPECT |
|---|---|
| `border:2px solid #dc2626` dans les 4 pages + générateur | 1 par fichier → 0 |
| `#dc2626` restant dans les 4 pages | 0 |
| Texte visible des 4 HTML vs base | identique |
| `python3 -m py_compile scripts/service-blocks-cnr.py` | OK |
| `npm run build` | EXIT=0, dist = source pour les 4 pages |
| Preview : 4 pages = build | oui |
