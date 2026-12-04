# ROADMAP.md — Source de vérité de l'avancement du projet

> Fichier destiné à Claude Code. Lis-le en entier au début de chaque session.
> Dernière mise à jour : 2026-12-04 (par le chat claude.ai)
> Convention de statut : `[FAIT]` `[EN COURS]` `[A FAIRE]` `[ECHEC]` `[BLOQUE]` `[ABANDONNE]`
> Chaque tâche a un identifiant stable (ex. `P1.3`). Ne jamais renuméroter ; ajouter `P1.3b` si besoin.

---

## 0. Règles pour Claude Code (à appliquer systématiquement)

1. **Mettre à jour ce fichier** à chaque fois qu'une tâche change de statut : modifier le statut, ajouter une ligne datée dans `## 6. Journal`, consigner les résultats chiffrés et les chemins des fichiers produits. Ne jamais supprimer l'historique d'une tâche `[ECHEC]` : écrire pourquoi elle a échoué.
1b. **Dans le même temps, mettre à jour la version humaine** `Aide et explications/Feuille de route — Trading Polymarket.md` : mêmes changements de statut (légende ✅ fait · 🔄 en cours · ⏳ à faire · ❌ échec · ⛔ bloqué), même entrée de journal, en français simple, sans jargon de code. Les deux fichiers doivent toujours raconter la même chose.
2. Ces fichiers sont aussi modifiés depuis le chat claude.ai (accès au dossier) et par l'utilisateur. **Relire le fichier avant de l'écrire**, ne jamais l'écraser à partir d'une version en mémoire.
2b. **Fin de session de travail** : mettre à jour les deux feuilles de route, puis proposer un commit Git avec un message clair (`P1.4: signaux Mitts & Ofir implémentés`). Le journal Git est l'historique partagé entre l'utilisateur, Claude Code et le chat claude.ai.
3. L'utilisateur ne code qu'en Python et apprend. Expliquer brièvement les choix techniques non évidents dans les réponses, pas dans le code.
4. **Reproduire avant d'innover** : ne pas inventer de nouveaux signaux tant que P1 n'est pas validée.
5. Toute affirmation sur un seuil ou une méthode issue d'un papier doit citer le fichier PDF et la page (`papiers scientifiques/<fichier>.pdf p.X`). Si le seuil n'est pas trouvé, écrire `SEUIL INCONNU` — ne jamais le deviner.
6. Aucun trading réel, aucune clé privée, aucun `SecureClient` avant la phase P4. Ne jamais lire, écrire ni commiter de clé privée ; les secrets vont dans `.env` (déjà ignoré par Git ? → vérifier `.gitignore`).
7. Les données brutes téléchargées vont dans `data/raw/` (ignoré par Git), les données nettoyées dans `data/processed/` au format Parquet. Ne jamais modifier `data/raw/`.
8. Lancer le code avec `uv run ...`. Ajouter les dépendances avec `uv add ...`, jamais `pip install`.
9. Accès réseau à Polymarket : depuis la France, `*.polymarket.com` est bloqué (antivirus Bitdefender / blocage ANJ). L'utilisateur doit activer un VPN US. Si une requête échoue (timeout, erreur TLS, page de blocage), **demander à l'utilisateur de vérifier son VPN** avant de déboguer le code.
10. Mettre en cache sur disque chaque réponse d'API (idempotence, limites de débit : Data API ≈ 1 000 req/10 s, `/v2/trades` ≈ 200 req/10 s ; gérer `429` + `Retry-After`).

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
- `Futures questions.docx` — notes de l'utilisateur (wash trading, comptes multiples). Intégrées en section 5.
- `Aide et explications/` — PDF pour l'humain (choix d'implémentation, guide sous-agents). Ne pas modifier.

---

## 4. Feuille de route détaillée

