# Décisions validées
> Niveau 3. Uniquement des décisions validées par l'utilisateur, datées, les plus récentes en haut. Le détail des discussions est sur le tableau blanc (https://claude.ai/artifact/T5e7c6gnz5LDs3MtfX2SSn) et dans `journal/`.
> Quand une décision touche une tâche de `ROADMAP.md`, la tâche **renvoie** vers la décision au lieu de la recopier.

## 2026-12-13
- **M0.4, client API** : décisions D1 à D4 du brief `journal/missions/M0.4/brief.md`. Cache des réponses d'API dans `data/cache/api/` (ni `data/raw/` ni `data/processed/`), zone de `ingenieur-donnees` ; un fichier par requête, toutes pages réunies ; réutilisé sans limite de durée sauf /v2/status (jamais en cache), rafraîchissement possible ; choix SDK ou `httpx` fait avec l'utilisateur après inspection du SDK (point d'arrêt de l'étape 2).
- **M0.4, choix du client** : `httpx` pour la Data API v2 (raisons : `docs/ressources.md`). Le SDK `polymarket-client` reste une dépendance (Gamma, carnet d'ordres, temps réel en P4, ordres en P5), sans l'option `[quant]`, qui n'installe rien (retrait dans M1.6).
- **M0.4, relecture** : point 7 (horloge monotone du limiteur) corrigé dans M1.6 ; point 6 (doublons possibles de clé de cache) accepté tel quel.

## 2026-12-11
- **M0.3, contrats de données** : décisions D1 à D5 du brief `journal/missions/M0.3/brief.md` (formats dans le seul `docs/contrats.toml` ; trades suspects ordre par ordre, un score = une valeur de `methode` ; rangement dans le dossier du producteur ; empreinte SHA-256 des entrées ; fichiers `mo_*` migrés dans M1.2).
- **Lecture entre rôles** : un agent lit directement le fichier produit par un autre, sans copie.
- **Identifiant d'un fichier sous contrat** : version du code = dernier commit touchant `src/` ou `docs/contrats.toml` (et non le dernier commit du projet) ; un fichier écrit avec du code non propre n'est jamais repris.
- **`id_trade`** = (`transaction_hash`, `log_index`), sans solution de repli (détail : `docs/contrats.toml`, contrat `fills`).

## 2026-12-10
- **M0.2** : fiches de rôle seulement pour les rôles des prochaines missions (liste : `docs/architecture.md`) ; zones dans un fichier unique lu par le hook ; tests du relecteur séparés de ceux des ingénieurs.
- **Rôle qui écrit sans Bash** : il ne commite pas, le coordinateur le fait pour lui (`commit = false`, vérifié par `scripts/verif_memoire.py`).
- **Fin de session** : le hook sert de signalement, son blocage n'étant pas fiable (piège Q26) ; pas de hook `SessionEnd` pour le coordinateur.

## 2026-12-06
- **M0.1b, corrections des audits** : détail dans `journal/2026-12.md`. Un second audit Opus a été fait après les premières corrections.

## 2026-12-05
- **M0.1b** (suite de M0.1) : principes pour fiabiliser la mémoire.
  - **Source unique** : chaque type d'information a un seul fichier de référence ; ailleurs, seulement un renvoi, jamais une copie.
  - **Pas de texte périmé dans les niveaux 1 à 3** : ce qui ne vaut plus part dans `journal/`, au lieu d'être barré sur place.
  - **Une information = une ligne courte**.
  - **Missions terminées archivées** dans `journal/missions/<ID>/` (niveau 4).
  - **Contrôle automatique** `scripts/verif_memoire.py`, lancé par `uv run pytest`.
  - **Quiz** : les réponses attendues ne sont jamais écrites dans le dépôt (le chef de projet les garde) ; il faut 100 % de bonnes réponses, et toute erreur est traitée comme un défaut de la mémoire.
- **Audit de la mémoire par Opus** : dans M0.1b (avant et après corrections), puis seulement sur déclencheur (quiz en échec, grosse restructuration, échec inexpliqué du contrôle automatique), au plus une fois par mois sinon ; proposé par le chef de projet, validé par l'utilisateur.

## 2026-12-04
- **Multi-agents adopté** comme nouvelle direction du projet ; `essai-multi-agents` fusionnée dans `main` (M0.7). Sauvegarde : tag `avant-multi-agents` + zip.
- **Pilotage** : chef de projet = le chat du projet claude.ai, qui décide avec l'utilisateur ; coordinateur = session principale de Claude Code, en Sonnet, qui rend compte au chef de projet.
- **Ordre** : mesurer le gain de copie (thème 2, go / no-go) avant d'affiner les signaux. Reproduire et coder les méthodes de la littérature (M1.x) se fait avant ; « affiner » désigne les missions M3.x (poids, ML, signaux par catégorie, nouveaux signaux).
- **Thèmes 2 et 3** : le thème 2 mesure (gain, coûts, délais), le thème 3 décide (quand copier, combien, quand sortir). Garder ou revendre une copie : décidé au thème 3.
- **Socle commun** : ingénieur données, relecteur / testeur, auditeur de backtest indépendant, archiviste.
- **Auditeur de backtest** : garde des données de test invisibles aux autres agents (M0.5 ; règle d'accès : `docs/proprietaires.md`).
- **ML** : étiqueter par le gain de copie, pas par « initié » ; validation glissante.
- **Parallélisme** : 2 à 3 agents en même temps au début ; un rôle n'est pas forcément un agent permanent.
- **Budget** : objectif 100 % du quota hebdomadaire ; semaine type 70 % agents / 30 % utilisateur + chat (le chat et Claude Code partagent le même quota).
- **Vérification** : jamais par l'auteur. Code : relecteur, plus l'accord de l'utilisateur pour une mission critique (définie en tête de `ROADMAP.md`). Résultats chiffrés : auditeur de backtest puis utilisateur. Méthodes et décisions : chef de projet avec l'utilisateur.
- **Go / no-go de la phase P2** : stratégie de base à mise égale par opportunité, faux positifs inclus. Seuil : rendement net moyen d'au moins 5 % par trade copié (frais, glissement et délai de réaction réaliste inclus ; définition confirmée par l'utilisateur le 2026-12-08). Tests de robustesse : rendement annualisé pondéré par la durée d'immobilisation, borne basse d'un intervalle de confiance bootstrap > 0, stabilité par période et par catégorie, résultat toujours positif sans les 5 meilleurs trades, courbe gain = f(délai).
- **Git** : règles dans `CLAUDE.md` (section Git) ; `git push` réglé sur « demander à chaque fois » (`permissions.ask`).
- **Briefs** : règles dans la skill `brief-de-mission`.
- **Skill `maj-feuilles-de-route`** : rangée dans `.claude/skills/` pour l'archiviste ; le chef de projet (chat) la lit directement dans le dépôt.
- **Mémoire** : 4 niveaux de chargement (définis dans `CLAUDE.md`) ; `ROADMAP.md` n'est plus importée dans `CLAUDE.md`.
- **Statuts des missions** : le chef de projet fait avancer une mission jusqu'à « Fait, à valider » et propose de nouvelles missions ; l'utilisateur seul valide « Fait ✔ », « Reporté », « Abandonné » et les nouvelles missions.
- **Reporté** : l'écart sur `z_profit_cross` du modèle « article » de Mitts & Ofir ; la justesse des signaux prime sur la reproduction exacte de l'article.
- **M1.1 redéfinie** : recenser les méthodes statistiques de détection dans tous les papiers, au lieu d'extraire des seuils (détail : `ROADMAP.md`, P1.1).
