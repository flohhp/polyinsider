# Ressources : stack, API, papiers, données
> Niveau 3 : lu à la demande. Rédacteur : chef de projet. Déplacé de l'ancienne `ROADMAP.md` (§2 et §3) le 2026-12-04, sans modification.

## 2. Stack technique (décidé)

| Brique | Choix |
|---|---|
| OS / éditeur | Windows, VS Code + extension Claude Code |
| Langage | Python 3.12 (`.python-version`, `requires-python >=3.12`) |
| Environnement | `uv` (venv `.venv`) |
| Données Polymarket | SDK `polymarket-client[quant]` (principal) + `httpx` vers Data API v2 `https://data-api.polymarket.com/v2/...` (routes non couvertes) |
| On-chain | Dataset Polymarket-v1 (HuggingFace) ; Dune (SQL) pour vérifier ; Goldsky / subgraph seulement si nécessaire |
| Stockage / analyse | Parquet + DuckDB + pandas/Polars |
| Notebooks | Jupyter (`ipykernel` en dépendance dev) — exploration seulement ; la logique réutilisable va dans `src/polyinsider/` (paquet renommé : le nom `polymarket` est déjà pris par le SDK) |
| Versionnage | Git + GitHub |

Routes Data API v2 utiles : `/v2/trades`, `/v2/activity`, `/v2/holders`, `/v2/positions`, `/v2/user-pnl`, `/v2/user-stats`, `/v2/leaderboard`, `/v2/biggest-winners`, `/v2/prices-history`, `/v2/resolutions`, `/v2/tokens`, `/v2/status`. Spec : `https://data-api.polymarket.com/v2/openapi.json`. Pagination par `cursor` (`pagination.next_cursor`, s'arrêter quand `null`, utiliser `has_more`).

Documentation Polymarket complète (index pour LLM) : `https://docs.polymarket.com/llms.txt`.

---

## 3. Ressources disponibles dans le dépôt

- `papiers scientifiques/From Iran to Taylor Swift Informed Trading in Prediction Markets.pdf` — Mitts & Ofir (2026). 5 signaux combinés en score composite par paire (wallet, marché) : taille du pari relative au marché (cross-sectional), taille relative aux habitudes du trader (within-trader), rentabilité, timing avant l'événement, concentration directionnelle. Période Feb 2024–Feb 2026, >210 000 paires suspectes. **Seuils et pondérations exacts : à extraire (P1.1).**
- `papiers scientifiques/ACDC-Classifying-Insider-Trading-Risk.pdf` — ACDC (août 2026). Profil « Orca » : wallet spécialisé (1 à 2 types de marchés) gagnant ≥ 75 % de ses paris longshot ; 556 Orcas, dont 152 sur marchés militaires. Moitié des Orcas : premier pari longshot dans les 2 jours suivant la création du compte. **Définition exacte de « longshot » et des catégories : à extraire (P1.1).**
- `papiers scientifiques/Polymarket V1 DataBase.pdf` — description du dataset Polymarket-v1 (archive complète on-chain de l'exchange CTF v1, 2022-11-21 → 2026-04-28). Signale des erreurs de classification du sens des trades (taker/maker) qui biaisent les mesures d'informed trading → lire avant d'utiliser le dataset.
- `papiers scientifiques/ForeSightFlow ...pdf` — score de fuite d'information par marché (Information Leakage Score) mesuré par rapport à l'horodatage public de l'événement. Utile pour P2/P3.
- `papiers scientifiques/An Empirical Analysis of Arbitrage and Insider Trading on Polymarket NBA Markets.pdf`, `Prediction Market Accuracy Crowed Wisdom or Informed Minority.pdf`, `The Anatomy of a Blockchain Prediction Market.pdf` — contexte et microstructure.
- `Futures questions.docx` — notes de l'utilisateur (wash trading, comptes multiples). Intégrées dans `docs/pieges.md`.
- `Aide et explications/` — PDF pour l'humain (choix d'implémentation, guide sous-agents). Ne pas modifier.

---
