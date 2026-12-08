# Rapport M0.1b, partie A

## 1. Exécutant, date, statut
Coordinateur Claude Code (Sonnet 5.5), 2026-12-06. Statut : **terminée** (étapes 0 à 4 ; pas de push de `mission/M0.1b`).

## 2. Ce qui a été fait
- Étape 0 : `main`, rien en avance sur `origin/main`, fichiers non commités conformes. Commit `35fe39a docs: chef de projet, décisions M0.1b et brief`, poussé sur `origin/main` (accord de l'utilisateur). Branche `mission/M0.1b` créée.
- Étape 1 : `51bdb22 M0.1b: archivage des missions M0.1 et M0.7 dans journal/missions/`. `git mv` des deux dossiers, `test-zone/` supprimé, deux paragraphes « Réponses attendues » de `journal/missions/M0.1/brief-etape5-6.md` remplacés par la ligne prévue. `.claude/agents/demo-zone.md` non touché.
- Étape 2 : `.claude/agents/auditeur-memoire.md` créé (Opus, Read/Grep/Glob). Audit lancé, rendu écrit tel quel dans `audit.md`.
- Étape 3 : `scripts/verif_memoire.py`, `scripts/verif_memoire_exceptions.txt` (vide), `tests/test_memoire.py` (un test par contrôle). Sortie ajoutée à `audit.md`.
- Commit `68a6e74 M0.1b: auditeur, script de contrôle, audit avant corrections`.

## 3. Résultats chiffrés
- Audit (`missions/M0.1b/audit.md`) : 68 problèmes sur 18 fichiers, environ 398 faits : 14 CONTRADICTION, 11 PÉRIMÉ, 8 AMBIGU, 10 INTROUVABLE, 25 DOUBLON.
- Contrôle automatique : 56 problèmes = 39 chemins, 7 obsolescence, 10 quasi-copies, 0 mission. Code de sortie 1.

## 4. Tests
`uv run pytest -q` : 33 passés, 1 xfail, 3 échecs (`test_chemins`, `test_obsolescence`, `test_quasi_copies`). Les anciens tests passent ; les échecs sont ceux attendus du contrôle de mémoire. `test_missions` passe.

## 5. Écarts au brief et imprévus
- La fiche `auditeur-memoire` n'a pas été chargée dans la session (Claude Code lit les fiches d'agents au démarrage). Audit fait par un agent générique Opus avec consigne identique et interdit d'écriture dans le prompt, donc sans la restriction d'outils. Aucune modification constatée. La fiche est disponible depuis.
- Le script suit le brief à la lettre. Faux positifs de chemins : routes d'API (`/v2/...`, 15), `flohhp/polyinsider`, noms nus (`users.parquet`, `suivi.md`, `audit.md`…). La fiche `auditeur-memoire.md` déclenche aussi des alertes (quasi-copie du brief, « obsolète »).
- `audit.md` est dans le périmètre `missions/M0.1b/*.md` : il fera échouer le script en permanence (citations de chemins et de « obsolète »). À trancher.
- Le remplacement du premier paragraphe « Réponses attendues » a aussi retiré la fin de sa ligne (« Note le score… »), car c'était la même ligne.
- Python n'est pas dans le PATH de Git Bash : scripts lancés via `uv run python`.
- Le script force la sortie en UTF-8 (sinon la redirection Windows corrompt les accents).

## 6. Faits nouveaux
- Les 68 problèmes de `audit.md` (statut : relevés par l'auditeur Opus, non encore vérifiés par un tiers). Points urgents : `CLAUDE.md:12` ambigu et contradictoire avec la ligne 17 ; état mélangé dans `docs/signaux-mitts-ofir.md` lignes 6 à 8.
- `ROADMAP.md` indique M0.1 « En cours », archivée dans `journal/missions/` : à décider avec le chef de projet.

## 7. Questions ouvertes
- Comment traiter `audit.md` et les faux positifs (exclure du périmètre, affiner les règles, ou exceptions) ?
- Que devient `demo-zone.md`, dont la zone n'existe plus (M0.2) ?
- Relancer l'audit avec la fiche `auditeur-memoire` réelle pour la partie B ?
