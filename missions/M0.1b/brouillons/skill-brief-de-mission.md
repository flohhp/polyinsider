---
name: brief-de-mission
description: Modèle pour écrire le brief d'une mission ou d'un sous-agent (objectif, entrées, étapes avec points d'arrêt, interdits, critère de fin, budget).
---
# Brief de mission

Écrit par le chef de projet (validé par l'utilisateur si la mission est critique). Un agent peut écrire le brief de ses propres sous-agents, sans élargir son propre cadre (zone, interdits, budget).

Fichier : `missions/<ID>/brief.md`, ou `missions/<ID>/brief-<partie>.md` si la mission a plusieurs parties. Briefs de sous-agents : `missions/<ID>/sous-agents/`. Sections :
1. **En-tête** : ID et titre, rédacteur, date, validé par l'utilisateur (oui/non), exécutant et modèle, importance.
2. **Objectif** : une ou deux phrases.
3. **Entrées** : fichiers à lire (lectures obligatoires), branches, données, état attendu.
4. **Étape 0 obligatoire — inventaire** : `git branch --show-current`, `git status` ; tout écart avec l'état attendu → ⏸.
5. **Étapes** numérotées ; ⏸ = s'arrêter et attendre l'accord de l'utilisateur (avant tout commit groupé, push, suppression, calcul long, ou en cas d'imprévu).
6. **Interdits** : ceux de `CLAUDE.md` et de `docs/proprietaires.md`, plus ceux propres à la mission.
7. **Critère de fin** vérifiable.
8. **Rendu** : rapport selon la skill `rapport-de-mission`.
9. **Budget** : modèle, durée ou tokens ; au-delà, s'arrêter et rendre compte.
