# ROADMAP.md — objectifs, phases, tâches et missions

> Niveau 3. Dernière mise à jour : 2026-12-13 (M0.4 validée).
> Statut d'une **tâche** (P…, section 3) : `[A FAIRE]` `[EN COURS]` `[FAIT]` `[REPORTE]` `[ECHEC]` `[BLOQUE]` `[ABANDONNE]`.
> Statut d'une **mission** (M…, section 2) : Proposée · À faire · En cours · Fait, à valider · Fait ✔ (validée par l'utilisateur) · Reporté · Abandonné.
> Mission **critique** = importance « Critique » dans le tableau de la section 2 (sa fusion dans `main` demande en plus l'accord de l'utilisateur).
> Chaque tâche et chaque mission a un identifiant stable. Ne jamais renuméroter ; ajouter `P1.3b` ou `M1.1b` si besoin.

---

## 1. Objectif et stratégie générale

**Question de recherche** : sur Polymarket, peut-on (a) identifier a posteriori des positions prises avec une information privilégiée (« informed trading »), (b) les détecter en temps réel, (c) les copier de façon rentable après prise en compte des frais, du glissement et de la concurrence des bots ?

**Unité d'analyse** : la paire (wallet, marché), pas le wallet seul (un initié est informé sur un événement, pas sur tous). Choix inspiré de Mitts & Ofir (unité exacte de l'article : `docs/signaux-mitts-ofir.md`).

