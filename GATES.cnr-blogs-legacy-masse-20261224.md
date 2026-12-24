# GATES.md — CNR lot de masse blogs : legacy interdit (« 24h/7 », « sem compromisso »)
BASE: 99dd40f745 (origin/main, après merges #811/#812)
HEAD: f312465f76b18550bfabb9d86dfcac73af67c371
POPULATION: client/public/blog/*.html (923 fichiers) — hors blogs = 1559 fichiers client/public avec « 24h/7 » : HORS LOT (signalé)
FILES_SHA256: 10b485fd9cee6b434dc445e2216b10de050315a76c3e73768f8fe5fbcf4fd671
POPULATION: 5415 (--served, HEAD f312465f76)
BRANCH: fix/cnr-blogs-legacy-masse-20261224 (PR CNR #813)

## Objectif mesurable (1 ligne)
0 occurrence de « 24h/7 » (regex `24h\s*/\s*7`) et de « sem compromisso » (insensible casse) dans les 923 blogs servis ; seuls ajouts de texte = wording canonique `availability.wording_pt_pt` (« Atendimento telefónico 24h/24, 7 dias por semana ») et « orçamento por escrito antes da intervenção ».

## Source active (preuve chemin:ligne)
- Interdits : `_governance/20-BUSINESS-FACTS.json` availability.wording_pt_pt (« Atendimento telefónico 24h/24, 7 dias por semana. ») ; `_governance/30-CONTENT-DOCTRINE.md` l.24 (R145 : « 24h/24, 7 dias » autorisé selon availability, délais chiffrés interdits) ; doctrine contenu : « sem compromisso » interdit (règle R12/legacy appliquée lot #812).
- Remplacement orçamento : `20-BUSINESS-FACTS.json` offers.description « Orçamento escrito antes da intervenção. » (déjà utilisé hub + 12 blogs #812).
- Blogs : statiques, aucun générateur (absents de scripts/prerender-*.mjs).

## Règles (exactes, idempotentes)
| # | Motif (avant) | Après |
|---|---|---|
| R1 | `Sim, Atendemos 24h/7 dias` | `Sim. Atendimento telefónico 24h/24, 7 dias por semana` |
| R2 | `Atendemos 24h/7 dias` | `Atendimento telefónico 24h/24, 7 dias por semana` |
| R3 | `Estamos disponíveis 24h/7 dias` | `Atendimento telefónico 24h/24, 7 dias por semana` |
| R4 | `Disponível 24h/7 dias` | `Atendimento telefónico 24h/24, 7 dias por semana` |
| R5 | `orçamento por escrito antes da intervençãoo e sem compromisso` (typo) | `orçamento por escrito antes da intervenção` |
| R6 | `(O )?orçamento por escrito e sem compromisso` (casse O/o) | `orçamento por escrito antes da intervenção` (casse conservée) |
| R7 | `O orçamento é por escrito e sem compromisso` | `O orçamento é por escrito e entregue antes da intervenção` |
| R8 | `orçamento por escrito sem compromisso` (casse) | `orçamento por escrito antes da intervenção` (casse conservée) |
| R9 | `Receba orçamento por escrito e sem compromisso` | `Receba orçamento por escrito antes da intervenção` |
| R10 | `Oferecemos orçamento por escrito sem compromisso` | `Oferecemos orçamento por escrito antes da intervenção` |
| R11 | 9 phrases hors gabarit (liste exacte R11 dans le script, chacune 1×) | réécriture minimale PT-PT sans « sem compromisso » |
| R12–R19 | 14 résidus hors gabarit (dry-run) : « Atendimento 24h/7d/7 dias », « Atendimento 24h/7 dias. », « emergências 24h/7d », « (24h/7) », « Service : 24h/7, 365 jours par an », « orçamento sem compromisso »… | CANON / retrait du chiffre |

## Gate
- Motif : 766 blogs « Atendemos 24h/7 » (mesure 2026-12-24, main 99dd40f745) ; 1022 « sem compromisso » dans 692 blogs ; gabarits de masse générés en août 2026 (ancien wording).
- Attendu (résiduel, HEAD) : `grep -rEi '24h\s*/\s*7' client/public/blog` = 0 fichier ; `grep -ri 'sem compromisso' client/public/blog` = 0 ; hors-blogs inchangé (1559 fichiers).
- Témoins positifs : « Atendimento telefónico 24h/24, 7 dias por semana » présent dans chaque fichier modifié qui avait R1–R4 ; « orçamento por escrito antes da intervenção » présent ; tel `+351928484451` + `wa.me/351928484451` présents ; prix 70 €/h (R12) inchangés.
- Témoin négatif légitime : fichier blog sans aucun motif = blob identique (SHA) ; `/canalizador-braganca.html` inchangée.
- Invariants protégés : title, H1, canonical, robots, JSON-LD valide (json.loads de chaque bloc), tel, WhatsApp, CTA, prix — aucune exception.
- Régénération : pas de générateur → re-run du script idempotent = 0 remplacement (2e exécution).

## Chaîne de preuve visée
source → build → grep HEAD → preview (production sur GO merge)

## STOP autorisés
valeur métier manquante · conflit de PR · base changée · preview inaccessible · périmètre dépassé

## Commande de clôture
python3 ~/agents/done-gate/done-gate.py --repo ~/work/Sites/canalizador-norte-reparos --base 99dd40f745 --ref <HEAD> --gates GATES.cnr-blogs-legacy-masse-20261224.md --served --served-root client/public --pilot --expect <R hors lot> --pattern '24h\s*/\s*7|sem compromisso' --lot-files-expect 784 --lot-before-expect 4037 --regen-mode replay --regen-cmd '<script> --apply' --build-cmd 'npm run build' --level preview
