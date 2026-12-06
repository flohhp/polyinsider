# ROADMAP.md — objectifs, phases et état des tâches

> Niveau 3 : à lire quand ta mission en a besoin, pas au démarrage. **Rédacteur : chef de projet uniquement** ; les agents rendent compte dans `missions/<ID>/rapport.md`.
> Dernière mise à jour : 2026-12-04 (par le chat claude.ai, chef de projet)
> Convention de statut : `[FAIT]` `[EN COURS]` `[A FAIRE]` `[ECHEC]` `[BLOQUE]` `[ABANDONNE]`
> Chaque tâche a un identifiant stable (ex. `P1.3`). Ne jamais renuméroter ; ajouter `P1.3b` si besoin.
> Ailleurs : historique → `journal/` ; pièges Q1–Q24 → `docs/pieges.md` ; stack, API, papiers → `docs/ressources.md` ; décisions → `docs/decisions.md` ; signaux Mitts & Ofir → `docs/signaux-mitts-ofir.md`.

---

## 1. Objectif et stratégie générale

**Question de recherche** : sur Polymarket, peut-on (a) identifier a posteriori des positions prises avec une information privilégiée (« informed trading »), (b) les détecter en temps réel, (c) les copier de façon rentable après prise en compte des frais, du glissement et de la concurrence des bots ?

**Unité d'analyse** : la paire (wallet, marché), pas le wallet seul (un initié est informé sur un événement, pas sur tous). Repris de Mitts & Ofir.

