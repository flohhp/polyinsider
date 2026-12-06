# Décisions validées
> Niveau 3. Rédacteur : chef de projet, uniquement des décisions validées par l'utilisateur, datées. Le détail des discussions est sur le tableau blanc (https://claude.ai/artifact/T5e7c6gnz5LDs3MtfX2SSn) et dans `journal/`.
> **Règle** : une décision qui touche une tâche est aussi reportée sur cette tâche dans `ROADMAP.md`, pour qu'aucun agent ne trouve deux versions différentes.

## 2026-12-05
- **M0.1b** (suite de M0.1 ; M0.1 sera validée en même temps) : principes validés pour fiabiliser la mémoire.
  - **Source unique** : chaque type d'information a un seul fichier de référence ; ailleurs, seulement un renvoi, jamais une copie.
  - **Pas de texte périmé dans les niveaux 1 à 3** : l'obsolète part dans `journal/`, il n'est pas barré sur place.
  - **Une information = une ligne courte**.
  - **Missions terminées archivées** dans `journal/missions/<ID>/` (niveau 4).
  - **Contrôle automatique** `scripts/verif_memoire.py`, lancé avec `uv run pytest` : chemins existants, aucune trace d'obsolescence, aucune quasi-copie entre fichiers, aucune mission terminée dans `missions/`.
  - **Quiz** : les réponses attendues ne sont jamais écrites dans le dépôt (elles restent chez le chef de projet) ; tout échec est diagnostiqué et corrigé.
- **Critère des quiz** : 100 % de bonnes réponses ; toute erreur est traitée comme un défaut de la mémoire.
## 2026-12-04
- **Multi-agents adopté** comme nouvelle direction du projet ; `essai-multi-agents` fusionnée dans `main` (M0.7). Sauvegarde : tag `avant-multi-agents` + zip.
- **Pilotage** : chef de projet = le chat du projet claude.ai (plans, briefs, mémoire commune, décisions avec l'utilisateur) ; coordinateur = session principale Claude Code, Sonnet (exécute les briefs, lance les agents, fusionne si tests OK, rend compte).
- **Ordre** : mesurer le gain de copie (thème 2, go / no-go) avant d'affiner les signaux.
- **Thèmes 2 et 3** : le 2 mesure (gain, coûts, délais), le 3 décide (quand copier, combien, quand sortir). Garder ou revendre une copie : décidé au thème 3.
- **Socle commun** : ingénieur données, relecteur / testeur, auditeur de backtest indépendant, archiviste.
- **Auditeur** : garde des données de test invisibles aux autres agents (M0.5).
- **ML** : étiqueter par le gain de copie, pas par « initié » ; validation glissante.
- **Parallélisme** : 2 à 3 agents en même temps au début ; rôles ≠ agents simultanés.
- **Budget** : objectif 100 % du quota hebdomadaire ; semaine type 70 % agents / 30 % utilisateur + chat (même quota que Claude Code).
- **Vérification** : jamais par l'auteur. Code : relecteur puis utilisateur. Résultats chiffrés : auditeur puis utilisateur. Méthodes et décisions : chef de projet avec l'utilisateur.
- **Go / no-go P2** : mise égale par opportunité, faux positifs inclus, seuil de rendement 5 %, testé sur : rendement net par trade (frais, glissement, délai réaliste), rendement annualisé pondéré par la durée d'immobilisation, borne basse d'un IC bootstrap > 0, stabilité par période / catégorie / sans les 5 meilleurs trades, courbe gain = f(délai).
- **Git** : une branche par mission, petits commits préfixés par l'ID, fusion par le coordinateur si tests OK + relecteur, `git push` sur accord de l'utilisateur (`permissions.ask`).
- **Briefs** : écrits par le chef de projet, validés par l'utilisateur si la mission est critique ; un agent écrit ceux de ses sous-agents dans son propre cadre.
- **Mémoire** : 4 niveaux de chargement ; `ROADMAP.md` allégée et plus importée dans `CLAUDE.md` ; détails P1.4 dans `docs/signaux-mitts-ofir.md` ; boîtes aux lettres en ajout seul.
- **Statuts des missions** : le chef de projet fait avancer À faire → En cours → Fait, à valider et propose des missions ; l'utilisateur seul valide Fait ✔ / Reporté / Abandonné et les nouvelles missions.
- **Reporté** : écart `z_profit_cross` du modèle « article » (P1.4).
- **M1.1** : recenser les *méthodes statistiques* de détection dans tous les papiers (pas des seuils), livrable `reports/M1_1_methodes.md`, puis chercher de nouveaux papiers (M1.1b) ; choix des méthodes à coder par l'utilisateur + chef de projet (M1.1c).
