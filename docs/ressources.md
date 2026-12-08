# Ressources : stack, API, papiers, données
> Niveau 3.

## Stack technique (décidé)

| Brique | Choix |
|---|---|
| OS / éditeur | Windows, VS Code + extension Claude Code |
| Langage | Python 3.12 (`.python-version`, `requires-python >=3.12`) |
| Environnement | `uv` (venv `.venv`) |
| Paquet du projet | `src/polyinsider/` (le nom `polymarket` est déjà pris par le SDK) |
| Données Polymarket | SDK `polymarket-client[quant]` (principal) + `httpx` vers la Data API v2 (routes non couvertes par le SDK) |
| On-chain | Jeux de données HuggingFace (section « Jeux de données ») ; Dune (SQL) pour vérifier ; Goldsky / subgraph seulement si nécessaire |
| Stockage / analyse | Parquet + DuckDB + pandas (Polars possible, non installé) |
| Notebooks | Jupyter (`ipykernel` en dépendance dev), pour l'exploration seulement ; la logique réutilisable va dans `src/polyinsider/` |
| Dépendances installées | `polymarket-client[quant]`, `duckdb`, `httpx`, `pandas`, `pyarrow`, `ipykernel` (dev) |
| Versionnage | Git + GitHub, dépôt privé https://github.com/flohhp/polyinsider (branche `main`) |

## Data API v2
- Adresse : https://data-api.polymarket.com/v2/ ; spécification : https://data-api.polymarket.com/v2/openapi.json.
- Routes utiles : /v2/trades, /v2/activity, /v2/holders, /v2/positions, /v2/user-pnl, /v2/user-stats, /v2/leaderboard, /v2/biggest-winners, /v2/prices-history, /v2/resolutions, /v2/tokens, /v2/status.
- Pagination par curseur : lire `pagination.next_cursor`, s'arrêter quand il vaut `null`, utiliser `has_more`.
- Limites de débit : environ 1 000 requêtes / 10 s pour la Data API, environ 200 requêtes / 10 s pour /v2/trades. En cas d'erreur 429, attendre la durée indiquée par l'en-tête `Retry-After`.
- Documentation Polymarket complète (index pour LLM) : https://docs.polymarket.com/llms.txt.

## Autres API et flux Polymarket
- API Gamma : métadonnées des marchés, dont le champ `version` (CTF v1 ou Protocol V2, voir Q6). Adresse : documentation ci-dessus.
- Temps réel (P4) : `AsyncPublicClient.subscribe()` du SDK, WebSocket du marché (carnet d'ordres), RTDS / PolyBolt pour l'activité.
- Vérification géographique avant un ordre (P5) : `GET https://polymarket.com/api/geoblock`.

## Jeux de données
### users.parquet (dataset HuggingFace wilsonwangwang/Polymarket_data_fixed)
- Utilisé pour les calculs de Mitts & Ofir (51,5 Go). Les lignes `role='taker'` sont les aggregate fills (voir Q1).

### SII-WANGZJ (HuggingFace)
- Dataset communautaire avec des trous de plusieurs heures à plusieurs jours (voir Q8). Non utilisé.

### Polymarket-v1 (HuggingFace)
- Archive complète on-chain de l'exchange CTF v1, du 2022-11-21 au 2026-04-28 : rien après, et rien sur Protocol V2. Pour les marchés plus récents : la Data API ou un autre indexeur.
- Le sens des trades y est souvent mal classé : voir Q2 dans `docs/pieges.md` avant de l'utiliser.
- Téléchargement, taille, schéma, licence : à évaluer (tâche P1.2 de `ROADMAP.md`).

## Papiers (`papiers scientifiques/`)
Les méthodes de détection de chaque papier sont à recenser dans la mission M1.1 (`ROADMAP.md`, P1.1).
- `From Iran to Taylor Swift Informed Trading in Prediction Markets.pdf` — Mitts & Ofir (2026). 5 signaux combinés en score composite : taille du pari relative au marché, taille relative aux habitudes du trader, rentabilité, timing avant l'événement, concentration directionnelle. Unité de l'article et notre choix : `docs/signaux-mitts-ofir.md`. Période février 2024 – février 2026, plus de 210 000 paires suspectes. Notre implémentation : `docs/signaux-mitts-ofir.md`.
- `ACDC-Classifying-Insider-Trading-Risk.pdf` — ACDC (août 2026). Profil « Orca » : wallet spécialisé (1 à 2 types de marchés) qui gagne au moins 75 % de ses paris longshot ; 556 Orcas, dont 152 sur des marchés militaires. La moitié des Orcas font leur premier pari longshot dans les 2 jours qui suivent la création du compte.
- `Polymarket V1 DataBase.pdf` — description du dataset Polymarket-v1 (voir la section ci-dessus).
- `ForeSightFlow An Information Leakage Score Framework for Prediction Markets.pdf` — score de fuite d'information par marché, mesuré par rapport à l'horodatage public de l'événement. Utile pour P2/P3.
- `An Empirical Analysis of Arbitrage and Insider Trading on Polymarket NBA Markets.pdf`, `Prediction Market Accuracy Crowed Wisdom or Informed Minority.pdf`, `The Anatomy of a Blockchain Prediction Market.pdf` — contexte et microstructure.

## Autres documents
- `Aide et explications/` : PDF et notes de l'utilisateur (choix d'implémentation, guide des sous-agents, `Futures questions.docx` sur le wash trading et les comptes multiples, déjà repris dans `docs/pieges.md`). Rédacteurs : `docs/proprietaires.md`.
