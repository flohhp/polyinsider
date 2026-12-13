# Brief — M0.4 : client API avec cache

- Rédigé par : chef de projet (chat claude.ai), 2026-12-13 — mission **importante** (non critique)
- Validé par l'utilisateur : **oui** (2026-12-13), décisions D1 à D4 comprises
- Exécutant : coordinateur Claude Code (Sonnet). Code : sous-agent `ingenieur-donnees` (Sonnet). Relecture : sous-agent `relecteur` neuf (Sonnet), jamais l'auteur (règle « Vérification » de `docs/decisions.md`).
- Tâche : P0.8 (`ROADMAP.md`). Dépend de : rien. Servira à M1.4 (cas connus : wallets, marchés), M1.6 (comparaison Polymarket-v1 / Data API), M2.x (trades et prix récents, piège Q9).
- Objectif : fournir `src/polyinsider/api.py`, un client minimal de la Data API v2 qui ne refait jamais deux fois la même requête (cache disque), respecte les limites de débit (erreur 429), suit la pagination par curseur et signale clairement un blocage depuis la France. Test réel : /v2/status et /v2/biggest-winners.

## Entrées (lectures obligatoires)
`CLAUDE.md` (règles absolues : VPN, `uv`), `docs/ressources.md` (sections « Stack technique » et « Data API v2 »), `docs/pieges.md` (Q7, Q8, Q9, Q22), `.claude/rules/donnees.md`, `.claude/zones.toml`, `docs/proprietaires.md`, `src/polyinsider/contrats.py` (pour reprendre son style : écriture atomique, SHA-256 de JSON canonique), `pyproject.toml`.

