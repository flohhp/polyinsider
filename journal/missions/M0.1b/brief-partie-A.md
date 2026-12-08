# Brief — M0.1b, partie A : archiver, auditer, contrôler automatiquement

- Rédigé par : chef de projet (chat claude.ai), 2026-12-06 — mission critique, principes validés par l'utilisateur le 2026-12-05 (`docs/decisions.md`)
- Exécutant : coordinateur Claude Code (Sonnet) + un sous-agent auditeur (Opus, lecture seule)
- But de M0.1b : une seule version vivante de chaque information dans la mémoire des agents (niveaux 1 à 3). La partie B (après les corrections du chef de projet) fera repasser le contrôle automatique et un quiz de 30 questions.

## Étape 0 — inventaire
1. `git branch --show-current` (attendu : `main`), `git status`, `git log --oneline origin/main..main`.
   Attendu, non commités, écrits par le chef de projet : `ROADMAP.md`, `docs/decisions.md`, `journal/2026-12.md`, la feuille de route humaine, `missions/M0.1b/`. Autre écart : ⏸.
2. ⏸ Proposer un commit sur `main` : `docs: chef de projet, décisions M0.1b et brief`. Puis ⏸ proposer le push.
3. `git switch -c mission/M0.1b`.

## Étape 1 — archiver les missions terminées (règle validée : niveau 4)
1. `git mv missions/M0.1 journal/missions/M0.1` et `git mv missions/M0.7 journal/missions/M0.7` (créer `journal/missions/` si besoin).
2. Supprimer `journal/missions/M0.1/test-zone/` (fichiers de test du hook). Ne pas toucher à `.claude/agents/demo-zone.md` (son sort sera réglé par M0.2).
3. Dans `journal/missions/M0.1/brief-etape5-6.md`, remplacer chacun des deux paragraphes commençant par « Réponses attendues » par la seule ligne : `(Réponses retirées le 2026-12-06 : les réponses des quiz ne restent jamais dans le dépôt.)`. Ne rien changer d'autre.
4. Commit : `M0.1b: archivage des missions M0.1 et M0.7 dans journal/missions/`.

## Étape 2 — audit de la mémoire par un auditeur Opus en lecture seule
1. Crée `.claude/agents/auditeur-memoire.md` :
   - `model: opus`, `tools: Read, Grep, Glob` (rien d'autre : pas de Bash, pas d'écriture) ;
   - description : « Audite la mémoire du projet (fichiers lus par les agents) et signale doublons, contradictions, textes périmés, ambiguïtés et informations introuvables. Lecture seule. » ;
   - instructions (corps du fichier), reprenant la méthode ci-dessous.
2. Lance-le avec cette consigne :
   - **Périmètre** (niveaux 1 à 3) : `CLAUDE.md`, `.claude/rules/*.md`, `.claude/skills/*/SKILL.md`, `.claude/agents/*.md`, `ROADMAP.md`, `docs/*.md`, `boites/*.md`, `missions/M0.1b/*.md`. **Hors périmètre** : `journal/`, `src/`, `tests/`, `data/`, `papiers scientifiques/`, `Aide et explications/`.
   - **Méthode** : (a) lire chaque fichier du périmètre en entier ; (b) relever chaque fait (règle, chiffre, chemin, critère, format, rôle, statut, date) dans un tableau `sujet | valeur | fichier:ligne` ; (c) regrouper par sujet ; (d) classer chaque problème en **DOUBLON** (même fait à deux endroits, même identique), **CONTRADICTION** (valeurs différentes), **PÉRIMÉ** (texte qui ne correspond plus aux décisions de `docs/decisions.md` ou au statut de `ROADMAP.md`, texte barré, « obsolète », « ancienne version »), **AMBIGU** (phrase lisible de deux façons), **INTROUVABLE** (information importante noyée dans une longue ligne ou absente de l'endroit où un agent la chercherait) ; (e) pour chaque problème : fichiers et lignes, citation courte, et le fichier qui devrait être la **source unique**.
   - **Rendu** : le tableau des problèmes, trié par gravité (CONTRADICTION et PÉRIMÉ d'abord), puis le nombre de faits relevés par fichier.
3. Écris son rendu **sans le modifier** dans `missions/M0.1b/audit.md` (en-tête : date, modèle, périmètre). ⏸ Montre à l'utilisateur le nombre de problèmes par catégorie.

## Étape 3 — contrôle automatique `scripts/verif_memoire.py`
Python, bibliothèque standard seulement. Utilisable en ligne de commande (`uv run python scripts/verif_memoire.py`, code de sortie 1 s'il y a des problèmes) et depuis un test pytest `tests/test_memoire.py` (un test par contrôle). Périmètre : le même qu'à l'étape 2. Contrôles :
1. **Chemins** : tout chemin entre accents graves (`` ` ``) qui ressemble à un fichier ou dossier du dépôt (contient `/` ou finit par `.md`, `.py`, `.toml`, `.csv`, `.parquet`) doit exister. Ignorer : les chemins avec `<…>` ou `*`, les URL, et ceux qui commencent par `data/` ou `reports/` (fichiers futurs ou hors Git).
2. **Obsolescence** : aucune ligne ne doit contenir `~~`, « obsolète », « Ancienne version » ou « ancienne version ».
3. **Quasi-copies** : pour toutes les phrases ou lignes d'au moins 60 caractères, deux lignes de **fichiers différents** dont le ratio `difflib.SequenceMatcher` est ≥ 0,85 sont signalées. Exceptions possibles via `scripts/verif_memoire_exceptions.txt` (une paire `fichier:ligne | fichier:ligne` par ligne, avec une justification après `#`) ; fichier créé vide.
4. **Missions** : chaque sous-dossier de `missions/` doit correspondre à une mission dont le statut dans le tableau de `ROADMAP.md` (section 2) n'est ni « Fait » ni « Fait ✔ ».
Lance-le, puis ajoute sa sortie complète à la fin de `missions/M0.1b/audit.md` (section « Contrôle automatique, avant corrections »). Il est **normal** qu'il échoue à ce stade : ne corrige rien dans les fichiers du chef de projet.
`uv run pytest` : les anciens tests doivent passer ; les nouveaux tests de mémoire peuvent échouer, à signaler.
Commit : `M0.1b: auditeur, script de contrôle, audit avant corrections`.

## Étape 4 — rapport
`missions/M0.1b/rapport-partie-A.md` (skill `rapport-de-mission`) ; cocher les étapes dans `missions/M0.1b/suivi.md` ; commit. Pas de push de `mission/M0.1b` sans ⏸.
Termine par : « Partie A terminée, tu peux prévenir le chef de projet. »

## Interdits
- Ne pas modifier `CLAUDE.md`, `ROADMAP.md`, `docs/`, `boites/`, la feuille de route humaine ni les fichiers de `journal/` (sauf les déplacements et le remplacement prévus à l'étape 1).
- Ne pas modifier `.claude/settings.json`, `.claude/rules/`, `.claude/skills/`, ni le hook sans ⏸.
- Pas de `--force`, `reset --hard`, `rebase`, `clean`. Ne pas toucher à `data/`, `_sauvegardes/`, `.env`.

## Budget
Opus pour l'auditeur uniquement (une passe), Sonnet pour le reste. Au-delà d'environ une heure ou en cas d'imprévu : s'arrêter et rendre compte.
