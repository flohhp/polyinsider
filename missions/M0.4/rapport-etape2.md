# Rapport M0.4, étape 2 (partie 2a)

Exécutant : ingenieur-donnees (sous-agent), 2026-12-13. Statut : 2a terminée. Les autres parties de l'étape 2 ne sont pas traitées ici.

## 2a. SDK (`polymarket-client` 0.1.0b3, `.venv/Lib/site-packages/polymarket`)

Méthode : lecture du code seule, sans requête réseau. Une seule exécution locale, avec un faux transport `httpx.MockTransport` (script dans le scratchpad, rien dans le dépôt).

**Routes couvertes.** Le SDK n'utilise pas les routes `/v2/...`. Il vise `https://data-api.polymarket.com` (`environments.py:72`) et appelle des chemins sans version ou en `/v1/` (`_internal/actions/data.py`) :
- sans version : `/trades`, `/activity`, `/positions`, `/closed-positions`, `/holders`, `/value`, `/traded`, `/oi`, `/live-volume`
- en `/v1/` : `/v1/leaderboard`, `/v1/builders/leaderboard`, `/v1/builders/volume`, `/v1/market-positions`, `/v1/accounting/snapshot`
- Il n'a aucune méthode pour `/v2/status`, `/v2/biggest-winners`, `/v2/prices-history`, `/v2/resolutions`, `/v2/tokens`, `/v2/user-pnl` ou `/v2/user-stats`.
- `/v2/trades` : le SDK n'appelle que `/trades`. Je n'ai pas pu vérifier sans réseau que `/trades` et `/v2/trades` renvoient le même format.

**Type renvoyé.** Les méthodes publiques renvoient des objets pydantic gelés (`models/base.py`) avec `extra="ignore"` : tout champ absent du modèle est supprimé. Les alias sont renommés (`proxyWallet` devient `wallet`, `asset` devient `token_id`), `size` et `price` deviennent des `Decimal`, `timestamp` un `datetime`. Il n'y a pas d'option « brut » dans l'API publique. Pour mettre en cache la réponse exacte, il faut passer par l'attribut privé `client._ctx.data.get_json(path, params=...)` (classe `SyncTransport`, `clients/_transport.py`), qui renvoie le JSON décodé. Ce n'est pas une API stable.

**Pages.** La pagination du SDK est par offset (`limit` et `offset`), avec un curseur interne en base64 (`_internal/pagination.py`). Ce n'est pas le curseur serveur `pagination.next_cursor` / `has_more` décrit dans `docs/ressources.md` pour la v2. Le SDK demande `limit + 1` éléments pour calculer `has_more`. Une pagination par curseur serveur existe (`KeysetPaginatedSpec`, paramètre `after_cursor`), mais elle n'est branchée sur aucune route Data API.

**Nouvelles tentatives et 429.** Il n'y a aucune nouvelle tentative et aucune attente (recherche de `retry` et `backoff` : rien). Sur un 429, `_raise_for_response_status` lève `RateLimitError("... was rate limited")`. L'en-tête `Retry-After` n'est ni lu ni conservé : j'ai vérifié avec le faux transport que l'exception ne porte aucun attribut. L'appelant doit donc tout gérer lui-même, et ne peut pas connaître la durée d'attente. Les autres statuts d'erreur lèvent `RequestRejectedError(status=...)`, une erreur réseau lève `TransportError`, un corps non JSON lève `UnexpectedResponseError`.

**Délai maximal.** Par défaut `httpx.Timeout(connect=5, read=10, write=10, pool=2)` (`_transport.py:28`). `TransportOptions` permet de le changer, mais `PublicClient.__init__` ne l'expose pas (il ne prend que `environment` et `logger`).

**Transport remplaçable pour les tests.** `SyncTransport` accepte un `httpx.Client` (`client=`), mais `PublicClient` ne le transmet pas. Deux contournements, tous deux testés avec `httpx.MockTransport` :
- remplacer `client._ctx.data._client` par un `httpx.Client(base_url=..., transport=MockTransport(...))` (attribut privé) ;
- viser `/v2` : `dataclasses.replace(PRODUCTION, data_url="https://data-api.polymarket.com/v2")`. Les requêtes partent alors vers `.../v2/status` et `.../v2/trades?limit=5` (httpx concatène le chemin de base). Les méthodes typées du SDK sont écrites pour l'ancien format, et le parsing n'est pas garanti en v2.

## Recommandation

Utiliser `httpx` directement pour la Data API v2 : le SDK ne couvre ni `/v2/status` ni `/v2/biggest-winners`, ne gère ni la pagination par curseur serveur, ni les nouvelles tentatives, ni `Retry-After`, et supprime les champs inconnus, ce qui empêche de mettre en cache la réponse exacte. Le client maison sera un `httpx.Client` injectable (testable avec `MockTransport`) qui gère curseur, `Retry-After` et cache disque. Le SDK reste utile plus tard pour Gamma, le CLOB et les WebSocket (P4), et on peut reprendre sa gestion d'erreurs et ses délais par défaut comme point de départ.

## Tests
Aucun lancé (pas de code modifié).

## Écarts et imprévus
- `uv run` affiche un avertissement `VIRTUAL_ENV=...anaconda3 does not match` : il est ignoré correctement, sans `--active`.
- `docs/ressources.md` laisse entendre que le SDK couvre la Data API ; en réalité il couvre l'ancienne version (v1 / sans version).

## Faits nouveaux pour la mémoire commune
- Le SDK 0.1.0b3 n'a ni retry, ni lecture de `Retry-After`, ni routes `/v2` (source : lecture de `clients/_transport.py` et `_internal/actions/data.py`, vérifié par ingenieur-donnees).
- Le SDK supprime les champs inconnus des réponses (`extra="ignore"`) (source : `models/base.py`).

## Fichiers lus
`missions/M0.4/sous-agents/etape2a.md`, `.claude/rules/donnees.md`, `docs/ressources.md` (Stack, Data API v2), et dans le SDK : `clients/_transport.py`, `clients/public.py`, `environments.py`, `_internal/actions/data.py`, `_internal/pagination.py`, `_internal/request.py`, `models/base.py`, `models/data/activity.py`. Je n'ai pas lu `missions/M0.4/brief.md` ni `CLAUDE.md` en entier : `CLAUDE.md` m'a été fourni en contexte, et la tâche tient dans le fichier de l'étape 2a.

## Questions ouvertes
- Faut-il garder `polymarket-client[quant]` comme dépendance, si seuls Gamma, le CLOB et les WebSocket servent plus tard ?
