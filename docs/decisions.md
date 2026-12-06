# Décisions validées
> Niveau 3. Uniquement des décisions validées par l'utilisateur, datées, les plus récentes en haut. Le détail des discussions est sur le tableau blanc (https://claude.ai/artifact/T5e7c6gnz5LDs3MtfX2SSn) et dans `journal/`.
> Quand une décision touche une tâche de `ROADMAP.md`, la tâche **renvoie** vers la décision au lieu de la recopier.

## 2026-12-06
- **M0.1b, corrections de l'audit** : fichier de référence unique par type d'information (tableau « Où trouver quoi » de `CLAUDE.md`) ; deux exceptions seulement à « un fichier, un rédacteur » (`suivi.md`, `boites/`, voir `docs/proprietaires.md`) ; conventions de statut des tâches et des missions définies en tête de `ROADMAP.md`.

## 2026-12-05
- **M0.1b** (suite de M0.1 ; les deux missions seront validées ensemble) : principes pour fiabiliser la mémoire.
  - **Source unique** : chaque type d'information a un seul fichier de référence ; ailleurs, seulement un renvoi, jamais une copie.
  - **Pas de texte périmé dans les niveaux 1 à 3** : ce qui ne vaut plus part dans `journal/`, au lieu d'être barré sur place.
  - **Une information = une ligne courte**.
  - **Missions terminées archivées** dans `journal/missions/<ID>/` (niveau 4).
  - **Contrôle automatique** `scripts/verif_memoire.py`, lancé par `uv run pytest`.
  - **Quiz** : les réponses attendues ne sont jamais écrites dans le dépôt (le chef de projet les garde) ; il faut 100 % de bonnes réponses, et toute erreur est traitée comme un défaut de la mémoire.
- **Audit de la mémoire par Opus** : une fois dans M0.1b, puis seulement sur déclencheur (quiz en échec, grosse restructuration, échec inexpliqué du contrôle automatique), au plus une fois par mois sinon ; proposé par le chef de projet, validé par l'utilisateur.

## 2026-12-04
- **Multi-agents adopté** comme nouvelle direction du projet ; `essai-multi-agents` fusionnée dans `main` (M0.7). Sauvegarde : tag `avant-multi-agents` + zip.
- **Pilotage** : chef de projet = le chat du projet claude.ai, qui décide avec l'utilisateur ; coordinateur = session principale de Claude Code, en Sonnet, qui rend compte au chef de projet.
- **Ordre** : mesurer le gain de copie (thème 2, go / no-go) avant d'affiner les signaux.
- **Thèmes 2 et 3** : le thème 2 mesure (gain, coûts, délais), le thème 3 décide (quand copier, combien, quand sortir). Garder ou revendre une copie : décidé au thème 3.
- **Socle commun** : ingénieur données, relecteur / testeur, auditeur de backtest indépendant, archiviste.
- **Auditeur de backtest** : garde des données de test invisibles aux autres agents (M0.5).
- **ML** : étiqueter par le gain de copie, pas par « initié » ; validation glissante.
- **Parallélisme** : 2 à 3 agents en même temps au début ; un rôle n'est pas forcément un agent permanent.
- **Budget** : objectif 100 % du quota hebdomadaire ; semaine type 70 % agents / 30 % utilisateur + chat (le chat et Claude Code partagent le même quota).
- **Vérification** : jamais par l'auteur. Code : relecteur puis utilisateur. Résultats chiffrés : auditeur de backtest puis utilisateur. Méthodes et décisions : chef de projet avec l'utilisateur.
- **Go / no-go de la phase P2** : stratégie de base à mise égale par opportunité, faux positifs inclus. Seuil : rendement net moyen d'au moins 5 % par trade copié (frais, glissement et délai de réaction réaliste inclus). Tests de robustesse : rendement annualisé pondéré par la durée d'immobilisation, borne basse d'un intervalle de confiance bootstrap > 0, stabilité par période et par catégorie, résultat toujours positif sans les 5 meilleurs trades, courbe gain = f(délai).
- **Git** : règles dans `CLAUDE.md` (section Git) ; `git push` réglé sur « demander à chaque fois » (`permissions.ask`).
- **Briefs** : règles dans la skill `brief-de-mission`.
- **Mémoire** : 4 niveaux de chargement (définis dans `CLAUDE.md`) ; `ROADMAP.md` n'est plus importée dans `CLAUDE.md`.
- **Statuts des missions** : le chef de projet fait avancer une mission jusqu'à « Fait, à valider » et propose de nouvelles missions ; l'utilisateur seul valide « Fait ✔ », « Reporté », « Abandonné » et les nouvelles missions.
- **Reporté** : l'écart sur `z_profit_cross` du modèle « article » de Mitts & Ofir ; la justesse des signaux prime sur la reproduction exacte de l'article.
- **M1.1 redéfinie** : recenser les méthodes statistiques de détection dans tous les papiers, au lieu d'extraire des seuils (détail : `ROADMAP.md`, P1.1).
