# CLAUDE.md — polyinsider

Projet : détecter sur Polymarket les paris pris avec une information privilégiée (*informed trading*), puis mesurer s'il est rentable de les copier (copy-trading, uniquement *taker*). Python 3.12, `uv`, DuckDB + Parquet, Windows. Dépôt GitHub privé `flohhp/polyinsider`.
L'utilisateur décide. Il ne code qu'en Python et apprend : explique brièvement tes choix techniques non évidents, dans tes réponses et pas dans le code.

## Règles absolues
- Depuis la France, `*.polymarket.com` est bloqué : si une requête Polymarket échoue (timeout, erreur TLS, page de blocage), demande d'abord à l'utilisateur si son VPN US est actif.
- Lancer avec `uv run ...`, ajouter une dépendance avec `uv add ...`, jamais `pip install`.
- Aucun trading réel, aucune clé privée, aucun `SecureClient` avant la phase P5 (trading réel). Ne jamais lire, écrire ni commiter de clé privée ; les secrets vont dans `.env` (ignoré par Git, et interdit en lecture aux agents).
- `data/raw/` : lecture seule. Données nettoyées → `data/processed/` en Parquet.
- Relis un fichier juste avant de le modifier, ne l'écrase jamais depuis une version en mémoire : l'utilisateur, le chef de projet (chat claude.ai) et d'autres agents l'écrivent aussi.
- N'écris que dans ta zone : `docs/proprietaires.md`.

## Comment on travaille
- Chef de projet = le chat claude.ai (plans, briefs, mémoire commune). Coordinateur = la session principale Claude Code (exécute les briefs, lance les sous-agents, fusionne).
- Chaque mission a un brief `missions/<ID>/brief*.md` : suis-le et arrête-toi à chaque ⏸ pour attendre l'accord de l'utilisateur.
- Rends compte dans `missions/<ID>/rapport.md` (résultats chiffrés, fichiers produits, problèmes). **Ne modifie pas** `ROADMAP.md`, `docs/`, `journal/` ni la feuille de route humaine : le chef de projet les met à jour à partir de ton rapport.
- Une question pour un autre rôle : ajoute-la à la fin de `boites/<rôle>.md` (ajout seul ; crée le fichier s'il n'existe pas), au format `AAAA-MM-JJ — de <ton rôle> — message — [OUVERT]`.
- Un résultat n'est « vérifié » que si quelqu'un d'autre que son auteur l'a contrôlé.

## Git
- Une branche par mission (`mission/<ID>`), petits commits préfixés par l'ID (`M1.5: ...`). Commence chaque mission par `git status`.
- Fusion dans `main` par le coordinateur, seulement si `uv run pytest` passe et que le relecteur est d'accord.
- `git push` est toujours proposé et accepté par l'utilisateur. Jamais `--force`, `reset --hard`, `rebase` ou `clean` sans son accord.

## Où trouver quoi (ne lis que ce dont ta mission a besoin)
| Besoin | Fichier |
|---|---|
| Objectifs, phases P0–P5, état des tâches et missions | `ROADMAP.md` |
| Pièges connus Q1–Q24 | `docs/pieges.md` |
| Stack, routes API, papiers, jeux de données | `docs/ressources.md` |
| Décisions validées | `docs/decisions.md` |
| Signaux Mitts & Ofir : choix, résultats, bugs | `docs/signaux-mitts-ofir.md` |
| Qui écrit où | `docs/proprietaires.md` |
| Ta mission | `missions/<ID>/` |
| Historique | `journal/` (seulement pour un besoin précis) |

## Commandes
- Tests : `uv run pytest`
- Signaux Mitts & Ofir : `uv run python -m polyinsider.signals.mitts_ofir` (option `--modele article` pour la vérification seulement)
