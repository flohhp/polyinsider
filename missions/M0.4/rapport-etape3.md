# Rapport M0.4, étape 3 (module api.py)

1. **Exécutant** : ingenieur-donnees (sous-agent), 2026-12-13. Statut : terminée.

2. **Fait** : `src/polyinsider/api.py` (httpx synchrone, aucune dépendance ajoutée) et `tests/test_api.py`. Commit : `M0.4: client API avec cache`.
   - `cle_cache(base, route, params, max_pages=None)`, `Limiteur`, `ErreurAPI` (code, url, extrait, trace_id), `AccesBloque`, `ClientAPI` (`get`, `statut`, `plus_gros_gagnants`, `stats`, `chemin_cache`), `main()`.

3. **Choix à connaître**
   - Les paramètres sont convertis en texte (bool en true/false, liste en virgules, `None` ignoré) pour la clé ET pour l'envoi. `cursor` et `offset` sont refusés par `ValueError`.
   - `max_pages` est dans la clé. `stats["reseau"]` compte chaque requête HTTP émise (pages et nouvelles tentatives comprises), `cache` chaque `get` servi par le disque.
   - Route `/trades` : limiteur séparé à 160/10 s ; autres routes 800/10 s (chiffres non vérifiés, dit dans la docstring).
   - `Retry-After` plafonné à 120 s ; sans lui, attente 1, 2, 4... s. 429 : 5 attentes puis erreur ; 5xx et délai dépassé : 3 nouvelles tentatives. ConnectError/TLS/HTML (même avec statut 403) : `AccesBloque` ; ConnectTimeout : retenté 3 fois puis `AccesBloque`.
   - Horloge unique `time.time` (injectable) pour `recu_le`, `duree_max_s` et le limiteur.
   - Un curseur déjà vu lève `ErreurAPI` dès la réponse qui le répète.
   - Photo datée : une page d'un marché ouvert en cache reste figée à `recu_le` (D3).

4. **Tests** : `uv run pytest` : 286 passed, 4 xfailed (dont 39 dans `tests/test_api.py`). Aucun réseau.

5. **Écarts** : deux tests corrigés après un premier échec (erreurs de mes tests, pas du module) : la boucle de curseur est détectée après 2 requêtes ; la route `trades` a son propre limiteur. `boites/coordinateur.md` est modifié hors de mon travail : non commité.

6. **Faits nouveaux** : aucun (rien d'essayé sur le vrai réseau ; hypothèses de la spécification v2 inchangées).

7. **Fichiers lus** : `missions/M0.4/sous-agents/etape3.md`, `brief.md`, `rapport-etape2.md`, `src/polyinsider/contrats.py`, `.claude/rules/donnees.md`, `.claude/zones.toml`.

8. **Questions ouvertes** : aucune.
