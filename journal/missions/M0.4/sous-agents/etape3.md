# Sous-agent ingenieur-donnees — M0.4 étape 3 (module api.py)

Lis d'abord : `missions/M0.4/brief.md` (étape 3, décisions D1 à D4 : c'est ton cahier des charges), `missions/M0.4/rapport-etape2.md` (spécification réelle), `src/polyinsider/contrats.py` (style : écriture atomique, SHA-256 de JSON canonique), `.claude/rules/donnees.md`, CLAUDE.md.
Choix D4 fait par l'utilisateur : **httpx** (synchrone), aucune nouvelle dépendance.

Précisions issues de la spécification v2 (rapport-etape2.md, section 2b) :
- Réponses paginées : `{"data": [...], "pagination": {"limit","offset","has_more","next_cursor"}}`. Page suivante : renvoyer `cursor=<next_cursor>` avec EXACTEMENT les mêmes autres paramètres. Ne jamais envoyer `offset` (400). Arrêt quand `next_cursor` est null (ou `has_more` faux). `/v2/status` : `{"data": {...}}` sans pagination.
- Le fichier de cache réunit les `data` de toutes les pages (liste) ; `get()` renvoie un dict `{"requete", "recu_le", "pages", "elements"}` comme décrit en D2.
- Erreurs : JSON `{error, code, retryable, trace_id}`. `Retry-After` (secondes) est présent sur 429 et 503 : le respecter pour les deux. Garde `trace_id`/`x-trace-id` dans `ErreurAPI` (utile au diagnostic).
- Pas de quota chiffré dans la spec : garder le limiteur à 80 % des chiffres de docs/ressources.md (non vérifiés, le dire dans la docstring).
- Aucune requête réseau dans les tests. Aucun appel réel : l'essai réel est l'étape 5, pas toi.
Ne modifie que `src/polyinsider/api.py` et `tests/test_api.py` (zones.toml). Fin : `uv run pytest` vert, skill `fin-de-session`, commit `M0.4: client API avec cache` (chemins explicites).
