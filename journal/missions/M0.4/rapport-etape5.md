# Rapport M0.4 — étape 5 (essai réel)

1. **Exécutant, date, statut** : ingenieur-donnees, 2026-12-13, terminée (VPN US actif, aucun échec réseau).

2. **Ce qui a été fait**
- `uv run python -m polyinsider.api` (sans `--active`) : /v2/status et /v2/biggest-winners (1 page).
- Script jetable (scratchpad, non commité) avec `ClientAPI` : /v2/status + /v2/biggest-winners `max_pages=3`.
- Relance exacte du script, puis de `python -m polyinsider.api`.

3. **Résultats chiffrés**
- Fraîcheur (Q8) : `computed_at` 12:58:13Z, `age_seconds` 28 (16 à une autre mesure), `serving.lag_seconds` 3. Clés de /v2/status : `computed_at`, `age_seconds`, `serving`, `ingestion`. Données fraîches, pas de retard visible ; `ingestion` non détaillé ici.
- /v2/biggest-winners : 100 lignes par page, 3 pages = 300 lignes, `win_rank` de 1 à 300 (classement continu), sans paramètre (période par défaut).
- Champs : `win_rank, kind, user_id, pnl, initial_value, final_value, resolved_at, condition_id, position_id, event_id, event_slug, event_title, user_name, profile_image`. `kind` : 296 `market`, 4 `combo`.
- Période couverte : `resolved_at` (secondes Unix) du 2026-12-12 12:42:50 UTC au 2026-12-13 10:41:35 UTC, soit environ les dernières 24 h. Le `time_period` par défaut est donc le jour ; une période plus longue demande de passer le paramètre (à vérifier dans `rapport-etape2.md`).
- PnL de 11 918 à 359 826 (unité à confirmer, Q7). 122 wallets distincts sur 300 lignes (un wallet peut apparaître plusieurs fois). `user_id` = adresse complète de 42 caractères (format `0x549b…ac0ae`), `user_name` présent sur les 300 lignes.
- Utilité pour P1.3 : les adresses complètes sont fournies, mais la route ne classe que les gains résolus de la dernière période. Elle ne permet pas de retrouver les wallets Maduro (janvier 2026) sans un `time_period` couvrant cette date, ce qui reste à tester (hors budget de cette étape). Elle sert plutôt à repérer des gagnants récents.
- Requêtes réseau : `python -m polyinsider.api` 1re fois : 2 (status + 1 page) ; script 1re fois : 4 (status + 3 pages) ; script 2e fois : 1 ; `python -m polyinsider.api` 2e fois : 1. **Total : 8** (limite 20).
- Second passage : `stats = {'reseau': 1, 'cache': 1, 'attentes_429': 0, 'nouvelles_tentatives': 0}` pour le script et pour `main` : seul /v2/status passe par le réseau, le reste vient du cache. Critère rempli.
- Cache : `data/cache/api/` (hors Git). Rien dans `data/raw/` ni `data/processed/`.

4. **Tests** : non relancés dans cette étape (aucun code modifié).

5. **Écarts et imprévus** : aucun. `max_pages=1` (main) et `max_pages=3` sont deux clés de cache distinctes, comme prévu.

6. **Faits nouveaux** (vérifiés par l'essai réel du 2026-12-13)
- /v2/biggest-winners renvoie 100 lignes par page, avec les 14 champs ci-dessus, adresse complète dans `user_id`.
- Période par défaut observée : environ 24 h glissantes.
- /v2/status : lag de service de quelques secondes, âge de 16 à 28 s.

7. **Fichiers lus** : `missions/M0.4/brief.md`, `src/polyinsider/api.py` (début et `main`), `docs/pieges.md` (Q8).

8. **Questions ouvertes** : pour P1.3, tester un `time_period` plus long sur /v2/biggest-winners (une requête) pour savoir si les wallets Maduro sont atteignables.
