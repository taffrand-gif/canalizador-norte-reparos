# GATES — CNR encadré prix + encadrés CTA (2026-12-19)

Périmètre : visuel seul (CSS). Texte, prix, liens et tracking inchangés. ENR non touché.

| CHECK | EXPECT |
|---|---|
| Scan contraste `.cta-box h2/h3/p` + `[data-service-block] h2/p`, 311 pages qui les contiennent (ratio < 3 = échec) | base 252 éléments en échec → 12 (4 pages orange préexistantes, 2,84) |
| /precos encadré « Pedir orçamento » | texte #16191D, titre #144865 sur fond clair ; 0 échec < 3 |
| 2 HTML modifiés : texte hors `<style>` identique | 2/2 |
| `npm run build` | EXIT=0 |
| Preview : /styles.css, /enr-look.css = source ; /precos = build | oui |
| Hors périmètre | 4 blogs avec encadré orange #FF6B35 (2,84, lisible) ; CTA rouge #dc2626 de l'encadré prix (couleur, pas lisibilité) |