### P0 — Outils et environnement
- `P0.1` [FAIT] Choix des outils (voir section 2). 2026-11-27.
- `P0.2` [FAIT] Python 3.12 + uv + projet `polymarket` (`src/` layout) + venv. 2026-11-27.
- `P0.3` [FAIT] Dépendances installées : `polymarket-client[quant]`, `duckdb`, `httpx`, `pandas`, `pyarrow`, `ipykernel` (dev).
- `P0.4` [FAIT] Accès aux API Polymarket vérifié via VPN US (routes `/v2/...` OK). Sans VPN depuis la France : bloqué.
- `P0.5` [FAIT] Arborescence créée : `data/raw/`, `data/processed/`, `notebooks/`, `src/polyinsider/`, `tests/`, `reports/` (fichiers `.gitkeep` pour que Git suive les dossiers vides). `data/` et `.env` ajoutés au `.gitignore`. 2026-11-30.
- `P0.6` [A FAIRE] Créer les sous-agents `.claude/agents/codeur.md` (sonnet/medium) et `.claude/agents/relecteur.md` (opus/high). Voir le guide dans `Aide et explications/`.
- `P0.7` [FAIT] Premier commit Git + dépôt GitHub privé `https://github.com/flohhp/polyinsider` (branche `main`). 2026-11-30. + dépôt GitHub (privé).
- `P0.9` [EN COURS] **Essai multi-agents (agent teams Claude Code)**, démarré 2026-12-02. Réversible.
  - Sauvegardes de l'état d'avant : tag Git `avant-multi-agents` (= commit `381b450`, poussé sur GitHub le 2026-12-02) + zip `_sauvegardes/polyinsider_avant-multi-agents_2026-12-02.zip` (code, tests, config, CLAUDE.md, les deux feuilles de route ; ni `.venv` ni `data/`). `_sauvegardes/` est ignoré par Git et interdit en lecture/écriture aux agents.
  - Tout l'essai se fait sur la branche `essai-multi-agents` (créée et poussée sur GitHub le 2026-12-02, commit de config `5f39fdf`). `main` reste l'état d'avant. Abandon = `git switch main` (le réglage disparaît avec la branche). Adoption = fusion dans `main`.
  - `.claude/settings.json` (projet) : `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` ; coéquipiers et sous-agents en Sonnet par défaut (`CLAUDE_CODE_SUBAGENT_MODEL=sonnet`, abonnement Pro) ; autorisés sans demande : `uv run pytest`, `git status/diff/log` ; `git push` soumis à l'accord de l'utilisateur à chaque fois (`permissions.ask`, depuis le 2026-12-04 ; auparavant interdit) ; interdits : lire/écrire `.env`, écrire dans `data/raw/`, `_sauvegardes/`. Les calculs longs (`uv run python ...`) restent soumis à validation.
  - Les équipes d'agents se lancent avec le CLI `claude` dans le terminal intégré de VS Code (installation autonome nécessaire : l'extension n'ajoute pas `claude` au PATH). Mode d'affichage par défaut (in-process).
  - 2026-12-02 : premier test en lecture seule fait (voir journal). Pistes pour réduire la consommation : chef d'équipe en Sonnet, sous-agents plutôt qu'équipe pour une simple relecture, `ROADMAP.md` (≈ 9 k tokens, importé par `@ROADMAP.md` dans CLAUDE.md donc chargé par chaque agent) à alléger, `/clear` entre deux tâches.
  - **Bilan partiel (2026-12-02, décision de l'utilisateur)** : mode de travail par défaut = une session Claude Code dans le panneau VS Code (comme avant) + sous-agents pour relire le code et proposer des modifications ; Sonnet pour les tâches courantes, Opus pour l'architecture et la logique complexe. Équipes d'agents réservées aux problèmes à hypothèses concurrentes (terminal). Le test de relecture du 2026-12-02 visait la reproduction exacte de l'article, jugée peu utile : l'objectif de P1.4 est des signaux corrects, pas un chiffre identique à l'article.
  - Reste à tester : une organisation multi-agents **autonome** (file de tâches, vérification automatique, peu d'interventions de l'utilisateur). Puis préparation du projet, rôles (lié à `P0.6`), bilan final.
  - 2026-12-03 : **architecture multi-agents en cours de conception** sur un tableau blanc partagé (utilisateur + chat) : https://claude.ai/artifact/T5e7c6gnz5LDs3MtfX2SSn. Contenu proposé, NON VALIDÉ par l'utilisateur : 3 thèmes (signaux / copiabilité / stratégie) + socle commun (données, relecteur, auditeur de backtest indépendant, archiviste Haiku) ; missions M0.x à M4.x ordonnées par vagues (V0 socle et mémoire → V1 signaux de base → V2 copiabilité go/no-go → V3 amélioration → V4 plus tard) ; 8 règles de mémoire (couches de contexte, un fichier = un rédacteur appliqué par hook, mémoire commune écrite par le chef de projet seul, source + statut des faits, contrats de données entre thèmes avec hash, brief de mission type, mémoire par rôle, consolidation hebdo). Ne rien implémenter avant validation.
- `P0.8` [A FAIRE] Module `src/polyinsider/api.py` : client Data API v2 minimal avec cache disque, gestion `429`, pagination par curseur. Test : récupérer `/v2/status` et `/v2/biggest-winners`.

### P1 — Reproduire la littérature (court terme, priorité actuelle)
- `P1.1` [A FAIRE] **Lecture ciblée** de Mitts & Ofir et du rapport ACDC complets pour extraire les seuils exacts. Livrable : `reports/P1_1_seuils.md` avec, pour chaque signal / critère : définition, formule, seuil, pondération, page source. Responsable : utilisateur + Claude (extraction depuis les PDF). Durée visée : 1–2 jours.
- `P1.2` [A FAIRE] **Données**. Vérifier si le dataset Polymarket-v1 (`https://huggingface.co/datasets/TimeSeventeen/Polymarket-v1`) est téléchargeable, sa taille, son schéma, sa licence. Statut connu : existence confirmée (papier publié juin 2026). Si inexploitable → Data API v2 via VPN. **Commencer petit : 5 à 10 marchés** contenant les cas connus (P1.3).
  - Attention : Polymarket-v1 ne couvre que l'exchange CTF v1 jusqu'au 2026-04-28. Les marchés Protocol V2 et postérieurs nécessitent l'API ou un autre indexeur.
- `P1.3` [A FAIRE] **Constituer le jeu de cas connus (vérité terrain)**. Pour chacun : marché(s), `condition_id`, adresses complètes des wallets, dates, montants. Livrable : `data/processed/known_cases.csv` + sources.
  - Maduro (capture, 2–3 janvier 2026) : 3 wallets signalés par Lookonchain, dont un préfixé `0x31a5` (~34 k$ misés → ~410 k$ de gain) et un préfixé `0xa72D` (~5,8 k$ → ~75 k$). **Adresses complètes à retrouver.** Wallets créés et financés quelques jours avant.
  - Iran : frappes US de juin 2025 et frappes US–Israël de février 2026 (marchés militaires ; cas central du rapport ACDC, section « Case Study: US Strike on Iran »).
  - Axiom / enquête ZachXBT (février 2026) : ~8 wallets ayant gagné >1,2 M$, nombreux wallets n'ayant tradé que ce marché.
  - Optionnel : cas Gannon Van Dyke (militaire inculpé, raid Venezuela) — noter qu'ACDC indique qu'il n'est PAS un Orca (positions construites progressivement) → bon test de faux négatif.
- `P1.4` [EN COURS] **Implémenter les 5 signaux de Mitts & Ofir** dans `src/polyinsider/signals/mitts_ofir.py` (une fonction par étape + score composite), avec tests unitaires (`tests/test_mitts_ofir.py`, 25 tests OK + 1 xfail au 2026-12-02). Lancer : `uv run python -m polyinsider.signals.mitts_ofir`.
  - 2026-11-30 : première version (pipeline DuckDB : aggregate fill filter → volume marché ≥ 10 000 $ → ≥ 3 acheteurs → achat ≥ 500 $ → z_bet_cross > 2 ou z_bet_within > 2 → score). Définitions : `papiers scientifiques/From Iran to Taylor Swift ...pdf` p.60-66 (numérotation imprimée). Testé sur un échantillon d'une journée (21/02/2026) ; **pas encore lancé sur les 51,5 Go de `users.parquet`**. Points incertains : échelle des termes late/dir dans la formule de la note 355, définition exacte de directional_score, population de référence des z-scores, z_bet_within (moyenne incluant ou non le marché courant), z négatifs ramenés à 0 ou non (le score min publié = 40,0 = 20 × 2 le suggère). Exécution complète faite le 2026-11-30 (39 min) → `data/processed/mo_paires_suspectes.parquet`. **Découverte : l'unité de l'article est (wallet, marché, token d'issue), pas (wallet, marché)** — vérifié au dollar près sur le top 6 de la Table 2 (p.67). 
  - **Option `MODELE`** (2026-11-30), encadré « CHOIX DU MODÈLE » en haut de `mitts_ofir.py`, ou `--modele` en ligne de commande. `"notre_choix"` (défaut) : paire = (wallet, marché), OUI et NON additionnés, z négatifs conservés. `"article"` : paire = (wallet, marché, token), z négatifs ramenés à 0 dans le score. **Le modèle "article" sert UNIQUEMENT à vérifier que le code reproduit l'article ; on reviendra à "notre_choix" pour la suite du projet** (un wallet qui achète OUI et NON y apparaît comme deux paris directionnels, et l'écrêtage remonte les gros perdants). Les deux modèles seront aussi comparés sur les cas connus en P1.6. Résultats : `data/processed/mo_paires_suspectes_<modele>.parquet` (le calcul complet du 2026-11-30 = `_notre_choix`). 12 tests OK.
  - Modèle "article" exécuté le 2026-11-30 (43 min) → `data/processed/mo_paires_suspectes_article.parquet`. Tout est reproduit **sauf `z_profit_cross`** (voir journal). Reste : (a) [REPORTÉ 2026-12-04, décision utilisateur : la justesse des signaux prime sur la reproduction exacte de l'article] trouver la population de référence de `z_profit_cross` dans l'article (piste : écart-type calculé sur les paires signalées seulement), (b) expliquer l'écart de profit du n°8 de la Table 2 (`0x6c4854affe…` : article +588 671 $, nous −16 119 $ → résolution du marché ?), (c) revenir au modèle "notre_choix" pour la suite.
- `P1.5` [A FAIRE] **Implémenter le filtre Orca d'ACDC** dans `src/polyinsider/signals/orca.py`.
- `P1.6` [A FAIRE] **Validation** : les signaux de P1.4 et P1.5 retrouvent-ils les wallets Maduro, Iran, Axiom ? Livrable : `reports/P1_6_validation.md` (rang de chaque cas connu dans le score, faux positifs évidents, cas manqués et pourquoi). Critère de succès : les cas connus sont dans le top des paires suspectes de leur marché. Faire relire par le sous-agent `relecteur`.

### P2 — Mesurer la copiabilité (critère central)
- `P2.1` [A FAIRE] Pour chaque trade suspect : trajectoire du prix à +1 min, +5 min, +15 min, +1 h, +6 h, +24 h, puis jusqu'à la résolution. Utiliser les trades individuels (l'historique de prix agrégé est trop grossier avant juillet 2026).
- `P2.2` [A FAIRE] Estimer le prix réellement obtenable par un copieur : profondeur du carnet / taille disponible, frais taker, glissement, délai de réaction.
- `P2.3` [A FAIRE] Identifier les copieurs existants (bots, baleines) qui suivent les trades suspects : délai moyen, volume. Reprendre la méthodologie ACDC.
- `P2.4` [A FAIRE] Conclusion go / no-go : existe-t-il un délai de réaction réaliste pour lequel l'espérance de gain reste positive ? Livrable : `reports/P2_copiabilite.md`.