**Phases** :
- **P0** Outils et environnement.
- **P1** Reproduire la littérature (signaux Mitts & Ofir, filtre Orca d'ACDC) et la valider sur les cas connus. Mitts & Ofir est déjà calculé sur tout l'historique disponible (février 2024 – février 2026).
- **P2** Mesurer la « copiabilité » : mouvement du prix après chaque trade suspect (minutes / heures). C'est le critère central du projet.
- **P3** Étendre à tout l'historique, chercher de nouveaux signaux (âge du wallet, origine des fonds, liens entre wallets).
- **P4** Détection en temps réel (WebSocket) + paper trading avec modèle d'impact de son propre ordre.
- **P5** Trading réel automatisé (hors de France uniquement, portefeuille dédié, Session Keys).

**Thèmes** (organisation des agents, différente des phases) : thème 1 = signaux, thème 2 = copiabilité, thème 3 = stratégie de trading (rôle de chacun : `docs/decisions.md`).

**Contraintes de stratégie** :
- L'utilisateur est uniquement **taker** (pas market maker, pas builder) → modéliser frais taker et rabais taker.
- Le signal est public (blockchain) : les bots et baleines le copient déjà (constat ACDC sur les marchés militaires / Iran). La rentabilité dépend de la vitesse et du prix restant après le premier mouvement.
- Objectif secondaire de l'utilisateur : apprendre à utiliser les outils d'IA (Claude Code, sous-agents) de façon démontrable sur un CV. Garder le projet propre, versionné, documenté.

---

## 2. Missions (identifiants M…)

Vue d'ensemble pour l'utilisateur : tableau blanc https://claude.ai/artifact/T5e7c6gnz5LDs3MtfX2SSn. Rôle et modèle de chaque mission : `docs/architecture.md`. Ce tableau-ci est la référence pour l'intitulé, le statut et les dépendances.

| ID | Mission | Tâches | Importance | Dépend de | Statut |
|---|---|---|---|---|---|
| M0.0 | Concevoir l'architecture multi-agents | P0.9 | Critique | — | Fait ✔ (`docs/architecture.md`) |
| M0.7 | Adopter le multi-agents : fusion de la branche d'essai dans `main` | P0.9 | Critique | — | Fait ✔ |
| M0.1 | Restructurer la mémoire (CLAUDE.md court, règles par dossier, carte de propriété, hook de zone générique) | — | Critique | M0.7 | Fait ✔ |
| M0.1b | Fiabiliser la mémoire (principes : `docs/decisions.md`, 2026-12-05) | — | Critique | M0.1 | Fait ✔ |
| M0.2 | Fiches de rôle avec leur hook de zone, routine et hook de fin de session Git | P0.6 | Critique | M0.1b | Fait ✔ |
| M0.3 | Contrats de données entre thèmes (formats, hash des entrées) | — | Critique | M0.1 | Fait ✔ (`docs/contrats.toml`, `src/polyinsider/contrats.py`) |
| M0.4 | Client API avec cache | P0.8 | Importante | — | Fait ✔ (`src/polyinsider/api.py`) |
| M0.5 | Isoler l'échantillon de test réservé à l'auditeur de backtest | — | Critique | M0.1 | À faire |
| M1.1 | Recenser les méthodes statistiques de détection dans tous les papiers. Livrable : `reports/M1_1_methodes.md` | P1.1 | Critique | — | À faire |
| M1.1b | Chercher de nouveaux papiers | — | Importante | M1.1 | À faire |
| M1.1c | Choisir les méthodes à coder (utilisateur + chef de projet) | — | Critique | M1.1 | À faire |
| M1.2 | Finir Mitts & Ofir en modèle `notre_choix` et corriger les bugs connus | P1.4 | Critique | — | En cours |
| M1.6 | Qualité des données : dataset Polymarket-v1, sens des trades (Q2), trous (Q8) | P1.2 | Critique | — | À faire |
| M1.7 | Score « temps réel » sans les signaux qui utilisent le résultat du marché | — | Critique | M1.2 | À faire |
| M1.3 | Filtre Orca d'ACDC | P1.5 | Importante | M1.1 | À faire |
| M1.5 | Coder et tester les méthodes retenues | — | Critique | M1.1c | À faire |
| M1.4 | Cas connus et validation | P1.3, P1.6 | Critique | M1.2, M1.5, M1.6 | À faire |
| M2.1 | Gain naïf juste après chaque trade suspect | P2.1 | Critique | M1.7, M0.3 | À faire |
| M2.2 | Durée jusqu'à la résolution, gain annualisé | — | Importante | M2.1 | À faire |
| M2.3 | Impact de mon ordre sur le prix | P2.2 | Importante | M2.1 | À faire |
| M2.4 | Temps de réaction, copieurs existants | P2.3 | Importante | M2.1 | À faire |
| M2.5 | Go / no-go | P2.4 | Critique | M2.2, M2.3, M2.4 | À faire |
| M3.1 | Pertinence des signaux face au gain de copie | — | Critique | M2.5 | À faire |
| M3.2 | Poids des signaux, ML simple | — | Importante | M3.1 | À faire |
| M3.3 | Signaux par catégorie de marché | — | Importante | M3.1 | À faire |
| M3.4 | Nouveaux signaux | P3.2 | Importante | M3.1 | À faire |
| M3.5 | Bibliographie des stratégies existantes | — | Secondaire | — | À faire |
| M3.6 | Backtest de stratégies existantes | P3.4 | Importante | M2.5 | À faire |
| M4.1 | Portefeuilles liés | P3.3 | Secondaire | M1.4 | À faire |
| M4.2 | Stratégies innovantes, ML | — | Secondaire | M3.6 | À faire |
| M4.3 | Temps réel et paper trading | P4.1 à P4.3 | Importante | M2.5 | À faire |
| M9.1 | Tenir à jour les feuilles de route et le journal | — | Importante | — | En cours |
| M9.2 | Suivi du budget de tokens par mission | — | Importante | — | À faire |

Tâches sans mission pour l'instant : P3.1 et P5.

---

## 3. Feuille de route détaillée (identifiants P…)

### P0 — Outils et environnement
- `P0.1` [FAIT] Choix des outils (`docs/ressources.md`). 2026-11-27.
- `P0.2` [FAIT] Environnement Python et projet uv créés (paquet `polyinsider`, détails : `docs/ressources.md`). 2026-11-27.
- `P0.3` [FAIT] Dépendances installées (liste : `docs/ressources.md`).
- `P0.4` [FAIT] Accès aux API Polymarket vérifié via VPN US (routes `/v2/...` OK).
- `P0.5` [FAIT] Arborescence créée : `data/raw/`, `data/processed/`, `notebooks/`, `src/polyinsider/`, `tests/`, `reports/` (fichiers `.gitkeep` pour que Git suive les dossiers vides). `data/` et `.env` ajoutés au `.gitignore`. 2026-11-30.
- `P0.6` [FAIT] = **M0.2** (redéfinie le 2026-12-04), 2026-12-10, rapport `journal/missions/M0.2/rapport.md` : écrire les fiches de rôle `.claude/agents/` selon l'architecture multi-agents (rôles, modèles, outils, hook de zone), plus la routine et le hook de fin de session Git.
- `P0.7` [FAIT] Premier commit Git et dépôt GitHub privé (`docs/ressources.md`). 2026-11-30.
- `P0.9` [EN COURS] **Passage au multi-agents.** 2026-12-04 : adopté comme nouvelle direction (M0.7, fusion dans `main`). Missions en cours : tableau de la section 2. Historique de l'essai : `journal/2026-12.md`.
- `P0.8` [FAIT] = **M0.4**, 2026-12-13, rapport `journal/missions/M0.4/rapport.md` : client Data API v2 `src/polyinsider/api.py` (`httpx`, cache disque, `429`, curseur). Usage et limites : `docs/ressources.md` (« Data API v2 »).

### P1 — Reproduire la littérature (court terme, priorité actuelle)
- `P1.1` [A FAIRE] = **M1.1** (reformulée le 2026-12-04) : **recenser, dans tous les papiers du dossier, les méthodes statistiques** qui permettent de signaler un trade potentiellement informé (pas seulement des seuils). Pour chaque méthode : statistique utilisée, unité étudiée (trade, portefeuille, paire), données nécessaires, validation faite par les auteurs, utilisable en temps réel ou non, page source (`papiers scientifiques/<fichier>.pdf p.X`). Livrable et missions qui suivent : tableau de la section 2.
- `P1.2` [A FAIRE] = partie de **M1.6**. **Données**. Vérifier si le dataset Polymarket-v1 (`https://huggingface.co/datasets/TimeSeventeen/Polymarket-v1`) est téléchargeable, sa taille, son schéma, sa licence. Statut connu : existence confirmée (papier publié juin 2026). Si inexploitable → Data API v2 via VPN. À inclure dans le brief de M1.6 : point 7 de la relecture de M0.4 (horloge monotone du limiteur, `journal/missions/M0.4/relecture.md`), retrait de l'option `[quant]` (`docs/decisions.md`, 2026-12-13), réglages par défaut de /v2/trades (piège Q28).
  - Couverture du dataset : `docs/ressources.md`.
- `P1.3` [A FAIRE] = partie de **M1.4**. **Constituer le jeu de cas connus (vérité terrain)**. Pour chacun : marché(s), `condition_id`, adresses complètes des wallets, dates, montants. Livrable : `data/processed/known_cases.csv` + sources. Adresses des wallets : /v2/trades filtrée sur le marché (/v2/biggest-winners ne convient pas, piège Q30).
  - Maduro (capture, 2–3 janvier 2026) : 3 wallets signalés par Lookonchain, dont un préfixé `0x31a5` (~34 k$ misés → ~410 k$ de gain) et un préfixé `0xa72D` (~5,8 k$ → ~75 k$). **Adresses complètes à retrouver.** Wallets créés et financés quelques jours avant.
  - Iran : frappes US de juin 2025 et frappes US–Israël de février 2026 (marchés militaires ; cas central du rapport ACDC, section « Case Study: US Strike on Iran »).
  - Axiom / enquête ZachXBT (février 2026) : ~8 wallets ayant gagné >1,2 M$, nombreux wallets n'ayant tradé que ce marché.
  - Optionnel : cas Gannon Van Dyke (militaire inculpé, raid Venezuela) — noter qu'ACDC indique qu'il n'est PAS un Orca (positions construites progressivement) → bon test de faux négatif.
- `P1.4` [EN COURS] = **M1.2**. **Implémenter les 5 signaux de Mitts & Ofir** et les tester. Code, résultats, bugs connus, écart reporté : `docs/signaux-mitts-ofir.md`. Sorties à passer sous contrat (`fills`, `paires_suspectes`) dans M1.2 ; bugs B1 et B5 en priorité (`docs/signaux-mitts-ofir.md`).
- `P1.5` [A FAIRE] = **M1.3**. **Implémenter le filtre Orca d'ACDC** dans `src/polyinsider/signals/orca.py` (à créer).
- `P1.6` [A FAIRE] = partie de **M1.4**. **Validation** : les signaux de P1.4 et P1.5 retrouvent-ils les wallets Maduro, Iran, Axiom ? Livrable : `reports/P1_6_validation.md` (rang de chaque cas connu dans le score, faux positifs évidents, cas manqués et pourquoi). Comparer aussi les modèles `notre_choix` et `article` de Mitts & Ofir. Critère de succès : les cas connus sont dans le top des paires suspectes de leur marché (taille du top à fixer dans le brief de M1.4). Vérification : règle « Vérification » de `docs/decisions.md` (résultats chiffrés).

### P2 — Mesurer la copiabilité (critère central)
- `P2.1` [A FAIRE] = **M2.1**. Pour chaque trade suspect : trajectoire du prix à +1 min, +5 min, +15 min, +1 h, +6 h, +24 h, puis jusqu'à la résolution. Utiliser les trades individuels (voir Q9 dans `docs/pieges.md`). Entrée : contrat `trades_suspects` ; sortie : contrat `gains_copie`, à figer dans le brief de M2.1.
- `P2.2` [A FAIRE] = **M2.3**. Estimer le prix réellement obtenable par un copieur : profondeur du carnet / taille disponible, frais taker, glissement, délai de réaction.
- `P2.3` [A FAIRE] = **M2.4**. Identifier les copieurs existants (bots, baleines) qui suivent les trades suspects : délai moyen, volume. Reprendre la méthodologie ACDC.
- `P2.4` [A FAIRE] = **M2.5**. Conclusion go / no-go selon le critère validé (`docs/decisions.md`, « Go / no-go de la phase P2 »). Livrable : `reports/P2_copiabilite.md`.

### P3 — Extension et nouveaux signaux
- `P3.1` [A FAIRE] Étendre le pipeline à tout l'historique disponible.
- `P3.2` [A FAIRE] = **M3.4**. Nouveaux signaux : âge du wallet au moment du pari, délai création → premier pari, origine des fonds (exchange centralisé, bridge, mixer, autre wallet suspect), nombre de marchés tradés, catégorie du marché (risque élevé : décisions d'un individu ou petit groupe — militaire, exécutif, banque centrale ; risque faible : élections).
- `P3.3` [A FAIRE] = **M4.1**. Regroupement de wallets d'un même acteur (voir `docs/pieges.md`, Q3).
- `P3.4` [A FAIRE] = **M3.6**. Backtest de stratégies de copie sur l'historique (walk-forward, sans fuite d'information).

### P4 — Temps réel et paper trading
- `P4.1` [A FAIRE] = partie de **M4.3**. Flux temps réel (sources possibles : `docs/ressources.md`).
- `P4.2` [A FAIRE] Scoring en ligne d'un trade dès son apparition (latence cible à définir après P2).
- `P4.3` [A FAIRE] Paper trading avec modèle d'impact de son propre ordre ; journalisation de chaque décision.

### P5 — Trading réel (hors de France uniquement)
- `P5.1` [A FAIRE] Portefeuille dédié, fonds limités, Session Keys, `SecureClient` du SDK (règles sur les clés : `CLAUDE.md`).
- `P5.2` [A FAIRE] Vérification géographique avant chaque ordre (route : `docs/ressources.md`). Cas de la France : Q22 dans `docs/pieges.md`.
- `P5.3` [A FAIRE] Garde-fous : taille max par trade, perte max journalière, coupe-circuit manuel.