## Décisions validées par l'utilisateur (cadre de la mission)
- **D1. Emplacement du cache : `data/cache/api/`**, hors Git (`/data/` est déjà dans `.gitignore`). Ni `data/raw/` (lecture seule pour tous), ni `data/processed/` (réservé aux fichiers sous contrat, `docs/contrats.toml`). Une réponse d'API n'est pas un contrat : M0.4 ne produit aucun fichier de `data/processed/`. Zone ajoutée au rôle `ingenieur-donnees` (étape 1).
- **D2. Une requête = un fichier**, toutes ses pages réunies : `data/cache/api/<route>/<cle>.json.gz`, où `<route>` = chemin sans `/v2/` (ex. `biggest-winners`) et `<cle>` = SHA-256 d'un JSON canonique (adresse de base, route, paramètres triés, valeurs converties en texte, **sans** curseur). Les pages sont réunies en mémoire et le fichier n'est écrit qu'une fois la dernière page reçue ; si une page échoue, rien n'est écrit et la requête repart de zéro la fois suivante (accepté par l'utilisateur). Contenu : la requête (URL, paramètres), la date de réception UTC, le nombre de pages et la liste des éléments reçus. Seules les requêtes dont toutes les pages ont répondu en 2xx sont mises en cache. Écriture dans un fichier temporaire puis renommage (jamais de fichier à moitié écrit). Un fichier illisible est ignoré avec un avertissement, puis la page est retéléchargée.
- **D3. Fraîcheur** : par défaut, une réponse en cache est réutilisée sans limite de durée (règle de `.claude/rules/donnees.md`). Exceptions : (a) les routes « vivantes » d'une liste en constante du module, au moins `/v2/status`, ne sont jamais mises en cache ; (b) paramètre `duree_max_s` par appel (au-delà, on retélécharge) ; (c) `rafraichir=True` force le téléchargement et remplace le fichier. Conséquence à noter dans le rapport : la page d'un marché encore ouvert est une photo datée (`recu_le`), pas l'état actuel.
- **D4. Outils** : **aucune nouvelle dépendance**. Choix entre le SDK `polymarket-client` et `httpx` (synchrone, déjà installé) fait avec l'utilisateur **au point d'arrêt de l'étape 2**, après inspection du SDK. Par défaut `httpx` ; le SDK est préféré s'il couvre /v2/status, /v2/biggest-winners et /v2/trades **et** donne accès au JSON brut (ou à des objets faciles à enregistrer puis à reconstruire à l'identique). Ce que le SDK gère déjà (pages, nouvelles tentatives, 429) n'est pas recodé. Débit : limiteur local à 80 % des limites de `docs/ressources.md` (800 requêtes / 10 s en général, 160 / 10 s pour /v2/trades). Erreur 429 : attendre `Retry-After` (sinon attente exponentielle), au plus 5 fois. Erreur 5xx ou délai dépassé : 3 nouvelles tentatives avec attente exponentielle. Autre erreur 4xx : exception immédiate. Délai maximal par requête : 30 s.

## Étape 0 — inventaire
1. `git branch --show-current` (attendu : `main`), `git status` (attendu : propre, hormis ce brief et `missions/M0.4/brouillons/`). Écart : ⏸.
2. Si `missions/M0.2/` ou `missions/M0.3/` existent encore (missions validées, `scripts/verif_memoire.py` les signale) : les déplacer dans `journal/missions/` avec `git mv`, puis `uv run pytest`. Commit sur `main` : `M0.2, M0.3: archivage des missions validées`.
3. Créer la branche `mission/M0.4`. Commit : `M0.4: brief`.
4. Noter dans le rapport : contenu de `data/` (dossiers seulement), présence d'un ancien code d'appel à l'API ailleurs dans le dépôt (`Grep` sur `data-api.polymarket.com` et `httpx`).

## Étape 1 — zone d'écriture
Appliquer `missions/M0.4/brouillons/zones.md` à `.claude/zones.toml` (sans reformuler), créer `data/cache/api/`, puis `uv run python scripts/verif_memoire.py` (0 problème) et `uv run pytest`. Commit : `M0.4: zone du cache d'API`. Le hook de zone relit `.claude/zones.toml` à chaque écriture ; si une écriture de l'ingénieur dans `data/cache/` est quand même refusée : ⏸ (ouvrir une nouvelle session).

## Étape 2 — spécification de l'API et choix SDK / `httpx` ⏸
**2a. SDK, sans réseau** (`ingenieur-donnees`) : lire le code du SDK installé dans `.venv` (`polymarket-client`). Noter dans `missions/M0.4/rapport-etape2.md` : routes de la Data API v2 couvertes (au moins /v2/status, /v2/biggest-winners, /v2/trades), type renvoyé (JSON brut, `dict`, objets typés ?) et moyen d'obtenir le JSON brut, gestion des pages, des nouvelles tentatives et de l'erreur 429, délai maximal par requête, possibilité de remplacer le transport HTTP pour les tests sans réseau. Conclure par une recommandation SDK ou `httpx`, avec ses raisons, en deux ou trois phrases.
**2b. Spécification, avec VPN** : demander à l'utilisateur d'activer son VPN US. Puis `ingenieur-donnees` télécharge une seule fois `https://data-api.polymarket.com/v2/openapi.json` dans `data/cache/api/openapi.json` (petit script `httpx` jetable, non commité). Noter dans le rapport, depuis la spécification : paramètres de /v2/status, /v2/biggest-winners et /v2/trades ; champs exacts de pagination (`pagination.next_cursor`, `has_more` ?) ; forme des réponses ; en-têtes de limite de débit éventuels. Écart avec `docs/ressources.md` : à signaler, pas à corriger. Ajouter ces points à `missions/M0.4/rapport-etape2.md`.
⏸ **Point d'arrêt** : le coordinateur présente `rapport-etape2.md` à l'utilisateur, qui choisit SDK ou `httpx` (D4). Le choix est noté dans le rapport, puis l'étape 3 s'y adapte (si SDK : les fonctions ci-dessous l'enveloppent au lieu d'appeler `httpx`).
En cas d'échec réseau : demander d'abord si le VPN est actif (`CLAUDE.md`).

## Étape 3 — module `src/polyinsider/api.py` (sous-agent `ingenieur-donnees`)
Brief du sous-agent à écrire par le coordinateur dans `missions/M0.4/sous-agents/`, dans ce cadre et selon le choix de l'étape 2. Fonctions courtes, chacune testable ; le transport HTTP, l'horloge et la fonction d'attente sont injectables (pour tester sans réseau ni attente réelle).
1. `cle_cache(base, route, params)` : SHA-256 du JSON canonique (D2). L'ordre des paramètres ne change pas la clé.
2. `Limiteur(max_requetes, fenetre_s)` : fenêtre glissante ; `attendre()` bloque juste le temps nécessaire.
3. Exceptions : `ErreurAPI` (code, URL, extrait du corps) et `AccesBloque(ErreurAPI)`, levée sur erreur de connexion, erreur TLS ou réponse HTML au lieu de JSON, avec le message « Accès bloqué : le VPN US est-il actif ? (piège Q22) ».
4. `ClientAPI(base=..., dossier_cache=..., transport=None, horloge=None, dormir=None)` :
   - `get(route, params=None, rafraichir=False, duree_max_s=None, max_pages=None) -> dict` : cache d'abord (D2, D3) ; sinon requête avec limiteur et nouvelles tentatives (D4), en suivant le curseur jusqu'à `null` (ou `max_pages`) et en réunissant toutes les pages ; puis une seule écriture atomique en cache. Un curseur déjà vu lève `ErreurAPI` (boucle infinie). `max_pages` fait partie de la clé (une requête tronquée n'est pas confondue avec la requête complète) ;
   - `stats` : compteurs `reseau`, `cache`, `attentes_429`, `nouvelles_tentatives` (vérification de l'étape 5 et du rapport).
5. Raccourcis : `statut()` (/v2/status) et `plus_gros_gagnants(**params)` (/v2/biggest-winners, toutes pages).
6. `main()` lancé par `uv run python -m polyinsider.api` : appelle `statut()` puis la première page de `plus_gros_gagnants()`, affiche un résumé et les `stats`.

Tests `tests/test_api.py`, **sans réseau** (`httpx.MockTransport`, horloge et attente simulées) : même requête deux fois → 1 seul appel réseau ; ordre des paramètres sans effet sur la clé ; paramètre différent → autre clé ; réponse non 2xx jamais en cache ; 429 avec `Retry-After` → attente puis succès ; 429 répété au-delà de 5 → erreur ; 5xx → nouvelles tentatives puis succès ou erreur ; 404 → erreur immédiate ; réponse HTML → `AccesBloque` ; pagination : suit le curseur, s'arrête sur `null`, `max_pages` respecté et présent dans la clé, boucle détectée, toutes les pages dans un seul fichier, relu au 2e passage sans appel réseau ; une page en erreur au milieu → aucun fichier écrit ; route vivante jamais en cache ; `rafraichir` et `duree_max_s` ; fichier de cache corrompu → avertissement et retéléchargement ; aucun fichier temporaire restant ; chemin de cache avec accents ; limiteur : jamais plus de N requêtes par fenêtre.
`uv run pytest` vert. Commit(s) : `M0.4: client API avec cache` (skill `fin-de-session` du sous-agent ; le coordinateur vérifie `git status` après son retour).

## Étape 4 — relecture (sous-agent `relecteur` neuf)
Lecture du code et des tests de l'étape 3, en cherchant surtout : clé de cache instable (types des valeurs, `None`, listes, ordre), requête incomplète ou en erreur mise en cache, boucle infinie (pagination, nouvelles tentatives), limiteur faux à la limite de fenêtre, requête sans délai maximal, écriture non atomique, données personnelles ou secrets dans les journaux. Rendu tel quel dans `missions/M0.4/relecture.md` ; tests indépendants dans `tests/relecteur/`. Corrections par `ingenieur-donnees`, puis le relecteur confirme. Commit : `M0.4: relecture et corrections`.

## Étape 5 — essai réel ⏸ (demander l'accord et le VPN avant)
Par `ingenieur-donnees` :
1. `uv run python -m polyinsider.api` : /v2/status répond ; noter la fraîcheur des données (piège Q8).
2. /v2/biggest-winners : `max_pages=3`. Noter dans le rapport : champs renvoyés, nombre de lignes par page, période couverte, utilité pour les cas connus (P1.3 : adresses complètes des wallets Maduro ?).
3. Relancer exactement les mêmes appels : `stats["reseau"]` doit valoir 1 (seulement /v2/status), tout le reste vient du cache.
Au total, au plus 20 requêtes réseau dans cette étape.

## Étape 6 — rapport et fusion
Rapport `missions/M0.4/rapport.md` (skill `rapport-de-mission`), avec une section « Pour le chef de projet » (mémoire commune à mettre à jour ; ne pas modifier ces fichiers) : au moins `docs/ressources.md` (client, choix SDK ou `httpx` et ses raisons, cache, écarts avec la spécification, routes couvertes par le SDK), `.claude/rules/donnees.md` (appeler l'API par `polyinsider.api`), `docs/proprietaires.md` (ligne `data/cache/`), `CLAUDE.md` (commande `uv run python -m polyinsider.api` ?), `docs/pieges.md` (nouveaux pièges).
Fusion (mission non critique) par le coordinateur, quand : étapes 1 à 5 réussies, `uv run python scripts/verif_memoire.py` à 0, `uv run pytest` vert, relecture sans point bloquant. `git switch main`, `git merge --no-ff mission/M0.4 -m "M0.4: client API avec cache"`, `uv run pytest`, ⏸ push, ⏸ suppression de la branche.

## Interdits
Ceux de `CLAUDE.md` et de `docs/proprietaires.md`. En plus : aucune nouvelle dépendance ; uniquement des requêtes GET vers `data-api.polymarket.com` (aucune autre adresse, aucune route d'ordre, aucun `SecureClient`, aucune clé) ; au plus 50 requêtes réseau sur toute la mission sans ⏸ ; rien écrire dans `data/raw/` ni `data/processed/` ; ne pas modifier `src/polyinsider/contrats.py`, `src/polyinsider/signals/`, `docs/` ; aucune requête réseau dans les tests.

## Critère de fin
Zone installée ; choix SDK / `httpx` fait par l'utilisateur et noté ; `src/polyinsider/api.py` et ses tests verts sans réseau ; relecture sans point bloquant ; essai réel : /v2/status et /v2/biggest-winners répondent, et le second passage ne fait aucune requête réseau hors /v2/status ; rapport écrit avec sa section « Pour le chef de projet ».

## Budget
Coordinateur, `ingenieur-donnees` et `relecteur` en Sonnet. Environ 1 h 30 de travail ; au-delà, ou en cas d'imprévu, s'arrêter et rendre compte.
