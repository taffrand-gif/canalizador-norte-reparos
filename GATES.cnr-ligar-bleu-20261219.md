# GATES — CNR boutons Ligar en bleu (2026-12-19)

Périmètre : couleur de fond du bouton « Ligar » de l'encadré prix (data-service-block), 4 pages + générateur scripts/service-blocks-cnr.py. Texte, lien tel:, onclick de tracking inchangés. ENR non touché.

| CHECK | EXPECT |
|---|---|
| Occurrences `trackTelClick(...)" style="background:#dc2626` dans les 4 pages + générateur | 1 par fichier → 0 |
| Diff des 4 HTML | 1 ligne chacun, texte visible identique |
| `python3 -m py_compile scripts/service-blocks-cnr.py` | OK |
| `npm run build` | EXIT=0, dist = source pour les 4 pages |
| Preview : 4 pages = build | oui |
| Hors périmètre | bordure rouge de l'encadré ; 22 boutons tel: rouges (#ff0000/#FF4444) sur 20 pages urgencia-canalizador-* et picheleiro-tras-os-montes |
