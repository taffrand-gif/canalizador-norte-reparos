# GATES — CNR image hero cheiro-mau (2026-12-18)

Périmètre : ajout d'un fichier image au chemin déjà référencé (`/images/emergency-plumber.jpg`, 404 en prod). HTML et code inchangés. ENR non touché.

## Source active
- Photo de banque CC0 déjà en prod sur l'accueil CNR (#743) : Wikimedia Commons, « 247 Home Rescue sink tap plumbing water running », CC0. GO Filipe 2026-12-18 « corrige l'image hero cheiro-mau avec photo de banque ». Commons search indisponible (cirrussearch-too-busy-error) : réutilisation de la photo déjà validée.

| CHECK | EXPECT |
|---|---|
| `cmp` images/emergency-plumber.jpg vs images/home/hero-canalizador.jpg | identiques |
| Diff du lot | 1 image + ce fichier GATES, aucun HTML/TS |
| `npm run build` | EXIT=0 ; dist/public/images/emergency-plumber.jpg présent |
| Captures Playwright 1280 et 390 px | photo visible sous le voile sombre ; texte et CTA lisibles |
| Preview : /images/emergency-plumber.jpg 200 image/jpeg, octets = source | oui |
| Pages qui en bénéficient | cheiro-mau-canalizacao.html (statique) + EmotionalHero.tsx par défaut (CanoRebentado, FugaAguaUrgente, CheiroMauCanalizacao, EsquentadorAvariado, rendu React) |
