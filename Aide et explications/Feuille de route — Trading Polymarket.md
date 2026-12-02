# Feuille de route — Trading Polymarket

*Mise à jour : 2 décembre 2026*

Version lisible de `ROADMAP.md` (la version pour Claude Code, à la racine du projet). Les deux sont tenues à jour ensemble, par Claude (chat), par Claude Code et par toi.
Astuce : dans VS Code, ouvre ce fichier puis `Ctrl+Shift+V` pour l'afficher mis en forme.

Légende : ✅ fait · 🔄 en cours · ⏳ à faire · ❌ échec · ⛔ bloqué

## Objectif et stratégie

**La question** : sur Polymarket, peut-on repérer les paris pris par des gens qui savaient à l'avance (« informed trading »), les détecter en direct, et les copier en gagnant de l'argent malgré les frais, le glissement et les bots plus rapides ?

**La méthode** : on étudie chaque couple (portefeuille, marché) plutôt que le portefeuille seul, car un initié sait quelque chose sur un événement, pas sur tous. On reproduit d'abord ce que la recherche a déjà fait, avant d'inventer nos propres signaux.

**Les contraintes** :

- Tu es uniquement *taker* : tu prends les ordres existants, avec les frais qui vont avec.
- Le signal est public. Des bots et des baleines copient déjà les gros paris suspects (constat du rapport ACDC). Tout se joue sur le prix qui reste après leur passage.
- Trading réel seulement hors de France.

**Les 6 phases** :

1. **P0 Outils** — environnement de travail.
2. **P1 Reproduire** — recoder les signaux de Mitts & Ofir et le filtre Orca d'ACDC, et vérifier qu'ils retrouvent les cas connus.
3. **P2 Copiabilité** — mesurer de combien le prix bouge après chaque pari suspect. C'est le critère décisif du projet.
4. **P3 Étendre** — tout l'historique et nouveaux signaux (âge du portefeuille, origine des fonds, liens entre portefeuilles).
5. **P4 Temps réel** — détection en direct et trading fictif (paper trading).
6. **P5 Trading réel** — automatisé, hors de France, avec garde-fous.

## Où on en est

**Prochaine étape** : finir P0 (sous-agents, GitHub), puis la lecture ciblée des papiers (P1.1).

### P0 — Outils

