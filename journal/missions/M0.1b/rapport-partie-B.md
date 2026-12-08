# Rapport M0.1b — partie B

## 1. Exécutant, date, statut
Coordinateur Claude Code (Sonnet), 2026-12-06 → 2026-12-08. Statut : **terminée**, fusionnée dans `main` (`18e61bb`). Poussée sur `origin/main` (`b247bf9`) ; branche `mission/M0.1b` supprimée en local (jamais poussée sur `origin`).

## 2. Ce qui a été fait
- Étape 0 : inventaire conforme au brief. `dd1a393` M0.1b: corrections du chef de projet (B1).
- Étape 1 : règles et skills installées depuis les brouillons, `demo-zone.md` et `brouillons/` supprimés. `450007f` M0.1b: règles et skills corrigées, demo-zone retiré.
- Étape 2 : `scripts/verif_memoire.py` ajusté (périmètre, règle des chemins, obsolescence insensible à la casse, exceptions dans `scripts/verif_memoire_exceptions.txt`), test ajouté dans `tests/test_memoire.py`, périmètre reporté dans `.claude/agents/auditeur-memoire.md`. `caf0970` M0.1b: contrôle automatique ajusté, vert ; `bd4ecfe` ordre périmètre/méthode.
- Étape 3 : second audit Opus → `audit-2.md`. `77ef9bc`. Le chef de projet a corrigé (`0ff1783`).
- Étape 3c : installation des deux derniers brouillons, `src/polyinsider/data/__init__.py` ajouté. `e7fcdb7`.
- Étape 4 : quiz → `quiz-reponses.md`. `c3f468a`. Corrigé par le chef de projet : 30/30. `03fd385` (B2c coché, précision `reports/` vs rapport).
- Étape 5 : `git merge --no-ff mission/M0.1b` → `18e61bb` M0.1b: mémoire fiabilisée (source unique, contrôle automatique).

## 3. Résultats chiffrés
- Second audit : 39 problèmes (7 CONTRADICTION, 1 PÉRIMÉ, 12 DOUBLON, 13 AMBIGU, 6 INTROUVABLE), tous traités par le chef de projet. Pas de troisième audit (brief 3c).
- Contrôle automatique : 92 problèmes avant ajustement des faux positifs, puis 0.
- Quiz : 30/30 (correction du chef de projet).
- Fichiers : `missions/M0.1b/audit-2.md`, `missions/M0.1b/quiz-reponses.md`.

## 4. Tests
- `uv run pytest` : 37 passed, 1 xfailed (avant et après fusion).
- `uv run python scripts/verif_memoire.py` : Total 0 problème (avant et après fusion).

## 5. Écarts au brief et imprévus
- `python` seul est introuvable sous Windows (raccourci Microsoft Store) : tout est lancé par `uv run python`.
- Étape 3 : il restait des CONTRADICTION et un PÉRIMÉ, arrêt prévu par le brief ; reprise après les corrections (étape 3c ajoutée au brief).
- Étape 3c.4 : 2 problèmes (chemin `src/polyinsider/data/` inexistant, quasi-copie `geoblock`). Résolus par l'utilisateur (dossier créé) et le chef de projet (ROADMAP P5.2), sans que je touche à leurs fichiers.
- `.gitignore` (règle `data/`) ignore `src/polyinsider/data/__init__.py` : ajouté avec `git add -f`.
- Un fichier `.md` de la fiche auditeur : la ligne PÉRIMÉ a changé de numéro (16 → 18) en y ajoutant le périmètre ; l'exception du script a été mise à jour. Tout ajout de ligne avant elle casse l'exception.
- Le rapport est écrit sur `main` après la fusion (ordre du brief), pas sur la branche de mission.

## 6. Faits nouveaux
- Le script ignore les chemins dont le premier segment n'existe pas à la racine : un chemin mal orthographié dans un nouveau dossier racine ne serait pas détecté (vérifié par lecture du code).
- Remarque du bloc C du quiz : « Q24 » (sécurité des clés) n'est pas lié au ML ; la question 24 n'avait donc pas de piège dédié (hypothèse de l'agent, corrigée par le chef de projet).

## 7. Fichiers lus
`missions/M0.1b/brief-partie-B.md`, `scripts/verif_memoire.py`, `scripts/verif_memoire_exceptions.txt`, `tests/test_memoire.py`, `.claude/agents/auditeur-memoire.md`, `ROADMAP.md` (lignes 74, 86, 123), `docs/proprietaires.md` (ligne 20), `docs/ressources.md` (ligne 29), `missions/M0.1b/suivi.md`, diff des fichiers du chef de projet (stat seulement).

## 8. Questions ouvertes
- Aucune : `.gitignore` corrigé par le chef de projet (`/data/`, commit `b247bf9`), vérifié par `git check-ignore`.
