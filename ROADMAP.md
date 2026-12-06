# ROADMAP.md — objectifs, phases, tâches et missions

> Niveau 3. Dernière mise à jour : 2026-12-06.
> Statut d'une **tâche** (P…, section 3) : `[A FAIRE]` `[EN COURS]` `[FAIT]` `[REPORTE]` `[ECHEC]` `[BLOQUE]` `[ABANDONNE]`.
> Statut d'une **mission** (M…, section 2) : Proposée · À faire · En cours · Fait, à valider · Fait ✔ (validée par l'utilisateur) · Reporté · Abandonné.
> Chaque tâche et chaque mission a un identifiant stable. Ne jamais renuméroter ; ajouter `P1.3b` ou `M1.1b` si besoin.

---

## 1. Objectif et stratégie générale

**Question de recherche** : sur Polymarket, peut-on (a) identifier a posteriori des positions prises avec une information privilégiée (« informed trading »), (b) les détecter en temps réel, (c) les copier de façon rentable après prise en compte des frais, du glissement et de la concurrence des bots ?

**Unité d'analyse** : la paire (wallet, marché), pas le wallet seul (un initié est informé sur un événement, pas sur tous). Choix inspiré de Mitts & Ofir, dont l'article travaille sur (wallet, marché, token d'issue) : voir `docs/signaux-mitts-ofir.md`.

**Phases** :
- **P0** Outils et environnement.
- **P1** Reproduire la littérature (signaux Mitts & Ofir, filtre Orca d'ACDC) sur un petit échantillon de marchés connus.
- **P2** Mesurer la « copiabilité » : mouvement du prix après chaque trade suspect (minutes / heures). C'est le critère central du projet.
- **P3** Étendre à tout l'historique, chercher de nouveaux signaux (âge du wallet, origine des fonds, liens entre wallets).
- **P4** Détection en temps réel (WebSocket) + paper trading avec modèle d'impact de son propre ordre.
- **P5** Trading réel automatisé (hors de France uniquement, portefeuille dédié, Session Keys).

**Thèmes** (organisation des agents, différente des phases) : thème 1 = signaux, thème 2 = copiabilité (gain espéré par trade copié), thème 3 = stratégie de trading.

**Contraintes de stratégie** :
- L'utilisateur est uniquement **taker** (pas market maker, pas builder) → modéliser frais taker et rabais taker.
- Le signal est public (blockchain) : les bots et baleines le copient déjà (constat ACDC sur les marchés militaires / Iran). La rentabilité dépend de la vitesse et du prix restant après le premier mouvement.
- Objectif secondaire de l'utilisateur : apprendre à utiliser les outils d'IA (Claude Code, sous-agents) de façon démontrable sur un CV. Garder le projet propre, versionné, documenté.

---

## 2. Missions (identifiants M…, tableau blanc de l'architecture)

Le détail (rôle, modèle, importance, dépendances) est sur le tableau blanc, tenu par le chef de projet.

| ID | Mission | Statut |
|---|---|---|
| M0.0 | Concevoir l'architecture multi-agents (P0.9) | En cours |
| M0.7 | Adopter le multi-agents : fusion dans `main` | Fait ✔ |
| M0.1 | Restructurer la mémoire (CLAUDE.md court, règles, propriété, hooks) | Fait, à valider (validation en même temps que M0.1b) |
| M0.1b | Fiabiliser la mémoire (principes : `docs/decisions.md`, 2026-12-05) | En cours |
| M0.2 | Fiches de rôle (P0.6) | À faire |
| M0.3 | Contrats de données entre thèmes | À faire |
| M0.4 | Client API avec cache (P0.8) | À faire |
| M0.5 | Isoler l'échantillon de test de l'auditeur | À faire |
| M1.1 | Recenser les méthodes statistiques de détection dans tous les papiers (P1.1). Livrable : `reports/M1_1_methodes.md` | À faire |
| M1.1b | Chercher de nouveaux papiers | À faire |
| M1.1c | Choisir les méthodes à coder (utilisateur + chef de projet) | À faire |
| M1.2 | Finir Mitts & Ofir en modèle `notre_choix`, corriger le « bug σ nul » (P1.4) | En cours |
| M1.6 | Qualité des données : sens des trades (Q2), trous (Q8) | À faire |
| M1.7 | Score « temps réel » sans signaux utilisant le résultat (Q13) | À faire |
| M1.3 | Filtre Orca (P1.5) | À faire |
| M1.5 | Coder et tester les méthodes retenues | À faire |
| M1.4 | Cas connus et validation (P1.3, P1.6) | À faire |
| M2.1 → M2.5 | Copiabilité : gain naïf, durée, impact, délai, go / no-go (P2) | À faire |
| M3.x, M4.x | Amélioration des signaux, stratégies, temps réel (P3, P4) | À faire |
| M9.1 | Tenir à jour les feuilles de route et le journal | En cours |
| M9.2 | Suivi du budget de tokens par mission | À faire |

---

## 3. Feuille de route détaillée (identifiants P…)

### P0 — Outils et environnement
- `P0.1` [FAIT] Choix des outils (`docs/ressources.md`). 2026-11-27.
- `P0.2` [FAIT] Environnement Python et projet uv créés (paquet `polyinsider`, détails : `docs/ressources.md`). 2026-11-27.
- `P0.3` [FAIT] Dépendances installées : `polymarket-client[quant]`, `duckdb`, `httpx`, `pandas`, `pyarrow`, `ipykernel` (dev).
- `P0.4` [FAIT] Accès aux API Polymarket vérifié via VPN US (routes `/v2/...` OK). Sans VPN depuis la France : bloqué.
- `P0.5` [FAIT] Arborescence créée : `data/raw/`, `data/processed/`, `notebooks/`, `src/polyinsider/`, `tests/`, `reports/` (fichiers `.gitkeep` pour que Git suive les dossiers vides). `data/` et `.env` ajoutés au `.gitignore`. 2026-11-30.
- `P0.6` [A FAIRE] = **M0.2** (redéfinie le 2026-12-04) : écrire les fiches de rôle `.claude/agents/` selon l'architecture multi-agents (rôles, modèles, outils, hook de zone), plus la routine et le hook de fin de session Git.
- `P0.7` [FAIT] Premier commit Git et dépôt GitHub privé (`docs/ressources.md`). 2026-11-30.
- `P0.9` [EN COURS] **Passage au multi-agents.** 2026-12-04 : adopté comme nouvelle direction (M0.7, fusion dans `main`). En cours : conception de l'architecture (M0.0) et restructuration de la mémoire (M0.1). Historique détaillé de l'essai : `journal/2026-12.md`.
- `P0.8` [A FAIRE] = **M0.4**. Module `src/polyinsider/api.py` (à créer) : client Data API v2 minimal avec cache disque, gestion `429`, pagination par curseur. Test : récupérer /v2/status et /v2/biggest-winners.

### P1 — Reproduire la littérature (court terme, priorité actuelle)
- `P1.1` [A FAIRE] = **M1.1** (reformulée le 2026-12-04) : **recenser, dans tous les papiers du dossier, les méthodes statistiques** qui permettent de signaler un trade potentiellement informé (pas seulement des seuils). Pour chaque méthode : statistique utilisée, unité étudiée (trade, portefeuille, paire), données nécessaires, validation faite par les auteurs, utilisable en temps réel ou non, page source (`papiers scientifiques/<fichier>.pdf p.X`). Livrable : `reports/M1_1_methodes.md`. Suites : M1.1b (nouveaux papiers), M1.1c (choix des méthodes à coder, utilisateur + chef de projet), M1.5 (codage).
- `P1.2` [A FAIRE] **Données**. Vérifier si le dataset Polymarket-v1 (`https://huggingface.co/datasets/TimeSeventeen/Polymarket-v1`) est téléchargeable, sa taille, son schéma, sa licence. Statut connu : existence confirmée (papier publié juin 2026). Si inexploitable → Data API v2 via VPN. **Commencer petit : 5 à 10 marchés** contenant les cas connus (P1.3).
  - Couverture du dataset : `docs/ressources.md`.
- `P1.3` [A FAIRE] **Constituer le jeu de cas connus (vérité terrain)**. Pour chacun : marché(s), `condition_id`, adresses complètes des wallets, dates, montants. Livrable : `data/processed/known_cases.csv` + sources.
  - Maduro (capture, 2–3 janvier 2026) : 3 wallets signalés par Lookonchain, dont un préfixé `0x31a5` (~34 k$ misés → ~410 k$ de gain) et un préfixé `0xa72D` (~5,8 k$ → ~75 k$). **Adresses complètes à retrouver.** Wallets créés et financés quelques jours avant.
  - Iran : frappes US de juin 2025 et frappes US–Israël de février 2026 (marchés militaires ; cas central du rapport ACDC, section « Case Study: US Strike on Iran »).
  - Axiom / enquête ZachXBT (février 2026) : ~8 wallets ayant gagné >1,2 M$, nombreux wallets n'ayant tradé que ce marché.
  - Optionnel : cas Gannon Van Dyke (militaire inculpé, raid Venezuela) — noter qu'ACDC indique qu'il n'est PAS un Orca (positions construites progressivement) → bon test de faux négatif.
- `P1.4` [EN COURS] = **M1.2**. **Implémenter les 5 signaux de Mitts & Ofir** et les tester. Code, résultats, bugs connus, écart reporté : `docs/signaux-mitts-ofir.md`.
- `P1.5` [A FAIRE] = **M1.3**. **Implémenter le filtre Orca d'ACDC** dans `src/polyinsider/signals/orca.py` (à créer).
- `P1.6` [A FAIRE] **Validation** : les signaux de P1.4 et P1.5 retrouvent-ils les wallets Maduro, Iran, Axiom ? Livrable : `reports/P1_6_validation.md` (rang de chaque cas connu dans le score, faux positifs évidents, cas manqués et pourquoi). Critère de succès : les cas connus sont dans le top des paires suspectes de leur marché. Relecture : rôle relecteur (défini par M0.2).

### P2 — Mesurer la copiabilité (critère central)
- `P2.1` [A FAIRE] Pour chaque trade suspect : trajectoire du prix à +1 min, +5 min, +15 min, +1 h, +6 h, +24 h, puis jusqu'à la résolution. Utiliser les trades individuels (voir Q9 dans `docs/pieges.md`).
- `P2.2` [A FAIRE] Estimer le prix réellement obtenable par un copieur : profondeur du carnet / taille disponible, frais taker, glissement, délai de réaction.
- `P2.3` [A FAIRE] Identifier les copieurs existants (bots, baleines) qui suivent les trades suspects : délai moyen, volume. Reprendre la méthodologie ACDC.
- `P2.4` [A FAIRE] = **M2.5**. Conclusion go / no-go selon le critère validé (`docs/decisions.md`, « Go / no-go de la phase P2 »). Livrable : `reports/P2_copiabilite.md`.

### P3 — Extension et nouveaux signaux
- `P3.1` [A FAIRE] Étendre le pipeline à tout l'historique disponible.
- `P3.2` [A FAIRE] Nouveaux signaux : âge du wallet au moment du pari, délai création → premier pari, origine des fonds (exchange centralisé, bridge, mixer, autre wallet suspect), nombre de marchés tradés, catégorie du marché (risque élevé : décisions d'un individu ou petit groupe — militaire, exécutif, banque centrale ; risque faible : élections).
- `P3.3` [A FAIRE] Regroupement de wallets d'un même acteur (voir `docs/pieges.md`, Q3).
- `P3.4` [A FAIRE] Backtest de stratégies de copie sur l'historique (walk-forward, sans fuite d'information).

### P4 — Temps réel et paper trading
- `P4.1` [A FAIRE] Flux temps réel (`AsyncPublicClient.subscribe()`, WebSocket marché, RTDS / PolyBolt pour l'activité).
- `P4.2` [A FAIRE] Scoring en ligne d'un trade dès son apparition (latence cible à définir après P2).
- `P4.3` [A FAIRE] Paper trading avec modèle d'impact de son propre ordre ; journalisation de chaque décision.

### P5 — Trading réel (hors de France uniquement)
- `P5.1` [A FAIRE] Portefeuille dédié, fonds limités, clé dans `.env`, Session Keys. `SecureClient` du SDK.
- `P5.2` [A FAIRE] Vérification géographique avant chaque ordre (`GET https://polymarket.com/api/geoblock`). Cas de la France : Q22 dans `docs/pieges.md`.
- `P5.3` [A FAIRE] Garde-fous : taille max par trade, perte max journalière, coupe-circuit manuel.