### P3 — Extension et nouveaux signaux
- `P3.1` [A FAIRE] Étendre le pipeline à tout l'historique disponible.
- `P3.2` [A FAIRE] Nouveaux signaux : âge du wallet au moment du pari, délai création → premier pari, origine des fonds (exchange centralisé, bridge, mixer, autre wallet suspect), nombre de marchés tradés, catégorie du marché (risque élevé : décisions d'un individu ou petit groupe — militaire, exécutif, banque centrale ; risque faible : élections).
- `P3.3` [A FAIRE] Regroupement de wallets d'un même acteur (voir section 5, Q3).
- `P3.4` [A FAIRE] Backtest de stratégies de copie sur l'historique (walk-forward, sans fuite d'information).

### P4 — Temps réel et paper trading
- `P4.1` [A FAIRE] Flux temps réel (`AsyncPublicClient.subscribe()`, WebSocket marché, RTDS / PolyBolt pour l'activité).
- `P4.2` [A FAIRE] Scoring en ligne d'un trade dès son apparition (latence cible à définir après P2).
- `P4.3` [A FAIRE] Paper trading avec modèle d'impact de son propre ordre ; journalisation de chaque décision.

### P5 — Trading réel (hors de France uniquement)
- `P5.1` [A FAIRE] Portefeuille dédié, fonds limités, clé dans `.env`, Session Keys. `SecureClient` du SDK.
- `P5.2` [A FAIRE] Vérification géographique avant chaque ordre (`GET https://polymarket.com/api/geoblock`). France = close-only.
- `P5.3` [A FAIRE] Garde-fous : taille max par trade, perte max journalière, coupe-circuit manuel.

---

## 5. Questions et pièges à surveiller

Format : `Qn` [OUVERTE | TRAITEE | NON APPLICABLE] — description — phase concernée — piste.

### Données et mécanique on-chain
- `Q1` [TRAITEE] **Agrégation des fills (aggregate fill filter)** — P1. Un seul ordre taker peut être exécuté contre plusieurs makers et générer plusieurs événements `OrderFilled` dans la même transaction (plus un `OrdersMatched`). Compter chaque fill comme un trade séparé fausse la taille des paris, le nombre de trades et le timing, et peut compter deux fois le volume (côté maker et côté taker). Piste : agréger par (tx hash, taker, token), utiliser `OrdersMatched` comme référence côté taker, et vérifier la méthode utilisée par chaque papier. → 2026-11-30 : dans `users.parquet` (wilsonwangwang/Polymarket_data_fixed), les lignes `role='taker'` SONT les aggregate fills (1 par transaction, quantité = somme des fills makers dans 99,9 % des cas, prix = moyenne pondérée). Mitts & Ofir (p.61, notes 350-352) ne gardent que celles-ci : les fills makers sont exclus.
- `Q2` [OUVERTE] **Sens du trade mal classé** — P1. Le papier Polymarket-v1 montre que la classification acheteur / vendeur et maker / taker est souvent erronée, ce qui biaise les mesures d'informed trading. Lire sa méthode de correction avant d'utiliser le dataset.
- `Q3` [OUVERTE] **Un acteur, plusieurs adresses** — P3 (noté par l'utilisateur). Les initiés peuvent répartir leurs paris sur plusieurs wallets (ex. les 3 wallets Maduro). Il faudra relier les adresses : même source de financement, transferts entre elles, retraits vers la même adresse, timing quasi simultané, mêmes marchés. Conséquence : l'analyse par wallet seul sous-estime la taille réelle et la concentration.
- `Q4` [OUVERTE] **Wallet proxy vs EOA** — P1. Sur Polymarket, l'utilisateur trade via un proxy wallet / deposit wallet distinct de son adresse de signature (EOA). Bien distinguer les deux pour l'âge du wallet et l'origine des fonds.
- `Q5` [OUVERTE] **Marchés neg-risk et conversions** — P1. Dans un événement à plusieurs issues, acheter NON sur une issue équivaut à acheter OUI sur les autres ; les conversions, splits et merges créent des positions sans trade sur le carnet. Ne pas les confondre avec des achats directionnels.
- `Q6` [OUVERTE] **Deux systèmes de positions (CTF v1 / Protocol V2)** — P1/P3. Utiliser le champ `version` de Gamma ; Polymarket-v1 s'arrête au 2026-04-28 (v1 uniquement). Migration des positions v1 → v2 à suivre (`PositionMigrated`, etc.).
- `Q7` [OUVERTE] **Unités** — P1. Prix entre 0 et 1 ; USDC à 6 décimales on-chain ; horodatages en UTC ; prix en `Decimal` dans le SDK.
- `Q8` [OUVERTE] **Trous et retards dans les données** — toutes phases. Des datasets communautaires (ex. HuggingFace SII-WANGZJ) ont des trous de plusieurs heures à plusieurs jours dans `OrderFilled`. Contrôler la continuité temporelle de toute source ; recouper avec Dune sur un échantillon. Data API : vérifier `/v2/status` (fraîcheur).
- `Q9` [OUVERTE] **Historique de prix grossier** — P2. `/v2/prices-history` : 1 min garanti sur 7 jours seulement ; avant juillet 2026, seulement des points à 3 h / 12 h. Reconstruire le prix à partir des trades.
- `Q10` [OUVERTE] **Ordres non visibles** — P4. Le carnet CLOB est hors chaîne : on ne voit on-chain que les ordres exécutés, pas les ordres posés ou annulés. Le temps réel du carnet passe par le WebSocket.

### Méthodologie statistique
- `Q11` [OUVERTE] **Chance vs information** — P1/P3. Sur des milliers de wallets, beaucoup gagnent des longshots par hasard. Il faut une base de comparaison (taux de réussite longshot global ≈ 14 % selon ACDC) et une correction pour tests multiples.
- `Q12` [OUVERTE] **Horodatage de l'information publique** — P1/P2. Le signal « timing » doit se mesurer par rapport au moment où l'information devient publique, pas à la résolution du marché (qui peut venir bien plus tard). Voir ForeSightFlow pour l'horodatage d'événement.
- `Q13` [OUVERTE] **Biais d'anticipation (look-ahead)** — P3/P4. Le score « rentabilité » utilise l'issue du marché : interdit en temps réel. Séparer strictement les signaux disponibles au moment du trade de ceux disponibles après.
- `Q14` [OUVERTE] **Wash trading** — P1/P3 (noté par l'utilisateur). Achats et ventes du même actif (souvent entre wallets liés) pour créer du faux volume. Peut gonfler les signaux de taille. Piste : détecter les allers-retours rapides et les contreparties récurrentes.
- `Q15` [OUVERTE] **Biais de sélection des cas connus** — P1. Les cas Maduro / Iran / Axiom sont célèbres car spectaculaires. Un filtre calibré uniquement sur eux risque de rater les initiés discrets (ex. positions construites progressivement, cas Van Dyke).
- `Q16` [OUVERTE] **Hétérogénéité des catégories** — P3. Politique, sport, crypto, culture ont des mécanismes d'information différents ; un score unique pour toute la plateforme peut être trompeur. Envisager des seuils par catégorie.
- `Q17` [OUVERTE] **Market makers et arbitrageurs** — P1. Gros volumes et bonnes performances sans information privilégiée. Les exclure ou les identifier (beaucoup de marchés, positions des deux côtés).

### Stratégie de copie et exécution
- `Q18` [OUVERTE] **Concurrence des bots** — P2/P4. Les trades suspects sont déjà copiés par des bots et baleines (ACDC). Mesurer le prix restant après leur passage.
- `Q19` [OUVERTE] **Liquidité et impact** — P2/P4. Marchés de niche peu profonds : l'ordre du copieur déplace le prix. Modéliser l'impact.
- `Q20` [OUVERTE] **Frais** — P2. Frais taker et rabais taker ; frais de gaz pris en charge ou non par le relayer.
- `Q21` [OUVERTE] **Risque de résolution** — P2/P5. Litiges et résolutions contestées (oracle UMA), délais de résolution, capital immobilisé.

### Opérationnel, juridique, sécurité
- `Q22` [OUVERTE] **Accès depuis la France** — toutes phases. Blocage Bitdefender / ANJ ; VPN US nécessaire pour les API. France en close-only pour le trading.
- `Q23` [OUVERTE] **Cadre légal** — P5. Copier des trades publics est légal selon ACDC ; le trading sur information privilégiée ne l'est pas. Le statut juridique du trading sur Polymarket dépend du pays de résidence ; à vérifier avant P5.
- `Q24` [OUVERTE] **Sécurité des clés** — P5. Jamais de clé privée dans le code, les logs ou Git.

---

## 6. Journal (ajouter en haut, format `AAAA-MM-JJ — [ID] — fait / résultat`)

- 2026-12-04 — M0.7 — [FAIT, à valider par l'utilisateur] Multi-agents adopté : `essai-multi-agents` fusionnée dans `main` (commit de fusion `3d9fa4d`, sans conflit), après 3 commits des fichiers non enregistrés (`0566c63` settings push sur accord, `da4b567` 14 tests P1.4 + rapport de mutation — jamais commités depuis le 2 déc. —, `a03f1bb` feuilles de route + brief). Tests : 25 passed + 1 xfailed. `main` poussée (`381b450..3d9fa4d`) ; branche d'essai supprimée en local et sur GitHub ; tag `avant-multi-agents` conservé. Commit `M0.7: rapport` pas encore poussé. Rapport : `missions/M0.7/rapport.md`. M0.1 : tableau de correspondance proposé (`missions/M0.1/correspondance.md`), suivi dans `missions/M0.1/suivi.md`.

- 2026-12-04 — M0.7 / M0.1 — **Décision utilisateur : le multi-agents n'est plus un essai, c'est la nouvelle direction du projet.** M0.7 devient « adopter le multi-agents : fusionner `essai-multi-agents` dans `main` » et passe avant M0.1 ; `main` redevient l'unique référence (sauvegardes conservées : tag `avant-multi-agents` + zip). Brief écrit par le chef de projet : `missions/M0.7/brief.md`, à exécuter par le coordinateur Claude Code. M0.1 [EN COURS] (étape 1/6) : plan validé ; `ROADMAP.md` sera allégée (sans journal ni règles, déplacés dans `journal/`, `docs/`, skills) et ne sera plus importée dans CLAUDE.md.

- 2026-12-04 — P0.9 / P1.4 — Cinq nouvelles missions validées (tableau blanc, statut À faire) : **M0.5** isoler l'échantillon de test réservé à l'auditeur avant toute optimisation (critique) ; **M0.7** bilan de l'essai multi-agents et fusion de `essai-multi-agents` dans `main` ; **M1.6** qualité des données, sens des trades mal classé (Q2) et trous (Q8) (critique, M1.4 en dépend) ; **M1.7** score « temps réel » sans les signaux qui utilisent le résultat du marché (Q13) (critique, M2.1 en dépend) ; **M9.2** suivi du budget de tokens par mission. Report validé : écart `z_profit_cross` du mode « article » (P1.4 point a).

- 2026-12-04 — P0.9 — **Décisions de pilotage validées** : (1) chef de projet = le chat du projet claude.ai (plans, briefs, mémoire commune, décisions avec l'utilisateur ; ne peut ni lancer d'agents ni exécuter de code) ; **coordinateur Claude Code** (session principale VS Code, Sonnet) = lance les agents selon les briefs, fusionne si tests OK, rend compte par un fichier de compte rendu relu par le chef de projet. (2) Budget hebdo : objectif 100 % du quota consommé ; semaine type 70 % agents / 30 % utilisateur + chat (même quota que Claude Code). (3) Vérification : jamais par l'auteur ; code = relecteur puis utilisateur ; résultats chiffrés (gains, backtests) = auditeur puis utilisateur ; méthodes et décisions = chef de projet avec l'utilisateur. (4) Garder ou revendre une copie : décidé plus tard au thème 3 (selon cash restant et nouvelles opportunités). (5) Go / no-go P2 : stratégie de base à mise égale par opportunité, faux positifs inclus, seuil de rendement 5 % ; à tester sur : rendement moyen net par trade (frais, glissement, délai réaliste), rendement annualisé pondéré par la durée d'immobilisation, borne basse d'un IC bootstrap > 0, stabilité par période et catégorie et sans les 5 meilleurs trades, courbe gain = f(délai). (6) Bibliographie : recherche web par le rôle 1a dans Claude Code, et par le chat.

- 2026-12-04 — P0.9 — `git push` passé de « interdit » à « demander à chaque fois » dans `.claude/settings.json` (modifié par l'utilisateur) : le chef de projet ou Claude Code propose le push, l'utilisateur l'accepte. Règle 9 « Git : qui fait quoi » ajoutée au tableau blanc : une branche par mission (worktree si plusieurs agents codent en parallèle), petits commits préfixés par l'ID de mission ; fusion dans `main` par le chef de projet si tests OK + accord du relecteur (validation de l'utilisateur si mission critique) ; push proposé par un agent, accepté par l'utilisateur ; données hors de Git, tracées par hash ; tag à chaque jalon. Aussi sur le tableau : M1.1 reformulée (méthodes statistiques de détection, tous les papiers), ajout de M1.1b (nouveaux papiers), M1.1c (choix des méthodes : utilisateur + chef de projet), M1.5 (coder et tester les méthodes retenues).

- 2026-12-03 — P0.9 / P0.6 — Début de la conception de l'architecture multi-agents (rôles, modèles, ordre des missions, règles de mémoire) sur un tableau blanc partagé : https://claude.ai/artifact/T5e7c6gnz5LDs3MtfX2SSn. Proposition du chat, en discussion avec l'utilisateur ; questions ouvertes sur le tableau. Constat : `@ROADMAP.md` dans CLAUDE.md charge ≈ 9 k tokens dans chaque agent et sous-agent → à restructurer (mission M0.1).

- 2026-12-02 — P0.9 — Bilan partiel de l'essai : retour au travail dans le panneau VS Code avec sous-agents relecteurs, Sonnet par défaut, Opus pour le complexe. Reste à tester une organisation multi-agents autonome.

- 2026-12-02 — P1.4 — **Tests manquants ajoutés** (`tests/test_mitts_ofir.py`, `mitts_ofir.py` non modifié) : 25 passed + 1 xfail (12 → 26 tests, 4,5 s). Ajoutés : (1) résolution — NON gagnant, 0,5/0,5, 0,0005/0,9995, marché non fermé ; (2) filtre z — vraie paire à z > 2 (6 acheteurs), z brut gardé dans le fichier mais écrêté dans le score en "article" seulement, inégalité stricte, écart-type nul ; (3) seuils exacts — volume 10 000 / 9 999,99 $, acheteurs comptés avant le filtre 500 $ et vendeurs non comptés, achat 500 / 499,99 $, fenêtre 48 h à la seconde, bornes de période. Vérification par un sous-agent relecteur (test de mutation sur une copie du code) : 16 mutations, toutes détectées sauf une équivalente (filtre sur z écrêté = même résultat si seuil ≥ 0). **Bug trouvé (non corrigé, choix à faire)** : si l'écart-type du marché est nul, `z_bet_cross` est vide et n'est pas remplacé par 0 dans le score (contrairement à `z_profit_cross`) → une paire retenue via `z_bet_within > 2` a un score vide (`mitts_ofir.py:351`). Test `test_ecart_type_nul_score_defini` marqué xfail strict : il passera au rouge dès la correction, il faudra alors retirer le marqueur.

- 2026-12-02 — P0.9 / P1.4 — **Premier test d'équipe** (CLI 2.1.334, chef Opus + 2 coéquipiers Sonnet `relecteur-code` et `relecteur-tests`, lecture seule, ~25 min). Aucun fichier modifié ; 12 tests OK (6,3 s). Coût estimé 0,99 $ (Opus chef 0,56 $, Sonnet 0,44 $) ; 12 % de la fenêtre de 5 h et 10 % de la semaine **en comptant aussi le chat claude.ai** (même quota). Raté de coordination : le premier message de relecteur-tests est parti avant d'avoir reçu celui de relecteur-code. Constats utiles pour P1.4 (à vérifier, non corrigés) : (a) un marché n'est « résolu » que s'il est fermé avec des prix finaux exactement 0/1 (`mitts_ofir.py:196-198`), sinon profit vide et z_profit = 0 → **piste pour l'écart du n°8 de la Table 2** ; (b) filtre z > 2 appliqué avant l'écrêtage (`:357`) et z vides (σ = 0) éliminés sans avertissement (`:318-322`) ; (c) volume 10 000 $ = volume d'achat par issue (`:257-261`) ; fenêtre « tardive » = 48 h avant le dernier trade du marché, pas avant l'annonce (`:219-228`) — cf. Q12 ; (d) nombre d'acheteurs compté avant le filtre 500 $ ; (e) `mo_fills_agreges.parquet` jamais recalculé si la période ou la source change (`:148`) ; (f) résumé final (`:366-393`) lit `answer1`/`answer2`, absentes des données de test. Tests manquants par priorité : résolution (NON gagnant, 0,5/0,5, marché non fermé) ; filtre z (σ nul, ordre filtre → écrêtage avec le vrai seuil) ; seuils à leur valeur exacte. Les tests du score refont la formule du code : une mauvaise lecture de la note 355 passerait inaperçue.

- 2026-12-02 — P0.9 — Tag `avant-multi-agents` poussé sur GitHub ; branche `essai-multi-agents` créée ; config rangée dans `.claude/settings.json` et commitée (`5f39fdf`, 4 fichiers) ; branche poussée. Reste : installer le CLI `claude`, premier test d'équipe en lecture seule. Avertissements Git « LF will be replaced by CRLF » sans conséquence (fins de ligne Windows).

- 2026-12-02 — P0.9 — Début de l'essai multi-agents. Zip de sauvegarde créé dans `_sauvegardes/` (+ `_sauvegardes/` ajouté au `.gitignore`), réglages préparés dans `settings_multi-agents.json` à la racine (le chat ne peut pas écrire dans `.claude/`). À faire par l'utilisateur : le déplacer en `.claude/settings.json`, tag `avant-multi-agents` + push du tag, branche `essai-multi-agents`, commit de la config sur cette branche, installation du CLI `claude`, premier test en lecture seule. Préparation du projet et rôles : plus tard.

- 2026-11-30 — P1.4 — Exécution complète en modèle "article" (43 min ; étape 3 = 31 min, étape 4 = 11 min). Résultats [article, p.62-67] : 223 229 paires [210 718], 98 242 marchés-tokens [93 050], 52 295 wallets [49 775], 95,8 % résolues [93,8 %], z_bet_cross moy. **2,29 [2,29]**, σ **2,33 [2,33]**, max 143,0 [142,7] ; score min 42,6 [40,0], médian 119,3 [105,3], moy. 146,0 [120,3], p99 522,9 [368,5], max 6 797,7 [3 987,4]. Comparaison ligne à ligne avec la Table 2 (p.67), top 8 : achat et z_bet_cross identiques (écart ≤ 0,3 sur z), profit identique au dollar pour 7/8. Pour les 2 paris perdants (z_profit écrêté à 0), score identique : 2 609,0 [2 606,4] et 2 118,2 [2 118,4] → **z_bet_within, late_buy_fraction, directional_score, écrêtage et échelle « coherente » de la formule validés**. Seul écart : **z_profit_cross**, 8 à 75 fois plus petit dans l'article (n°1 : 13,1 implicite contre 106,5 chez nous ; σ implicite du profit sur le marché Trump-OUI ≈ 625 k$ contre ≈ 76 k$ chez nous). Hypothèse testée : σ calculé sur les seules paires signalées (z > 2) → z = 15,7 / 7,7 / 6,8 / 9,8 pour les n°1, 3, 2, 7 (article : 13,1 / 6,4 / 6,9 / 8,1), mais 7,45 contre 0,55 pour « Trump inaugurated » → piste plausible mais pas exacte, code non modifié.

- 2026-11-30 — P1.4 — Ajout de l'option `MODELE` ("notre_choix" par défaut / "article" pour vérification uniquement). 3 tests ajoutés (12 au total). Exécution du modèle "article" reportée à la demande de l'utilisateur.

- 2026-11-30 — P1.4 — Exécution complète (fév. 2024 → fév. 2026), 39 min : étape 1 = 3 min 21 s, étape 3 = 27 min (20 Go débordés sur disque), étape 4 = 7 min. Résultats (article entre crochets, p.62-67) : 226 907 paires [210 718], 87 275 marchés [93 050], 52 644 wallets [49 775], 95,9 % résolues [93,8 %], z_bet_cross moy. 2,33 [2,29], σ 2,41 [2,33], max 127,7 [142,7] ; score médian 105,7 [105,3], moy. 123,8 [120,3], p99 479,6 [368,5], min −3 695,9 [40,0], max 6 321,8 [3 987,4]. Le n°1 de l'article (0xd235973291…, Trump 2024) est aussi notre n°1 avec exactement le même achat (13 278 467 $) et le même profit (8 136 041 $) → aggregate fill filter et calcul du profit validés. Les n°2, 3, 4 et 6 de l'article correspondent exactement à nos chiffres **séparés par token d'issue** (OUI / NON) : l'article traite chaque token comme un « marché ». Le score min négatif confirme aussi que l'article ramène probablement les z négatifs à 0.

- 2026-11-30 — P0.7 — Dépôt GitHub privé créé (`flohhp/polyinsider`), branche renommée `master` → `main`. `gh` installé (winget). Estimation du calcul complet P1.4 sur le ThinkPad (i5-6200U, 8 Go, SSD) : étape 1 ≈ 6–10 min (1,9 M lignes/s mesurées), étape 3 ≈ 10–60 min (débordement disque probable) → 20 min à 1 h 15 au total ; ~270 M aggregate fills (28,9 % des lignes). Calcul complet pas encore lancé (choix de l'utilisateur).

- 2026-11-30 — P1.4 / P0.7 — Code déplacé dans `src/polyinsider/signals/mitts_ofir.py` (le fichier `from iran to taylor recode` n'existe plus). Paquet renommé `polymarket` → `polyinsider` (conflit avec le paquet `polymarket` du SDK `polymarket-client`, qui masquait le nôtre). `pytest` ajouté en dépendance dev ; 9 tests sur un mini-jeu de données calculé à la main. Premier commit Git.

- 2026-11-30 — P1.4 — Script `from iran to taylor recode` : 5 signaux de Mitts & Ofir + score composite (poids 25/20/30/15/10), filtres de l'article. Testé sur 1 jour de données : 145 paires retenues, score médian 117,7 (article : 105,3). Schéma réel de `users.parquet` ≠ fiche HuggingFace : colonnes `address`, `role`, `direction` (BUY/SELL), `nonusdc_side` (token1/token2), `token_amount` toujours positif ; 933 M lignes, 51,5 Go. Q1 traitée (aggregate fills = `role='taker'`).

- 2026-11-30 — P0.5 — Arborescence créée, `.gitignore` complété (`data/`, `.env`). Données : `data/raw/markets.parquet` (SII-WANGZJ/Polymarket_data, HuggingFace) téléchargé ; `users.parquet` en cours de téléchargement vers `data/raw/`. Pour reproduire Mitts & Ofir, utiliser `users.parquet` (contient les événements résumé d'ordre taker, `role = 'taker'`) et non `trades.parquet` / `quant.parquet` (qui les suppriment).
- 2026-11-30 — Ajout de la version humaine `Aide et explications/Feuille de route — Trading Polymarket.md`, des règles 1b/2b et de la section 7 (messages entre collaborateurs).
- 2026-11-30 — Création de ROADMAP.md et CLAUDE.md. P0.1–P0.4 faits. Prochaine étape : P0.5–P0.8 puis P1.1.
- 2026-11-27 — P0.1 : choix des outils validé (doc « Choix d'implémentation »). P0.2–P0.4 : environnement installé, accès API vérifié via VPN.

---

## 7. Messages entre collaborateurs

Trois collaborateurs : l'utilisateur (décide), le chat claude.ai (recherche, stratégie, explications, relecture des résultats), Claude Code (implémentation, exécution, tests).
Déposer ici les questions ou demandes qui ne peuvent pas être traitées dans la session en cours. Format : `AAAA-MM-JJ — de X pour Y — message — [OUVERT|RÉSOLU]`. Supprimer les messages résolus depuis plus de 2 semaines.

- 2026-11-30 — de chat pour Claude Code — Pour P1.1, extraire des PDF de `papiers scientifiques/` les seuils exacts (Mitts & Ofir : 5 signaux et score composite ; ACDC : définition de « longshot » et critères Orca) dans `reports/P1_1_seuils.md`, avec numéros de page. — [OUVERT]
