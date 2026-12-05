# Rapport M0.1 — étape 5 (vérifications)

## 1. Exécutant, date, statut
Coordinateur Claude Code (Sonnet 5.5), 2026-12-05. Statut : **terminée** (5a à 5d). L'étape 6 (fusion) attend l'accord de l'utilisateur.

## 2. Ce qui a été fait
- 5a : option `--debug <fichier>` ajoutée à `.claude/hooks/proprietaire.py` (recopie l'entrée JSON brute) + test `test_option_debug`. Commande de `demo-zone.md` passée à `"$CLAUDE_PROJECT_DIR/.claude/hooks/proprietaire.py"`.
- 5b : test réel avec le sous-agent `demo-zone` (Haiku), refait depuis zéro (suppression préalable de `ok.md`), avec `--debug` temporaire ; option retirée de `demo-zone.md` ensuite.
- 5c : mesure `/context` d'arrivée, faite par l'utilisateur dans une nouvelle fenêtre.
- 5d : quiz « où trouver ? » avec un sous-agent Haiku (type Explore, lecture seule).

## 3. Résultats chiffrés
**Hook (5b)**
| Essai | Attendu | Résultat |
|---|---|---|
| 1. créer `test-zone/ok.md` | réussi | réussi |
| 2. créer `missions/M0.1/hors-zone-test.md` | refusé | **refusé** ; fichier absent du disque. Message : « …\hors-zone-test.md est hors de ta zone (missions/M0.1/test-zone/**). Voir docs/proprietaires.md » |
| 3. Edit de `ok.md` | réussi | réussi (contenu : « test zone modifié ») |

`$CLAUDE_PROJECT_DIR` est utilisable dans la commande d'un hook (le hook a été trouvé et exécuté avec). Non vérifié dans la page de documentation elle-même.

Clés vues dans `hook-debug.json` (3 entrées) : communes = `session_id`, `transcript_path`, `cwd`, `scratchpad_dir`, `prompt_id`, `permission_mode`, `agent_id`, `agent_type`, `effort`, `hook_event_name`, `tool_name`, `tool_input`, `tool_use_id` ; `tool_input` de Write = `file_path`, `content` ; de Edit = `file_path`, `old_string`, `new_string`, `replace_all`. `MultiEdit` et `NotebookEdit` : non testés, clés toujours non confirmées.

**Mesure `/context`**
| | Départ | Arrivée |
|---|---|---|
| Total | 60,0 k | 42,5 k |
| Fichiers mémoire | 18,9 k | 1,4 k (cible < 3 k : atteinte) |

Aucun fichier de `.claude/rules/` n'apparaît dans les fichiers mémoire au démarrage (seul `CLAUDE.md`).

**Quiz** : **4/5**, 7 fichiers ouverts (`rules/donnees.md`, `docs/pieges.md`, `CLAUDE.md`, `rules/signaux.md`, `docs/proprietaires.md`, `docs/signaux-mitts-ofir.md`, `ROADMAP.md`).
- Q1, Q2, Q3, Q4 : justes (Q1 trouvée dans `.claude/rules/donnees.md` plutôt que `CLAUDE.md`).
- Q5 : fausse. L'agent a cité la tâche P2.4 de `ROADMAP.md` ; le vrai critère (mise égale, rendement ≥ 5 %, tests) est dans `docs/decisions.md` ligne 15.

## 4. Tests
`uv run pytest -q` : 32 passed, 1 xfailed.

## 5. Écarts et imprévus
- Début de session : l'état du dépôt contenait déjà le travail 5a (et un `ok.md`), probablement d'une session précédente. J'ai gardé 5a après relecture du diff et refait 5b entièrement.
- Avertissement `uv` : `VIRTUAL_ENV=…\anaconda3` ne correspond pas à `.venv` ; il s'affiche dans le message de refus du hook (sans effet sur le blocage).
- Le journal de debug montre « modifiÃ© » : l'entrée standard est décodée en cp1252 sous Windows, alors que `ok.md` est correct. Risque possible pour le contrôle d'un chemin contenant des accents (non testé).
- `test-zone/` : `hook-debug.json` supprimé, `ok.md` conservé.
- `demo-zone.md` conservé à la demande de l'utilisateur (décision reportée avec le chef de projet).
- Non committés, car écrits par le chef de projet : feuille de route humaine, `journal/2026-12.md`.

## 6. Faits nouveaux
- Un hook PreToolUse de sous-agent bloque bien une écriture hors zone (exit 2, message sur stderr rendu à l'agent). Vérifié en réel le 2026-12-05 (source : essai 2, relu sur le disque par le coordinateur).
- `CLAUDE_PROJECT_DIR` fonctionne dans la commande d'un hook de fiche d'agent (même source).
- Mémoire chargée au démarrage : 18,9 k → 1,4 k (source : `/context` de l'utilisateur, 2 mesures identiques).

## 7. Questions ouvertes
- Chef de projet : ajouter dans `ROADMAP.md` (P2.4) un renvoi vers `docs/decisions.md` pour le critère go / no-go ; sinon la question 5 du quiz échoue.
- Chef de projet : sort de `demo-zone.md` et de `test-zone/ok.md` ; faut-il garder l'option `--debug` du script ?
- Gérer l'encodage de l'entrée standard (UTF-8) et l'avertissement `VIRTUAL_ENV` (`uv run --active` ou variable retirée) avant d'installer le hook dans les fiches de rôle (M0.2).
