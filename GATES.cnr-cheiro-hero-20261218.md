# GATES — CNR hero cheiro-mau-canalizacao (2026-12-18)

Périmètre : visuel seul (CSS dans le `<style>` de la page + même bloc dans scripts/prerender-guias-cnr.mjs). Texte inchangé. ENR non touché.

| CHECK | EXPECT |
|---|---|
| Texte hors `<style>` de cheiro-mau-canalizacao.html vs base | identique |
| `node --check scripts/prerender-guias-cnr.mjs` | OK |
| `npm run build` | EXIT=0 ; dist = source pour la page |
| Couleurs calculées du hero (Playwright, 1280 et 390 px) | badge, H1, paragraphe, spans blancs ; appel blanc sur #1E5F8C ; WhatsApp #062d16 sur #25d366 |
| Seule page à hero `style="background-image: linear-gradient` parmi les 36 pages de la coquille | 1/36 |
| Preview : page = build ; GA4 collect_before_consent | identique ; 0 |
| Hors périmètre | /images/emergency-plumber.jpg en 404 (préexistant, prod) |
