# Brief — M0.1, étape 2 : préparer la branche et mesurer le point de départ

- Rédigé par : chef de projet (chat claude.ai), 2026-12-04 — plan M0.1 et tableau de correspondance validés par l'utilisateur
- Exécutant : coordinateur Claude Code (Sonnet)
- Contexte : `missions/M0.1/correspondance.md` (lis-le pour comprendre la mission ; ne l'exécute pas, les étapes 3 à 6 auront leurs propres briefs)

## Étapes (s'arrêter à chaque ⏸)
1. **Inventaire** : `git branch --show-current`, `git status`, `git log --oneline origin/main..main`. Montrer le résultat. Attendu : branche `main` ; non commités = `ROADMAP.md`, la feuille de route humaine, `missions/M0.1/` (y compris ce brief) ; un commit local non poussé (`M0.7: rapport`). Tout écart : ⏸ le signaler.
2. ⏸ Proposer un commit sur `main` de ces fichiers : `docs: M0.7 validée, plan et correspondance M0.1 (chef de projet)`. Puis ⏸ proposer `git push origin main`.
3. Créer la branche : `git switch -c mission/M0.1`.
4. **Mesure de départ** : tu ne peux pas lancer `/context` toi-même. Demande à l'utilisateur d'ouvrir une **nouvelle** session Claude Code dans ce dossier, d'y taper `/context`, et de te coller le résultat (au minimum : total des tokens et ligne « Memory files »). ⏸ Attendre.
5. Noter la mesure dans `missions/M0.1/suivi.md` : cocher l'étape 2, avec la date, le nom de la branche et la mesure (total, et part des fichiers mémoire). Commiter sur `mission/M0.1` : `M0.1: étape 2, branche et mesure de départ`. Ne pas pousser.
6. Dire à l'utilisateur : « Étape 2 terminée, tu peux prévenir le chef de projet. »

## Interdits
- Ne pas modifier `CLAUDE.md`, `ROADMAP.md`, la feuille de route humaine, ni `docs/` : c'est l'étape 3, faite par le chef de projet.
- Pas de `--force`, `reset --hard`, `rebase`, `clean`. Ne pas toucher à `data/`, `_sauvegardes/`, `.env`.

## Critère de fin
Branche `mission/M0.1` créée depuis `main` à jour, mesure de départ notée dans `suivi.md` et commitée.

## Budget
Très court (Sonnet, quelques minutes).
