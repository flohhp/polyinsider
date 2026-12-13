# CLAUDE.md — polyinsider

Projet : détecter sur Polymarket les paris pris avec une information privilégiée (*informed trading*), puis mesurer s'il est rentable de les copier. Objectifs et contraintes : `ROADMAP.md` (section 1). Stack et dépôt : `docs/ressources.md`.
L'utilisateur décide. Il ne code qu'en Python et apprend : explique brièvement tes choix techniques non évidents, dans tes réponses et pas dans le code.

## Règles absolues
- Depuis la France, `*.polymarket.com` est bloqué : si une requête Polymarket échoue (timeout, erreur TLS, page de blocage), demande d'abord à l'utilisateur si son VPN US est actif.
- Lancer avec `uv run ...`, ajouter une dépendance avec `uv add ...`, jamais `pip install` ni `uv run --active` (piège Q25).
- Aucun trading réel et aucun `SecureClient` avant la phase P5. Ne jamais écrire ni commiter de clé privée, ni dans le code, ni dans les logs, ni dans Git ; les secrets vont dans `.env`.
- Données nettoyées : `data/processed/`, en Parquet, écrites et lues par `polyinsider.contrats` (formats : `docs/contrats.toml`).
- Relis un fichier juste avant de le modifier, ne l'écrase jamais depuis une version en mémoire : l'utilisateur, le chef de projet et d'autres agents l'écrivent aussi.
- Tu n'écris que dans les zones attribuées à ton rôle, et certains fichiers sont interdits en lecture : les deux listes sont dans `docs/proprietaires.md`.

## Comment on travaille
- Le chef de projet (le chat claude.ai) écrit les briefs et la mémoire commune ; le coordinateur (session principale de Claude Code) exécute les briefs, lance les sous-agents et installe dans `.claude/` ce que le chef de projet a rédigé. Rôles et modèles : `docs/architecture.md`.
- Chaque mission a un brief `missions/<ID>/brief*.md` (modèle : skill `brief-de-mission`) : suis-le et arrête-toi à chaque ⏸ pour attendre l'accord de l'utilisateur.
- Rends compte dans `missions/<ID>/rapport*.md` (skill `rapport-de-mission`). Ne modifie pas la mémoire commune (liste des fichiers : `docs/proprietaires.md`) : le chef de projet la met à jour à partir de ton rapport.
- Une question pour un autre rôle se dépose dans `boites/` (règles et format : `boites/README.md`).
- Avant de finir ou de rendre la main : skill `fin-de-session`. Le hook de fin de session signale les oublis dans `boites/coordinateur.md` sans pouvoir les bloquer (piège Q26).
- Coordinateur : après chaque retour de sous-agent, `git status`, puis commiter ce qui reste dans la zone du rôle (chemins explicites) ou le signaler, et traiter sa boîte.
- Qui vérifie quel résultat : `docs/decisions.md` (règle « vérification »).

## Git
- Une branche par mission (`mission/<ID>`), petits commits préfixés par l'ID (`M1.5: ...`).
- Fusion dans `main` par le coordinateur, seulement si `uv run pytest` passe et si la vérification prévue par `docs/decisions.md` (règle « Vérification ») est faite.
- `git push` est toujours proposé et accepté par l'utilisateur. Jamais `--force`, `reset --hard`, `rebase` ou `clean` sans son accord.

## Où trouver quoi
La mémoire a 4 niveaux : (1) ce fichier, lu par tous au démarrage ; (2) règles par dossier (`.claude/rules/`), skills (`.claude/skills/`) et fiches de rôle (`.claude/agents/`), chargées automatiquement quand elles servent ; (3) fichiers ci-dessous et `boites/`, à ouvrir seulement si ta mission en a besoin ; (4) `journal/`, archive à ne lire que pour un besoin précis.
Chaque information a **un seul fichier de référence** (colonne de droite) ; ailleurs, on ne trouve qu'un renvoi.

| Besoin | Fichier de référence |
|---|---|
| Objectifs, phases P0–P5, tâches et missions : statut, livrable | `ROADMAP.md` |
| Décisions validées par l'utilisateur, organisation, vérification, budget | `docs/decisions.md` |
| Rôles, modèles, échanges de données entre thèmes | `docs/architecture.md` |
| Formats des fichiers de données échangés (contrats) | `docs/contrats.toml` |
| Qui écrit où, lectures interdites | `docs/proprietaires.md` |
| Stack, dépôt, routes et limites de l'API, papiers, jeux de données | `docs/ressources.md` |
| Pièges connus (Q…) | `docs/pieges.md` |
| Signaux Mitts & Ofir : modèle par défaut, résultats, bugs connus | `docs/signaux-mitts-ofir.md` |
| Ta mission | `missions/<ID>/` |

## Commandes
- Tests : `uv run pytest`
- Signaux Mitts & Ofir : `uv run python -m polyinsider.signals.mitts_ofir` (options : `docs/signaux-mitts-ofir.md`)
- Client API (VPN US) : `uv run python -m polyinsider.api` (statut de l'API et premiers gagnants)