- ✅ Choix des outils (Python, VS Code + Claude Code, SDK Python Polymarket).
- ✅ Python 3.12 + uv + projet créé.
- ✅ Bibliothèques installées (SDK Polymarket, DuckDB, httpx, pandas, pyarrow, Jupyter).
- ✅ Accès aux API vérifié (avec VPN US).
- ✅ Feuilles de route créées (cette version + `ROADMAP.md`) et règles de mise à jour partagées.
- ✅ Projet rangé en dossiers (`data/raw`, `data/processed`, `notebooks/`, `src/`, `tests/`, `reports/`) ; les données et les secrets sont exclus de GitHub.
- ⏳ Créer les sous-agents `codeur` et `relecteur`.
- ✅ Premier envoi sur GitHub : dépôt privé https://github.com/flohhp/polyinsider
- ⏳ Petit module pour interroger l'API (avec mémoire cache et gestion des limites).
- 🔄 **Essai du multi-agents** (plusieurs agents Claude qui travaillent ensemble). On peut revenir en arrière à tout moment :
  - deux sauvegardes de l'état d'avant : l'étiquette Git `avant-multi-agents` (aussi envoyée sur GitHub) et un fichier zip dans `_sauvegardes/` ;
  - tout l'essai se fait sur une branche à part, `essai-multi-agents`. Si l'essai ne te plaît pas, tu reviens sur `main` et tout redevient comme avant ;
  - réglages : les agents « coéquipiers » utilisent Sonnet (moins gourmand pour l'abonnement Pro). Ils n'ont pas le droit d'envoyer sur GitHub, de lire tes secrets (`.env`), de modifier les données brutes ni de toucher aux sauvegardes ;
  - plus tard : préparer le projet, découper les tâches et définir les rôles des agents.

### P1 — Reproduire la recherche (priorité actuelle)

1. ⏳ **Lecture ciblée (1 à 2 jours)** : lire Mitts & Ofir et le rapport ACDC en entier pour récupérer les seuils exacts, qui manquent dans les résumés. Les deux PDF sont dans `papiers scientifiques/`. Claude Code peut faire une première extraction des seuils pour toi.
2. ⏳ **Données** : vérifier si la base Polymarket-v1 est téléchargeable (elle est publiée sur HuggingFace, mais il reste à voir sa taille et son format). Sinon, passer par l'API data via le VPN. Commencer petit : 5 à 10 marchés contenant les cas connus. Attention, cette base s'arrête en avril 2026.
3. ⏳ **Rassembler les cas connus** (adresses complètes, marchés, dates) :
   - les 3 portefeuilles Maduro (janvier 2026, ~630 k$ de gains, créés quelques jours avant) ;
   - les paris sur les frappes contre l'Iran (juin 2025 et février 2026) ;
   - les portefeuilles Axiom / ZachXBT (février 2026, >1,2 M$).
4. 🔄 **Recoder en Python** les 5 signaux de Mitts & Ofir et le filtre Orca d'ACDC.
   - 🔄 Mitts & Ofir : première version rangée dans `src/polyinsider/signals/mitts_ofir.py`, avec des tests automatiques, et testée sur une journée de données. Lancée sur toute la base (39 min) : résultats très proches de l'article. L'article sépare les paris OUI et NON d'un même marché, alors que nous les additionnons.
   - 🔄 **Option « modèle »** ajoutée au code, avec deux réglages :
     - **« notre choix »** (réglage par défaut) : on additionne les paris OUI et NON d'un même compte sur un même marché, et on garde les z-scores négatifs ;
     - **« article »** : on sépare OUI et NON, et on ramène les z-scores négatifs à 0, comme l'article semble le faire.
   - ⚠️ **Le réglage « article » sert seulement à vérifier que notre code reproduit bien l'article.** Une fois la vérification faite, on reviendra très probablement à « notre choix » pour avancer dans le projet. Raison : un compte qui parie à la fois sur OUI et sur NON (souvent un teneur de marché) ressemble, dans le réglage « article », à deux paris très convaincus dont un « gagnant suspect », et ramener les z négatifs à 0 fait remonter les gros perdants dans le classement.
   - Où changer de réglage : tout en haut du fichier `src/polyinsider/signals/mitts_ofir.py`, dans l'encadré « CHOIX DU MODÈLE » (ligne `MODELE = ...`). Ou sans toucher au code : `uv run python -m polyinsider.signals.mitts_ofir --modele article`.
   - ✅ Réglage « article » lancé (43 min). Presque tout est reproduit : montants, profits, et 4 des 5 indicateurs correspondent à l'article, parfois au dixième près. Un seul indicateur diffère : le z-score de profit, beaucoup plus petit dans l'article. On ne sait pas encore exactement comment l'article le calcule (piste en cours).
   - ⏳ Prochaine étape : revenir au réglage « notre choix » pour la suite.
   - ⏳ Filtre Orca d'ACDC.
5. ⏳ **Vérifier** qu'ils retrouvent bien les portefeuilles Maduro, Iran et Axiom.

### P2 — Copiabilité

- ⏳ Pour chaque pari suspect : mouvement du prix à +1 min, +5 min, +1 h, +24 h.
- ⏳ Prix réellement obtenable par un copieur (profondeur du carnet, frais, délai).
- ⏳ Qui copie déjà, et avec quel délai ?
- ⏳ Conclusion : continuer ou non.

### P3 à P5

- ⏳ **P3** : tout l'historique ; nouveaux signaux (âge du portefeuille, origine des fonds, catégorie du marché) ; regroupement des portefeuilles d'une même personne ; backtests.
- ⏳ **P4** : flux en direct, score immédiat de chaque trade, paper trading avec l'impact de ton propre ordre.
- ⏳ **P5** : portefeuille dédié, clés sécurisées, vérification géographique, limites de pertes.

## Pièges et questions à surveiller

### Données

- **Fills multiples (aggregate fill filter)** ✅ réglé : un seul ordre peut être exécuté contre plusieurs vendeurs et apparaître comme plusieurs « trades » dans la même transaction. Dans `users.parquet`, la ligne « taker » de chaque transaction représente l'ordre complet : on ne garde qu'elle, comme l'article.
- **Sens des trades mal classés** : le papier Polymarket-v1 montre que distinguer acheteur et vendeur est souvent faux dans les données brutes, ce qui biaise les mesures. Lire sa méthode avant d'utiliser la base.
- **Une personne, plusieurs adresses** : un initié peut répartir ses paris (les 3 portefeuilles Maduro, par exemple). Il faudra un jour les relier : même source de fonds, transferts entre eux, paris simultanés, mêmes marchés.
- **Portefeuille proxy** : sur Polymarket, on trade via un portefeuille intermédiaire distinct de son adresse personnelle. À distinguer pour l'âge et l'origine des fonds.
- **Marchés à plusieurs issues** : acheter NON sur une issue revient à acheter OUI sur les autres, et les conversions créent des positions sans vrai pari. À ne pas confondre.
- **Deux versions du protocole** (v1 et V2) avec des formats différents.
- **Trous dans les données** : certains jeux de données communautaires ont des trous de plusieurs jours. Toujours contrôler la continuité.
- **Historique de prix grossier** avant juillet 2026 : il faut reconstruire les prix à partir des trades.

### Méthode

- **Chance contre information** : sur des milliers de joueurs, certains gagnent des paris improbables par hasard. On compare au taux de réussite normal des paris improbables (environ 14 % selon ACDC).
- **Le bon chrono** : mesurer le timing par rapport au moment où l'info devient publique, pas à la résolution du marché.
- **Tricher sans le vouloir** : le critère « rentabilité » utilise le résultat final, qu'on ne connaît pas en direct. Il ne doit jamais servir à la détection en temps réel.
- **Wash trading** : acheter et vendre le même actif (souvent entre comptes liés) pour créer de la fausse activité. Ça gonfle artificiellement les signaux de taille.
- **Biais des cas célèbres** : Maduro, Iran et Axiom sont spectaculaires. Un filtre réglé seulement sur eux ratera les initiés discrets (par exemple le militaire Van Dyke, qui construisait ses positions progressivement et n'est pas un « Orca »).
- **Catégories différentes** : politique, sport, crypto et culture ne fonctionnent pas pareil ; il faudra peut-être des seuils par catégorie.
- **Teneurs de marché et arbitragistes** : gros volumes et bons résultats sans information privilégiée. À exclure.

### Stratégie de copie

- **Les bots copient déjà** : quel prix reste-t-il après eux ?
- **Liquidité** : sur les petits marchés, ton propre ordre fait monter le prix.
- **Frais** taker et coûts de transaction.
- **Résolution** : litiges possibles, argent immobilisé jusqu'à la résolution.

### Pratique et légal

- Accès depuis la France bloqué (VPN US nécessaire). La France est en « close-only » pour le trading.
- Copier des trades publics est légal ; le statut du trading sur Polymarket dépend du pays où tu résides. À vérifier avant P5.
- Jamais de clé privée dans le code ni sur GitHub.

## Journal

- **2 déc. 2026** — Début de l'essai multi-agents. Sauvegarde zip du code et des deux feuilles de route rangée dans `_sauvegardes/` (exclue de GitHub). Réglages des agents préparés dans `settings_multi-agents.json`. Il te reste à les ranger dans `.claude/settings.json` (une commande), à créer l'étiquette Git et la branche d'essai, puis à installer la commande `claude` pour le terminal. La préparation du projet et les rôles des agents viendront plus tard.

- **30 nov. 2026** — Calcul lancé avec le réglage « article ». Résultat : notre code reproduit l'article sur presque tout. Les 8 paris les plus suspects de l'article sont retrouvés avec les mêmes montants, et pour les deux paris perdants du classement, le score est identique au dixième près. Le seul indicateur qui diffère est le z-score de profit : l'article le calcule d'une façon qu'il ne décrit pas clairement. Piste la plus probable : il compare chaque profit à celui des autres gros parieurs seulement, et pas à celui de tous les parieurs.

- **30 nov. 2026** — Ajout d'un réglage « modèle » au code Mitts & Ofir : « notre choix » (par défaut) ou « article » (seulement pour vérifier la reproduction). Pas encore lancé, pour te laisser utiliser le PC.

- **30 nov. 2026** — Calcul Mitts & Ofir lancé sur toute la base (février 2024 → février 2026), 39 minutes sur le ThinkPad. Le portefeuille le plus suspect selon l'article (pari de 13,3 M$ sur Trump en 2024) sort aussi premier chez nous, avec exactement le même montant et le même gain. On a découvert que l'article compte séparément les paris sur OUI et sur NON d'un même marché ; notre version les additionne. À corriger.

- **30 nov. 2026** — Projet envoyé sur GitHub (dépôt privé `polyinsider`). Temps estimé pour lancer le calcul Mitts & Ofir sur toute la base avec le ThinkPad : entre 20 min et 1 h 15, probablement autour de 30 min. Pas encore lancé.

- **30 nov. 2026** — Le code est rangé dans le dossier prévu, renommé `src/polyinsider/` : le nom `polymarket` était déjà utilisé par la bibliothèque officielle de Polymarket, et Python confondait les deux. 9 tests automatiques vérifient les calculs sur un petit exemple fait à la main. Premier enregistrement Git du projet.

- **30 nov. 2026** — Les 5 indicateurs de Mitts & Ofir sont recodés (fichier `from iran to taylor recode`, depuis rangé dans `src/polyinsider/signals/mitts_ofir.py`), avec les mêmes poids et les mêmes filtres que l'article. Testés sur une journée : ça fonctionne, et l'échelle du score ressemble à celle de l'article. Le problème des « fills multiples » est réglé : dans `users.parquet`, les lignes « taker » représentent déjà l'ordre complet.

- **30 nov. 2026** — Dossiers du projet créés. Base des marchés (`markets.parquet`) téléchargée depuis HuggingFace ; base des trades par portefeuille (`users.parquet`) en cours de téléchargement. C'est cette dernière qu'il faut utiliser pour reproduire Mitts & Ofir.
- **30 nov. 2026** — Cette version est ajoutée au dossier du projet ; Claude Code la met à jour en même temps que `ROADMAP.md`. Ajout d'une boîte à messages entre collaborateurs dans `ROADMAP.md`.
- **30 nov. 2026** — Création de la feuille de route (versions humaine et Claude Code). P0 en grande partie fait.
- **27 nov. 2026** — Choix des outils validé, environnement installé, accès API vérifié via VPN.
