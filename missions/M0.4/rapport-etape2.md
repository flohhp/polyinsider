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

## 2b. Spécification

Source : `data/cache/api/openapi.json` (173 424 octets, ignoré par Git), obtenu par **une seule requête** `GET https://data-api.polymarket.com/v2/openapi.json` (httpx, timeout 30 s, statut 200, VPN US actif). Aucune autre requête. Titre : « Polymarket Data API v2 », version 0.1.0, serveur de production `https://data-api.polymarket.com`, aucune authentification.

**Choix D4 : httpx (décidé par l'utilisateur).** Le client maison sera un `httpx.Client` injectable ; le SDK n'est pas utilisé pour la Data API.

### Conventions communes (description générale de la spécification)
- **Enveloppe** : toute réponse met sa charge utile dans `data`. Les routes paginées ajoutent `pagination`. Une absence documentée vaut `data: null` ou liste vide, pas une erreur.
- **Pagination par curseur uniquement** : suivre `pagination.next_cursor` jusqu'à `null`. Envoyer un paramètre `offset` est une erreur 400. Les curseurs sont signés et opaques. Pour `trades` et `activity` (parcours par clé, stables), le curseur ne porte que l'ancre et la taille de page : **renvoyer exactement les mêmes filtres à chaque page**, sinon l'ancre est déplacée sans erreur. Pour les classements (`biggest-winners`, `holders`, positions), c'est un parcours par offset caché dans le jeton : une page prise pendant un rafraîchissement peut sauter ou répéter des lignes.
- **Paramètres** : snake_case et camelCase acceptés. `condition` a pour alias `condition_id` et `conditionId`.
- **Unités** : `size` / `volume` nus = parts (shares) ; champs suffixés `_usdc` = USD ; `outcome_index: 999` = issue non étiquetée ; un champ numérique absent ou `null` = indisponible, jamais zéro.
- **Erreurs** : corps JSON `{error, code, retryable, trace_id, parameter?}`. Codes : `invalid_request` 400, `unauthorized`, `not_found` 404, `method_not_allowed` 405, `rate_limited` 429, `internal` 500, `request_timeout` et `dependency_unavailable` 503. L'en-tête `x-trace-id` est renvoyé sur toute réponse.

### Limite de débit
- 429 avec `Retry-After` (secondes) quand la requête est lourde ou que le quota par client est dépassé ; la durée est celle de l'attente restante. Une requête lourde peut d'abord être mise en file brièvement avant le 429.
- 503 `request_timeout` (délai, timeout SQL, plus de connexion disponible) avec `Retry-After` : ce n'est **pas** un 429, le manque est côté serveur. Les deux sont à retenter après le délai donné (`retryable`).
- Aucun en-tête `X-RateLimit-*` dans la spécification, et aucun chiffre de quota. Le seul en-tête de limite est `Retry-After`. La réponse réelle du téléchargement l'expose aussi via `access-control-expose-headers: retry-after,x-trace-id`.

### /v2/status
- Aucun paramètre, non paginé. Réponses : 200 `{data: ServiceStatus}` ; 503 si aucune mesure n'existe encore ou si le serveur est en panne.
- `data` : `computed_at` (texte RFC 3339 UTC), `age_seconds` (entier : âge de l'instantané, rafraîchi en tâche de fond), `serving`, `ingestion` (tous requis).
- `serving` : `mechanisms` (liste de `{name, age_seconds, blocks_behind?}` avec `name` parmi `activity_feed`, `custody_balances`, `pnl`), `lag_seconds` (pire âge, `null` si aucun mécanisme), `worst` (nom du pire).
- `ingestion` : `cursors` (nombre de flux vivants), `chain_id`, `lagging` (flux les plus en retard, du pire au moins pire), `min_synced_block`, `max_synced_block`, `network`, `most_lagged`. Les flux dormants sont exclus.
- Utile pour le contrôle de trous : `serving.lag_seconds` et `age_seconds` disent si les données sont à jour.

### /v2/biggest-winners
- Paramètres (tous facultatifs) : `time_period` (`day` par défaut, `week`, `month`, `all`, appliqué à `resolved_at`), `category` (`overall` par défaut, une catégorie Gamma comme `sports`, ou `combos` / `esports`), `limit` (0 à 1000, taille de la première page, ignoré si `cursor`), `cursor`. Le curseur **fige** `time_period` et `category` : en donner d'autres est une 400.
- Réponse 200 `{data: [BiggestWinner], pagination}`. Une ligne = une **position** gagnante, pas un total par utilisateur. Champs (tous requis) : `win_rank`, `kind` (`market` ou `combo`), `user_id` (portefeuille), `pnl` (= `final_value - initial_value`, USDC), `initial_value`, `final_value`, `resolved_at` (secondes Unix), `condition_id`, `position_id` (token id), `event_id`, `event_slug`, `event_title`, `user_name`, `profile_image`.
- Les lignes `combo` n'ont pas d'événement Gamma (`event_id` 0, `event_slug` vide) : tester `kind` avant de construire un lien. Le classement est un top limité (la description parle d'un top 500 par fenêtre pour `combos`) : ce n'est pas un historique complet.

### /v2/trades
- Paramètres (tous facultatifs) : `user` (adresse), `limit` (0 à 1000, ignoré si `cursor`), `cursor`, `taker_only` (**vrai par défaut** : chaque fill n'apparaît qu'une fois, côté taker ; `false` ajoute les lignes maker), `filter_type` (`CASH` ou `TOKENS`, défaut `TOKENS`), `filter_amount` (taille minimale, **défaut 0,01**, 0 = pareil), `start` et `end` (secondes, inclusifs), `condition` (jusqu'à 20 identifiants séparés par des virgules), `event_id` (jusqu'à 20), `side` (`BUY` ou `SELL`). Pas de valeur par défaut documentée pour `limit`.
- Fenêtres : `start` / `end` ne valent que pour la forme `user` (omis ou 0 : trois ans en arrière / maintenant + 1 jour ; `start=1` = tout l'historique). Les formes `condition` et `event_id` servent une fenêtre fixe de trois ans, le flux sans filtre le mois courant plus le précédent, et ignorent `start` / `end`.
- Réponse 200 `{data: [Trade], pagination}`. 400 si paramètre ou curseur invalide, identifiant `condition` mal formé, ou `user` égal à l'adresse d'un contrat du protocole. 429, 500, 503 comme ci-dessus. Un `condition` bien formé sans trade donne `data: []`.
- `Trade` (champs tous requis) : `proxy_wallet`, `side` (`BUY` / `SELL`, du point de vue de ce portefeuille), `token_id`, `condition_id`, `size` (parts), `price` (USDC par part), `timestamp` (entier, secondes), `title`, `slug`, `icon`, `event_slug`, `outcome`, `outcome_index` (999 = inconnu), `name`, `pseudonym`, `bio`, `profile_image`, `profile_image_optimized`, `transaction_hash`. Pas de champ taker / maker explicite, pas d'identifiant de trade autre que `transaction_hash`. Si `user` est le portefeuille actif d'un compte qui en possède d'autres, le flux contient les trades de tous ; `proxy_wallet` dit lequel.

### Forme de la pagination (champs exacts)
`pagination` = `{limit, offset, has_more, next_cursor}`. `limit`, `offset` et `has_more` sont requis ; `next_cursor` (texte ou `null`) est déclaré non requis mais documenté comme `null` sur la dernière page. `has_more` est exact (sonde, pas déduit du remplissage de la page). `offset` est cosmétique (continuité d'affichage), pas un paramètre à renvoyer. Règle de boucle : continuer tant que `next_cursor` n'est pas `null`.

### Écarts avec `docs/ressources.md` (à signaler, non corrigés)
1. **Limites de débit** : le fichier donne « environ 1 000 requêtes / 10 s » (Data API) et « environ 200 / 10 s » (`/v2/trades`). La spécification ne contient aucun chiffre (seulement « quota par client » et file d'attente pour requêtes lourdes). Les chiffres viennent donc d'ailleurs et ne sont pas vérifiés par ce document. Le comportement fiable est : 429/503 avec `Retry-After`.
2. **Pagination** : conforme (`next_cursor`, `has_more`), mais il manque trois précisions utiles : `offset` est refusé (400), les filtres doivent être identiques à chaque page, et `limit` est plafonné à 1000.
3. **Routes utiles** : la liste est exacte (toutes existent), mais la spécification en contient aussi d'autres non citées : `/v2/activity/combos`, `/v2/approvals`, `/v2/builders/*`, `/v2/live-volume`, `/v2/oi`, `/v2/positions/combos`, `/v2/positions/snapshot`, `/v2/user-volume`, `/v2/value`.
4. **Données couvertes** : non signalé dans `ressources.md` mais important pour les jeux de données : `/v2/trades` est limité à trois ans (formes `user`, `condition`, `event_id`) et au mois courant plus le précédent pour le flux global ; `filter_amount` vaut 0,01 par défaut, donc les très petits trades sont filtrés par défaut, et `filter_amount=0` ne l'évite pas (« 0 means the same ») ; une valeur positive plus petite (par exemple 0.0001) pourrait le faire, non testé ; `taker_only` vaut vrai par défaut.
5. **SDK** : `ressources.md` présente le SDK comme principal pour les données Polymarket ; voir 2a, il ne couvre pas `/v2`.

### /v2/trades a-t-il le même format que /trades ?
**Non, pas le même format** (conclusion par comparaison de la spécification avec le SDK de 2a, sans requête sur `/trades`, qui n'est pas dans la spécification v2). `/v2/trades` renvoie `{data: [...], pagination: {...}}` avec des noms en snake_case (`proxy_wallet`, `token_id`, `condition_id`, `transaction_hash`, `outcome_index`, `timestamp` en entier). Le SDK, écrit pour `/trades`, lit `proxyWallet`, `asset` (renommés `wallet`, `token_id` par ses alias, cf. 2a) : l'ancienne route utilise donc d'autres noms (camelCase, `asset`). Je n'ai pas vérifié le détail de l'enveloppe de l'ancienne route (hypothèse : pas d'enveloppe `data`). Conséquence : les méthodes typées du SDK ne parseront pas correctement `/v2/trades` ; le client httpx devra avoir ses propres modèles, et la couche `polyinsider.contrats` devra convertir (`timestamp` en secondes, `size` en parts).

### Fichiers lus (2b)
`missions/M0.4/brief.md` (section étape 2), `missions/M0.4/rapport-etape2.md`, `docs/ressources.md` (grep), `data/cache/api/openapi.json` (via scripts jetables dans le scratchpad, lancés avec `uv run python -I`). Script de téléchargement jetable : scratchpad, non commité.
