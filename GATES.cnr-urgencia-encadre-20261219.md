# GATES — CNR encadré urgencia en bleu (2026-12-19)

Périmètre : encadré d'appel des 19 pages urgencia-canalizador-* : fond #ff000015 → #EAF2F8, bordure #ff0000 → #1E5F8C. Fichiers statiques. Texte, liens, tracking inchangés. ENR non touché.

| CHECK | EXPECT |
|---|---|
| `ff0000` dans client/public/urgencia-canalizador-*.html | 19 fichiers → 0 |
| Texte visible des 19 HTML vs base | identique |
| `npm run build` | EXIT=0 ; 19/19 pages du build avec l'encadré bleu |
| Contraste du texte de l'encadré (Playwright) | aucun échec |
| Preview : échantillon = build | oui |
| Hors périmètre | bouton orange « Ligar: 928 484 451 » (#e65100→#f57c00, 2,7) et lien du pied de page (3,57), préexistants |
