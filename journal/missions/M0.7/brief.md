# Brief — M0.7 : adopter le multi-agents (fusionner `essai-multi-agents` dans `main`)

- Rédigé par : chef de projet (chat claude.ai), 2026-12-04
- Validé par l'utilisateur : oui, 2026-12-04 (« le multi-agents est la nouvelle direction du projet »)
- Exécutant : coordinateur Claude Code (session principale VS Code), modèle Sonnet
- Importance : importante — bloque M0.1

## Objectif
`main` redevient l'unique version de référence du projet et contient tout le travail de `essai-multi-agents`. Toutes les missions suivantes partiront de `main`.

## Entrées
- Dépôt Git local du projet ; branches `main` et `essai-multi-agents` ; tag `avant-multi-agents` (sauvegarde, à conserver).
- `ROADMAP.md` et `Aide et explications/Feuille de route — Trading Polymarket.md` ont été modifiés aujourd'hui par le chef de projet (accès au dossier) et ne sont probablement pas encore commités.

## Étapes (s'arrêter à chaque ⏸ et attendre l'accord de l'utilisateur)
1. `git status` et `git branch --show-current`. Montrer le résultat.
   - S'il y a des fichiers modifiés non commités : les lister. ⏸ Proposer un commit sur la branche courante, message `docs: feuilles de route et brief M0.7 (chef de projet, 4 déc.)`. Ne jamais jeter de modification.
2. `git log --oneline main..essai-multi-agents` (ce que l'essai ajoute) et `git log --oneline essai-multi-agents..main` (doit être vide). Montrer les deux. Si le second n'est pas vide : ⏸ expliquer et attendre.
3. `git switch main` puis `git merge --no-ff essai-multi-agents -m "M0.7: adoption du multi-agents (fusion de essai-multi-agents)"`. En cas de conflit : ⏸ s'arrêter, montrer les fichiers en conflit, ne rien résoudre seul.
4. `uv run pytest`. Résultat attendu : 25 passed + 1 xfail (état du 2026-12-02). Sinon : ⏸ s'arrêter et montrer.
5. ⏸ Proposer `git push origin main` (l'utilisateur accepte la demande de permission).
6. ⏸ Proposer la suppression de la branche d'essai : `git branch -d essai-multi-agents` puis `git push origin --delete essai-multi-agents`. Ne pas toucher au tag `avant-multi-agents`.
7. Écrire `missions/M0.7/rapport.md` : commits fusionnés, hash du commit de fusion, résultat des tests, push fait ou non, branche supprimée ou non, tout problème rencontré. Le commiter sur `main` (`M0.7: rapport`).

## Interdits
- Pas de `git push --force`, `git reset --hard`, `git rebase`, `git clean`, ni suppression du tag `avant-multi-agents`.
- Ne pas toucher à `data/`, `_sauvegardes/`, `.env`.
- **Ne pas modifier `ROADMAP.md` ni la feuille de route humaine** pour cette mission : le chef de projet les met à jour à partir du rapport (nouvelle règle 3 de l'architecture : seul le chef de projet écrit la mémoire commune).

## Critère de fin
`main` contient `essai-multi-agents`, les tests passent comme attendu, le push et la suppression de branche ont été acceptés (ou refusés et notés), et `missions/M0.7/rapport.md` existe.

## Budget
Une courte session Sonnet. Si la mission dépasse ~15 minutes ou rencontre un imprévu : s'arrêter et rendre compte.
