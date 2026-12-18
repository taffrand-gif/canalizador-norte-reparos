# GATES — CNR H1 contraste (2026-12-18)

Périmètre : visuel seul (CSS). Aucun texte visible modifié. ENR non touché.

| CHECK | EXPECT |
|---|---|
| Scan contraste H1, 4 917 pages dist/public (WCAG, ratio < 3 = échec) | base 929 échecs → 0 hors exceptions listées |
| Exceptions acceptées | app.html (coquille SPA, H1 masqué au montage React) ; 3 pages orange noindex (2,80–2,84, texte large gras, préexistant) ; fuga-agua-macedo-de-cavaleiros (meta refresh, pas de H1) |
| HTML modifiés : texte hors `<style>` identique à la base | 3/3 identiques |
| `npm run build` | EXIT=0 |
| dist = source pour styles.css, enr-look.css | cmp identique |
| Preview Vercel : /styles.css et /enr-look.css = source ; GA4 collect_before_consent | identiques ; 0 |
