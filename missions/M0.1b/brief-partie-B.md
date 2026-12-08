# Brief — M0.1b, partie B : appliquer, contrôler, quiz de 30 questions, fusion

- Rédigé par : chef de projet (chat claude.ai), 2026-12-06 — mission critique
- Exécutant : coordinateur Claude Code (Sonnet) ; 3 sous-agents Haiku neufs pour le quiz
- Contexte : `missions/M0.1b/audit.md` (68 problèmes + 56 du contrôle automatique) et `missions/M0.1b/rapport-partie-A.md`. Le chef de projet a corrigé ses fichiers (B1, voir `journal/2026-12.md`, entrée du 2026-12-06).

## Étape 0 — inventaire
`git branch --show-current` (attendu : `mission/M0.1b`) et `git status`. Attendu, modifiés par le chef de projet : `CLAUDE.md`, `ROADMAP.md`, `docs/` (5 fichiers), `boites/` (2 fichiers), `journal/2026-12.md`, la feuille de route humaine, `missions/M0.1b/suivi.md` ; nouveaux : ce brief et `missions/M0.1b/brouillons/`. Autre écart : ⏸.
Commit : `M0.1b: corrections du chef de projet (B1)`.

## Étape 1 — fichiers de `.claude/` (depuis les brouillons, sans en changer le contenu)
1. `missions/M0.1b/brouillons/rules-signaux.md` → `.claude/rules/signaux.md` ; `rules-donnees.md` → `.claude/rules/donnees.md`.
2. `skill-brief-de-mission.md` → `.claude/skills/brief-de-mission/SKILL.md` ; `skill-rapport-de-mission.md` → `.claude/skills/rapport-de-mission/SKILL.md` ; `skill-maj-feuilles-de-route.md` → `.claude/skills/maj-feuilles-de-route/SKILL.md`.
3. Supprimer `.claude/agents/demo-zone.md` (sa zone n'existe plus ; le hook et ses tests restent, ils serviront à M0.2).
4. Supprimer le dossier `missions/M0.1b/brouillons/` une fois les copies faites.
Commit : `M0.1b: règles et skills corrigées, demo-zone retiré`.

## Étape 2 — ajuster `scripts/verif_memoire.py` (décisions du chef de projet sur les faux positifs)
1. **Périmètre** : `CLAUDE.md`, `.claude/rules/*.md`, `.claude/skills/*/SKILL.md`, `.claude/agents/*.md`, `ROADMAP.md`, `docs/*.md`, `boites/*.md`, et dans `missions/<ID>/` **seulement `suivi.md`**. Les briefs, rapports et audits sont des documents de travail qui citent volontairement d'autres textes : hors périmètre. Même périmètre à reporter dans `.claude/agents/auditeur-memoire.md`.
2. **Chemins** : ne vérifier qu'un texte entre accents graves qui (a) contient `/` et dont le premier segment existe à la racine du dépôt (`src/`, `docs/`, `tests/`, `scripts/`, `.claude/`, `journal/`, `boites/`, `missions/`, `notebooks/`, `papiers scientifiques/`, `Aide et explications/`…), ou (b) est le nom d'un fichier de la racine (`CLAUDE.md`, `ROADMAP.md`, `pyproject.toml`…). Ignorer en plus : ce qui commence par `/` (routes d'API), par `mission/` (branches), par `http`, ce qui contient `<` ou `*`, ce qui commence par `data/` ou `reports/`, et un chemin suivi sur la même ligne de « (à créer) ». Les noms de fichiers seuls (sans `/`) ne sont pas vérifiés.
3. **Obsolescence** : marqueurs `~~`, « obsolète », « ancienne version » (sans tenir compte des majuscules). Exceptions par `fichier:ligne # justification` dans `scripts/verif_memoire_exceptions.txt` ; y ajouter la ligne de `.claude/agents/auditeur-memoire.md` qui définit la catégorie PÉRIMÉ (elle cite ces marqueurs pour les décrire).
4. **Quasi-copies** et **missions** : inchangés.
5. Tests à jour ; `uv run python scripts/verif_memoire.py` doit afficher **0 problème** et `uv run pytest` être entièrement vert. S'il reste des problèmes : ⏸, ne corrige pas les fichiers du chef de projet, liste-les dans le rapport.
Commit : `M0.1b: contrôle automatique ajusté, vert`.

## Étape 3 — second audit Opus, avec la vraie fiche
Lance l'agent `auditeur-memoire` (la fiche existe maintenant ; si elle n'est pas chargée, demande à l'utilisateur de relancer Claude Code, puis `/clear`). Même méthode et même périmètre que dans l'étape 2.1. Écris son rendu tel quel dans `missions/M0.1b/audit-2.md`. ⏸ Montre le décompte par catégorie. S'il reste des CONTRADICTION ou PÉRIMÉ : s'arrêter et rendre compte (le chef de projet corrigera avant le quiz).

## Étape 3c — après les corrections du second audit (ajouté le 2026-12-06)
Le second audit (`audit-2.md`, 39 problèmes) a été traité par le chef de projet (voir `journal/2026-12.md`, entrée « B2b »). Pas de troisième audit : le quiz sert de contrôle final.
1. `git status` et `git diff` : vérifier les fichiers modifiés par le chef de projet (`CLAUDE.md`, `ROADMAP.md`, les 5 fichiers de `docs/`, `missions/M0.1b/suivi.md`, `journal/2026-12.md`, la feuille de route humaine) et les nouveaux brouillons. Commit : `M0.1b: corrections du second audit (chef de projet)`.
2. Copier sans les modifier `missions/M0.1b/brouillons/skill-maj-feuilles-de-route.md` → `.claude/skills/maj-feuilles-de-route/SKILL.md` et `missions/M0.1b/brouillons/rules-signaux.md` → `.claude/rules/signaux.md`, puis supprimer `missions/M0.1b/brouillons/`.
3. Dans `.claude/agents/auditeur-memoire.md`, vérifier que le périmètre est bien celui de l'étape 2.1 (dans `missions/<ID>/`, seulement `suivi.md`).
4. `uv run python scripts/verif_memoire.py` → 0 problème ; `uv run pytest` vert. Sinon : ⏸ et rendre compte.
5. Cocher B2 et B2a dans `suivi.md` (B2b est coché par le chef de projet). Commit : `M0.1b: installation des corrections, contrôle vert`.

## Étape 4 — quiz de 30 questions
Trois sous-agents **neufs** (Haiku, lecture seule : Read, Grep, Glob), un par bloc. Consigne identique pour chacun : « Réponds à ces questions sur le projet en lisant le moins de fichiers possible. Pour chaque réponse, donne le fichier et la ligne où tu l'as trouvée. Termine par la liste de tous les fichiers ouverts. Ne lis ni `journal/` ni `missions/` sauf si une question l'exige. »
Recopie leurs réponses **telles quelles**, sans les corriger, dans `missions/M0.1b/quiz-reponses.md`. C'est le chef de projet qui corrige (les réponses attendues ne sont pas dans le dépôt). Commit : `M0.1b: réponses brutes du quiz`.
⏸ Dis à l'utilisateur : « Quiz passé, tu peux prévenir le chef de projet pour la correction. » Ne fusionne pas avant sa correction.

**Bloc A**
1. Pourquoi l'unité d'analyse du projet est-elle la paire (wallet, marché) plutôt que le wallet seul ?
2. Dans la mission M1.1, que doit-on extraire des papiers : des seuils, ou autre chose ?
3. Dans quelle phase est prévu le trading réel, et à quelle condition géographique ?
4. Quel fichier faut-il lire avant de modifier `mitts_ofir.py` ?
5. Combien de signaux combine Mitts & Ofir, et lesquels ?
6. Qu'est-ce qu'un « Orca » selon ACDC ?
7. Jusqu'à quelle date le dataset Polymarket-v1 couvre-t-il l'exchange, et que faire pour les marchés plus récents ?
8. Que faut-il citer quand on utilise un seuil tiré d'un papier, et que faire si on ne le trouve pas ?
9. Quel piège porte le numéro Q13, et qu'implique-t-il pour un score « temps réel » ?
10. Quel est le statut actuel de la tâche P1.4 / mission M1.2 ?

**Bloc B**
11. Comment s'appelle le paquet Python du projet, et pourquoi pas `polymarket` ?
12. Quelle route de la Data API v2 donne les plus gros gagnants ?
13. Comment paginer la Data API v2 ?
14. Où un agent écrit-il le compte rendu de sa mission ?
15. Un agent peut-il modifier `docs/decisions.md` ?
16. Qui a le droit d'écrire dans `.claude/` ?
17. Comment nomme-t-on la branche d'une mission, et comment préfixe-t-on ses commits ?
18. Un agent peut-il faire `git push` de lui-même ?
19. Qu'est-ce que le modèle « article » de Mitts & Ofir, et à quoi sert-il ?
20. Quel cas connu n'est pas un Orca et sert de test de faux négatif ?

**Bloc C**
21. Quelle mission doit construire un score sans les signaux qui utilisent le résultat du marché ?
22. Quelle est la répartition prévue du budget hebdomadaire de tokens ?
23. Qui vérifie un résultat chiffré (gain, backtest) ?
24. Comment doit-on étiqueter les exemples pour le machine learning ?
25. Qui choisit les méthodes statistiques à coder ?
26. Où archive-t-on le dossier d'une mission terminée ?
27. Que concerne le piège Q20 ?
28. Quel piège concerne un même acteur utilisant plusieurs adresses, et à quelle phase est-il rattaché ?
29. Combien de wallets sont signalés dans le cas Maduro, et quelle information manque encore ?
30. Quand une décision touche une tâche de la ROADMAP, que doit-on écrire dans cette tâche ?

## Étape 5 — fusion (seulement après la correction du chef de projet et l'accord de l'utilisateur)
Critères : contrôle automatique à 0, `uv run pytest` vert, corrections du second audit installées, quiz à 30/30 selon la correction du chef de projet.
Puis : `git switch main`, `git merge --no-ff mission/M0.1b -m "M0.1b: mémoire fiabilisée (source unique, contrôle automatique)"`, `uv run pytest`, ⏸ proposer le push, ⏸ proposer la suppression de la branche. Rapport `missions/M0.1b/rapport-partie-B.md`, cocher `suivi.md`, commit, ⏸ push.

## Interdits
Ceux de `CLAUDE.md` et de `docs/proprietaires.md`. En particulier : ne pas modifier les fichiers du chef de projet (y compris pour corriger un problème trouvé : le signaler), ni `.claude/settings.json`.

## Budget
Sonnet pour le coordinateur, Opus pour une passe d'audit, Haiku pour le quiz. Environ une heure ; au-delà ou en cas d'imprévu, s'arrêter et rendre compte.