**Phases** :
- **P0** Outils et environnement.
- **P1** Reproduire la littérature (signaux Mitts & Ofir, filtre Orca d'ACDC) sur un petit échantillon de marchés connus.
- **P2** Mesurer la « copiabilité » : mouvement du prix après chaque trade suspect (minutes / heures). C'est le critère central du projet.
- **P3** Étendre à tout l'historique, chercher de nouveaux signaux (âge du wallet, origine des fonds, liens entre wallets).
- **P4** Détection en temps réel (WebSocket) + paper trading avec modèle d'impact de son propre ordre.
- **P5** Trading réel automatisé (hors de France uniquement, portefeuille dédié, Session Keys).

**Contraintes de stratégie** :
- L'utilisateur est uniquement **taker** (pas market maker, pas builder) → modéliser frais taker et rabais taker.
- Le signal est public (blockchain) : les bots et baleines le copient déjà (constat ACDC sur les marchés militaires / Iran). La rentabilité dépend de la vitesse et du prix restant après le premier mouvement.
- Objectif secondaire de l'utilisateur : apprendre à utiliser les outils d'IA (Claude Code, sous-agents) de façon démontrable sur un CV. Garder le projet propre, versionné, documenté.

---

---

## 2. Missions (identifiants M…, tableau blanc de l'architecture)

Le détail (rôle, modèle, importance, dépendances) est sur le tableau blanc, tenu par le chef de projet. Résumé :

| ID | Mission | Statut |
|---|---|---|
| M0.0 | Concevoir l'architecture multi-agents (P0.9) | En cours |
| M0.7 | Adopter le multi-agents : fusion dans `main` | Fait ✔ |
| M0.1 | Restructurer la mémoire (CLAUDE.md court, règles, propriété, hooks) | En cours (validée avec M0.1b) |
| M0.1b | Fiabiliser la mémoire : source unique, archives hors des niveaux 1–3, contrôle automatique des doublons, audit Opus, quiz de 30 questions à réponses cachées | En cours |
| M0.2 | Fiches de rôle `.claude/agents` (P0.6) | À faire |
| M0.3 | Contrats de données entre thèmes | À faire |
| M0.4 | Client API avec cache (P0.8) | À faire |
| M0.5 | Isoler l'échantillon de test de l'auditeur | À faire |
| M1.1 | Recenser les méthodes statistiques de détection dans tous les papiers (P1.1). Livrable : `reports/M1_1_methodes.md` | À faire |
| M1.1b | Chercher de nouveaux papiers | À faire |
| M1.1c | Choisir les méthodes à coder (utilisateur + chef de projet) | À faire |
| M1.2 | Finir Mitts & Ofir « notre choix », bug σ nul (P1.4) | En cours |
| M1.6 | Qualité des données : sens des trades (Q2), trous (Q8) | À faire |
| M1.7 | Score « temps réel » sans signaux utilisant le résultat (Q13) | À faire |
| M1.3 | Filtre Orca (P1.5) | À faire |
| M1.5 | Coder et tester les méthodes retenues | À faire |
| M1.4 | Cas connus et validation (P1.3, P1.6) | À faire |
| M2.1 → M2.5 | Copiabilité : gain naïf, durée, impact, délai, go / no-go (P2) | À faire |
| M3.x, M4.x | Amélioration des signaux, stratégies, temps réel (P3, P4) | À faire |
| M9.1, M9.2 | Feuilles de route ; suivi du budget de tokens | En cours / À faire |

---

## 3. Feuille de route détaillée (identifiants P…)

### P0 — Outils et environnement
- `P0.1` [FAIT] Choix des outils (voir `docs/ressources.md`). 2026-11-27.
- `P0.2` [FAIT] Python 3.12 + uv + projet `polymarket` (`src/` layout) + venv. 2026-11-27.
- `P0.3` [FAIT] Dépendances installées : `polymarket-client[quant]`, `duckdb`, `httpx`, `pandas`, `pyarrow`, `ipykernel` (dev).
- `P0.4` [FAIT] Accès aux API Polymarket vérifié via VPN US (routes `/v2/...` OK). Sans VPN depuis la France : bloqué.
- `P0.5` [FAIT] Arborescence créée : `data/raw/`, `data/processed/`, `notebooks/`, `src/polyinsider/`, `tests/`, `reports/` (fichiers `.gitkeep` pour que Git suive les dossiers vides). `data/` et `.env` ajoutés au `.gitignore`. 2026-11-30.
- `P0.6` [A FAIRE] = **M0.2** (redéfinie le 2026-12-04) : écrire les fiches de rôle `.claude/agents/` selon l'architecture multi-agents (rôles, modèles, outils, hook de zone), plus la routine et le hook de fin de session Git. *Ancienne version : deux sous-agents `codeur.md` (sonnet/medium) et `relecteur.md` (opus/high), voir le guide dans `Aide et explications/`.*
- `P0.7` [FAIT] Premier commit Git + dépôt GitHub privé `https://github.com/flohhp/polyinsider` (branche `main`). 2026-11-30.
- `P0.9` [EN COURS] **Passage au multi-agents.** 2026-12-04 : adopté comme nouvelle direction (M0.7, fusion dans `main`). En cours : conception de l'architecture (M0.0) et restructuration de la mémoire (M0.1). Historique détaillé de l'essai : `journal/2026-12.md`.
- `P0.8` [A FAIRE] Module `src/polyinsider/api.py` : client Data API v2 minimal avec cache disque, gestion `429`, pagination par curseur. Test : récupérer `/v2/status` et `/v2/biggest-winners`.

### P1 — Reproduire la littérature (court terme, priorité actuelle)
- `P1.1` [A FAIRE] = **M1.1** (reformulée le 2026-12-04) : **recenser, dans tous les papiers du dossier, les méthodes statistiques** qui permettent de signaler un trade potentiellement informé (pas seulement des seuils). Pour chaque méthode : statistique utilisée, unité étudiée (trade, portefeuille, paire), données nécessaires, validation faite par les auteurs, utilisable en temps réel ou non, page source (`papiers scientifiques/<fichier>.pdf p.X`). Livrable : `reports/M1_1_methodes.md`. Suites : M1.1b (nouveaux papiers), M1.1c (choix des méthodes à coder, utilisateur + chef de projet), M1.5 (codage).
- `P1.2` [A FAIRE] **Données**. Vérifier si le dataset Polymarket-v1 (`https://huggingface.co/datasets/TimeSeventeen/Polymarket-v1`) est téléchargeable, sa taille, son schéma, sa licence. Statut connu : existence confirmée (papier publié juin 2026). Si inexploitable → Data API v2 via VPN. **Commencer petit : 5 à 10 marchés** contenant les cas connus (P1.3).
  - Attention : Polymarket-v1 ne couvre que l'exchange CTF v1 jusqu'au 2026-04-28. Les marchés Protocol V2 et postérieurs nécessitent l'API ou un autre indexeur.
- `P1.3` [A FAIRE] **Constituer le jeu de cas connus (vérité terrain)**. Pour chacun : marché(s), `condition_id`, adresses complètes des wallets, dates, montants. Livrable : `data/processed/known_cases.csv` + sources.
  - Maduro (capture, 2–3 janvier 2026) : 3 wallets signalés par Lookonchain, dont un préfixé `0x31a5` (~34 k$ misés → ~410 k$ de gain) et un préfixé `0xa72D` (~5,8 k$ → ~75 k$). **Adresses complètes à retrouver.** Wallets créés et financés quelques jours avant.
  - Iran : frappes US de juin 2025 et frappes US–Israël de février 2026 (marchés militaires ; cas central du rapport ACDC, section « Case Study: US Strike on Iran »).
  - Axiom / enquête ZachXBT (février 2026) : ~8 wallets ayant gagné >1,2 M$, nombreux wallets n'ayant tradé que ce marché.
  - Optionnel : cas Gannon Van Dyke (militaire inculpé, raid Venezuela) — noter qu'ACDC indique qu'il n'est PAS un Orca (positions construites progressivement) → bon test de faux négatif.
- `P1.4` [EN COURS] **Implémenter les 5 signaux de Mitts & Ofir** dans `src/polyinsider/signals/mitts_ofir.py` (une fonction par étape + score composite), avec tests unitaires (`tests/test_mitts_ofir.py`, 25 tests OK + 1 xfail au 2026-12-02). Lancer : `uv run python -m polyinsider.signals.mitts_ofir`.
  - Détails (option `MODELE`, points incertains, résultats, bugs connus, écart reporté) : `docs/signaux-mitts-ofir.md`.
- `P1.5` [A FAIRE] **Implémenter le filtre Orca d'ACDC** dans `src/polyinsider/signals/orca.py`.
- `P1.6` [A FAIRE] **Validation** : les signaux de P1.4 et P1.5 retrouvent-ils les wallets Maduro, Iran, Axiom ? Livrable : `reports/P1_6_validation.md` (rang de chaque cas connu dans le score, faux positifs évidents, cas manqués et pourquoi). Critère de succès : les cas connus sont dans le top des paires suspectes de leur marché. Faire relire par le sous-agent `relecteur`.

### P2 — Mesurer la copiabilité (critère central)
- `P2.1` [A FAIRE] Pour chaque trade suspect : trajectoire du prix à +1 min, +5 min, +15 min, +1 h, +6 h, +24 h, puis jusqu'à la résolution. Utiliser les trades individuels (l'historique de prix agrégé est trop grossier avant juillet 2026).
- `P2.2` [A FAIRE] Estimer le prix réellement obtenable par un copieur : profondeur du carnet / taille disponible, frais taker, glissement, délai de réaction.
- `P2.3` [A FAIRE] Identifier les copieurs existants (bots, baleines) qui suivent les trades suspects : délai moyen, volume. Reprendre la méthodologie ACDC.
- `P2.4` [A FAIRE] = **M2.5**. Conclusion go / no-go. **Critère validé le 2026-12-04** (détail : `docs/decisions.md`) : stratégie de base à mise égale par opportunité, faux positifs inclus, rendement d'au moins 5 %, testé sur : rendement net par trade (frais, glissement, délai de réaction réaliste), rendement annualisé pondéré par la durée d'immobilisation, borne basse d'un intervalle de confiance bootstrap > 0, stabilité par période et catégorie et sans les 5 meilleurs trades, courbe gain = f(délai). Livrable : `reports/P2_copiabilite.md`.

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
- `P5.2` [A FAIRE] Vérification géographique avant chaque ordre (`GET https://polymarket.com/api/geoblock`). France = close-only.
- `P5.3` [A FAIRE] Garde-fous : taille max par trade, perte max journalière, coupe-circuit manuel.
