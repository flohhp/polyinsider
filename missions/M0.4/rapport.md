# Rapport M0.4 : client API avec cache

1. **Exécutant** : coordinateur Claude Code (Sonnet) avec sous-agents `ingenieur-donnees` et `relecteur`, 2026-12-13. Statut : **terminée**, fusion en attente (voir section 8).

2. **Ce qui a été fait** (branche `mission/M0.4`)
   - Étape 0 : sur `main`, `f0d69ea` (mémoire commune du chef de projet, committée avec l'accord de l'utilisateur car le `git status` n'était pas propre) et `5e6eef2` (archivage de M0.2 et M0.3 dans `journal/missions/`). Branche créée, `f6d5136` brief.
   - Liens morts après archivage : `docs/decisions.md` ligne 9 et `ROADMAP.md` ligne 86 corrigés (`missions/` devient `journal/missions/`) avec l'accord explicite de l'utilisateur, commit « M0.4: liens vers les missions archivées ».
   - Étape 1 : `6ef40d7` zone `data/cache/**` pour `ingenieur-donnees`, dossier `data/cache/api/` créé.
   - Étape 2a (SDK) puis 2b (spécification, 1 requête) : `rapport-etape2.md`. **Choix D4 par l'utilisateur : `httpx`.**
   - Étape 3 : `d9f86b3` `src/polyinsider/api.py` + `tests/test_api.py` (`rapport-etape3.md`).
   - Étape 4 : `aa5919d` relecture (aucun point bloquant, 10 points non bloquants), `5c435d4` corrections (points 1 à 5, 8, `max_pages < 1`), « M0.4: relecture confirmée » (relecteur).
   - Étape 5 : `0b4eb27` essai réel (`rapport-etape5.md`).

3. **Résultats chiffrés**
   - Essai réel : 8 requêtes réseau sur 20 autorisées ; au total mission : 9 sur 50 (1 spécification + 8).
   - Second passage : `stats = {reseau: 1, cache: 1, attentes_429: 0, nouvelles_tentatives: 0}` : seul `/v2/status` passe par le réseau.
   - `/v2/status` : `age_seconds` 16 à 28, `serving.lag_seconds` 3 (données fraîches, piège Q8).
   - `/v2/biggest-winners` avec `max_pages=3` : 100 lignes par page, 300 lignes, 122 wallets distincts, période par défaut `day` (2026-12-12 12:42 à 2026-12-13 10:41 UTC). `user_id` = adresse complète (42 caractères), `user_name` toujours rempli. Une ligne = une position gagnante ; 4 lignes `combo` sans événement.
   - Cache : `data/cache/api/` (hors Git). Rien dans `data/raw/` ni `data/processed/`.

4. **Tests** : `uv run pytest` : 330 passed, 6 xfailed (relecteur, avant la dernière confirmation) ; `verif_memoire.py` : à relancer avant fusion (voir 8). 39+ tests de `tests/test_api.py` sans réseau, 28+ tests indépendants dans `tests/relecteur/test_api_relecture.py`.

5. **Écarts au brief et imprévus**
   - `git status` non propre à l'étape 0 : les modifications du chef de projet ont été commitées sur `main` (accord de l'utilisateur).
   - Archivage : 2 liens morts dans `docs/decisions.md` et `ROADMAP.md` corrigés (accord de l'utilisateur) ; le premier `git add` de ces fichiers avait échoué, les corrections ont donc été commitées sur `mission/M0.4` et non sur `main`.
   - Le SDK ne couvre pas la Data API v2 : `httpx` choisi.
   - Le relecteur a dû adapter un de ses tests (`max_pages=0` lève maintenant `ValueError`) : `tests/relecteur/` n'est pas dans la zone de l'ingénieur.
   - Non corrigés (relecteur, non bloquants) : point 6 (alias `condition_id`/`conditionId`/`condition`, ordre d'une liste, `1` contre `1.0` : clés de cache différentes, donc doublons possibles), point 7 (le limiteur reçoit `time.time` au lieu d'une horloge monotone), point 10 (800/160 requêtes par 10 s non vérifiés). Tests xfail conservés.
   - `boites/coordinateur.md` : le hook de fin de session y a déposé des signalements `[OUVERT]` sur des fichiers que le coordinateur a depuis commités.
   - D3 : la page d'un marché encore ouvert est une photo datée (`recu_le`), pas l'état actuel.

6. **Faits nouveaux** (statut : vérifié par lecture de la spécification, `data/cache/api/openapi.json`, sauf mention)
   - Le SDK `polymarket-client` 0.1.0b3 n'a pas `/v2/status` ni `/v2/biggest-winners` ; il appelle `/trades`, `/activity`, `/positions` (sans version) et des routes `/v1/` ; objets pydantic `extra="ignore"` ; pas de nouvelle tentative, pas de lecture de `Retry-After` ; délais fixes 5/10 s. Source : `rapport-etape2.md` 2a (lecture du code).
   - Pagination v2 : enveloppe `{data, pagination{limit, offset, has_more, next_cursor}}` ; envoyer `offset` donne une erreur 400 ; il faut renvoyer exactement les mêmes filtres à chaque page.
   - `Retry-After` (secondes) sur 429 et 503 ; erreurs en JSON `{error, code, retryable, trace_id}`. Aucun quota chiffré dans la spécification : les chiffres de `docs/ressources.md` (1000 et 200 requêtes par 10 s) ne sont pas vérifiés ; le client prend 800 et 160 par 10 s.
   - `/v2/trades` : fenêtre de 3 ans (formes `user`, `condition`, `event_id`) ; `filter_amount` à 0,01 par défaut (0 ne désactive pas le filtre) ; `taker_only` vrai par défaut ; pas de champ taker/maker ni d'identifiant autre que `transaction_hash`. Format différent de l'ancien `/trades` (snake_case, enveloppe `data`) ; hypothèse sur l'ancien format non vérifiée.
   - La spécification contient d'autres routes non citées dans `ressources.md` (`/v2/activity/combos`, `/v2/approvals`, `/v2/oi`, `/v2/value`...).
   - `/v2/biggest-winners` : `time_period` (`day` par défaut, `week`, `month`, `all`), `category`, `limit` ≤ 1000. Avec la période par défaut, on n'obtient que les gagnants des dernières 24 h : à tester avec `all` ou `month` pour les cas connus (P1.3), non fait.

   **Pour le chef de projet** (mémoire commune à mettre à jour, je n'y touche pas)
   - `docs/ressources.md` : décrire `polyinsider.api` (httpx, cache `data/cache/api/`, une requête = un fichier `.json.gz`) ; choix `httpx` et ses raisons (SDK sans routes v2, sans JSON brut, sans curseur ni 429) ; corriger l'idée que le SDK couvre la Data API ; écarts avec la spécification ci-dessus ; routes v2 supplémentaires.
   - `.claude/rules/donnees.md` : appeler l'API par `polyinsider.api`, jamais `httpx` directement.
   - `docs/proprietaires.md` : la ligne `data/cache/` est déjà là ; vérifier qu'elle reste cohérente avec `.claude/zones.toml`.
   - `CLAUDE.md` : ajouter la commande `uv run python -m polyinsider.api` (statut + premier lot de gagnants).
   - `docs/pieges.md` : nouveaux pièges candidats : `filter_amount` 0,01 par défaut et `taker_only` vrai par défaut dans `/v2/trades` ; `offset` interdit, curseur lié aux filtres ; `biggest-winners` ne couvre que 24 h par défaut ; une page en cache d'un marché ouvert est figée.
   - `ROADMAP.md` : P0.8 faite ; question ouverte sur `polymarket-client[quant]` (gardé pour Gamma, CLOB et WebSocket ?).

7. **Fichiers lus** : `brief.md`, `CLAUDE.md`, `docs/ressources.md`, `docs/pieges.md`, `.claude/zones.toml`, `docs/proprietaires.md`, `src/polyinsider/contrats.py`, `rapport-etape2.md`, `rapport-etape3.md`, `rapport-etape5.md`, `relecture.md`, `src/polyinsider/api.py` et `tests/test_api.py` (lus par les sous-agents).

8. **Questions ouvertes**
   - Garder ou retirer `polymarket-client[quant]` ? (pas de décision : le brief interdit toute dépendance nouvelle et ne parle pas d'en retirer.)
   - Corriger les points 6 et 7 de la relecture avant M1.6 (usage intensif) ?
   - Fusion : `git merge --no-ff`, puis ⏸ push, ⏸ suppression de la branche : demandés à l'utilisateur.
