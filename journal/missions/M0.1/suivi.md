# Suivi — M0.1 : restructurer la mémoire du projet

Une ligne par étape. Mise à jour par le chef de projet (étapes 1, 3) et le coordinateur (étapes 2, 4, 5, 6).

- [x] 1. Plan de découpage — chef de projet — 2026-12-04 — plan validé par l'utilisateur ; tableau de correspondance `correspondance.md` validé le 2026-12-04
- [x] 2. Branche `mission/M0.1` depuis `main` + mesure `/context` de départ — coordinateur — 2026-12-04 — branche `mission/M0.1` créée ; mesure de départ (Sonnet 5.5, nouvelle session) : total 60,0 k / 1,0 M tokens (6 %) ; fichiers mémoire 18,9 k (1,9 %) = `ROADMAP.md` 18,5 k + `CLAUDE.md` 0,4 k
- [x] 3. Écriture de `CLAUDE.md`, `ROADMAP.md` allégée, `docs/`, `journal/`, `boites/` — chef de projet — 2026-12-04 — `CLAUDE.md` 3,2 Ko (40 lignes, sans import) ; `ROADMAP.md` 10,7 Ko (au lieu de 41 Ko) ; brouillons des règles et skills dans `brouillons/`. Contrôle « rien de perdu » du chef de projet : seules manquent les lignes de titres et les règles reformulées. Relecture : étape 3b du brief `brief-etape4.md`
- [x] 4. `.claude/rules/`, skills, hook de propriété (depuis les brouillons du chef de projet) — coordinateur ; relecture : relecteur — brief : `brief-etape4.md` — 2026-12-05 — commits `9440757` et `2549da2`, voir `rapport-etape4.md`
- [x] 5. Vérifications : `/context`, script « rien de perdu », test du hook, quiz — coordinateur + relecteur — 2026-12-05 — hook : essai 2 refusé, 1 et 3 réussis ; mémoire 18,9 k → 1,4 k ; quiz 4/5 ; voir `rapport-etape5.md`
- [x] 6. Fusion dans `main`, push (accord de l'utilisateur), statut « Fait, à valider » — coordinateur ; validation : utilisateur — 2026-12-05 — fusion `--no-ff` dans `main`, pytest vert (32 passed, 1 xfailed) ; quiz 5/5 et 10/10
