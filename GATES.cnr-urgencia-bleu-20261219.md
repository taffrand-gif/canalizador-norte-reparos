# GATES — CNR boutons urgencia en bleu (2026-12-19)

Périmètre : fond des boutons tel: rouges (#ff0000 / #FF4444) → #1E5F8C sur 19 pages urgencia-canalizador-* et picheleiro-tras-os-montes (22 boutons). Pas de générateur trouvé dans scripts/ (fichiers statiques). Texte, liens, tracking inchangés. ENR non touché.

| CHECK | EXPECT |
|---|---|
| Boutons `<a href="tel:` à fond #ff0000/#FF4444 dans client/public | 22 sur 20 fichiers → 0 |
| Texte visible des 20 HTML vs base | identique |
| `npm run build` | EXIT=0 ; 20/20 pages du build avec le bouton bleu |
| Preview : échantillon de pages = build | oui |
| Hors périmètre | encadré autour du bouton sur 19 pages urgencia : bordure #ff0000 + fond #ff000015 |
