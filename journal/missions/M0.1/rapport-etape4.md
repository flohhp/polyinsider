# Rapport M0.1 — étapes 3b et 4

## 1. Exécutant, date, statut
Coordinateur Claude Code (Sonnet 5.5), 2026-12-04/05. Statut : **terminée** (test réel du hook et mesure `/context` = étape 5).

## 2. Ce qui a été fait
- Inventaire : branche `mission/M0.1`, état conforme au brief.
- 3b : sous-agent relecteur (lecture seule) → `missions/M0.1/relecture-etape3.md`. Le chef de projet a corrigé ses fichiers (journal du 5 déc.) ; corrections vérifiées (SecureClient/P5, renvois, P1.1, 2 lettres de `rules-donnees.md`).
- Commit `9440757` M0.1: étape 3, nouvelle mémoire (chef de projet) + relecture.
- 4 : copie des brouillons sans changement → `.claude/rules/{signaux,donnees}.md`, `.claude/skills/{maj-feuilles-de-route,rapport-de-mission,brief-de-mission}/SKILL.md`.
- `.claude/hooks/proprietaire.py` (bibliothèque standard) ; `tests/test_hook_proprietaire.py` ; `.claude/agents/demo-zone.md` (Haiku, outils Read/Write/Edit, hook `Write|Edit`).
- Commit `2549da2` M0.1: étape 4, règles, skills, hook de propriété.

## 3. Documentation consultée (hooks)
https://code.claude.com/docs/en/hooks.md (stdin PreToolUse : `tool_name`, `tool_input`, `cwd` ; `file_path` toujours absolu pour Write/Edit ; **code de sortie 2 = blocage, stderr renvoyé à Claude**) et https://code.claude.com/docs/en/sub-agents.md (frontmatter `hooks:`, `tools:`, `model: haiku`). Consultées par un sous-agent, citations non relues mot à mot.

## 4. Tests
`uv run pytest -q` : 31 passed, 1 xfailed (25 + 1 xfail avant ; 6 nouveaux : zone, hors zone, chemin absolu Windows, `..`, outil non concerné, NotebookEdit/plusieurs zones). Test manuel en ligne de commande : écriture de `ROADMAP.md` hors zone → message sur stderr, code 2.

## 5. Écarts et imprévus
- **Clés de `MultiEdit` et `NotebookEdit` non documentées** : le hook lit `file_path` puis `notebook_path` par défaut. À confirmer à l'étape 5 (hook de debug).
- Un chemin hors de la racine du projet est toujours refusé. La casse est ignorée (Windows).
- `demo-zone.md` : commande du hook en `uv run python .claude/hooks/proprietaire.py` avec chemin relatif, donc dépend du répertoire de lancement (à tester à l'étape 5).
- Le sous-agent relecteur est de type Explore (lecture seule, mais avec Bash) : je n'ai pas pu restreindre à Read/Grep/Glob. Il a écrit nulle part ; j'ai rédigé la relecture moi-même.
- **Limite connue : le hook ne couvre pas les écritures faites par Bash** (d'où l'absence de Bash dans `demo-zone`).
- Aucune modification de `settings.json`, `CLAUDE.md`, `ROADMAP.md`, `docs/`, brouillons.

## 6. Faits nouveaux
- Exit 2 bloque un PreToolUse ; stderr est montré à Claude (source : hooks.md ; statut : hypothèse, non vérifié en réel).

## 7. Questions ouvertes
- Étape 5 : test réel du hook avec `demo-zone` et mesure `/context`.
- Le hook sera-t-il aussi installé dans `settings.json` pour les autres rôles (nécessite ⏸) ?
