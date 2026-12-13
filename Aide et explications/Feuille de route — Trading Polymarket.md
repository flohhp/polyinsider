# Feuille de route — Trading Polymarket

*Mise à jour : 13 décembre 2026*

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

**Prochaine étape** : l'échantillon de test réservé (M0.5) et le recensement des méthodes statistiques dans les papiers (M1.1).

### P0 — Outils

- ✅ Choix des outils (Python, VS Code + Claude Code, SDK Python Polymarket).
- ✅ Python 3.12 + uv + projet créé.
- ✅ Bibliothèques installées (SDK Polymarket, DuckDB, httpx, pandas, pyarrow, Jupyter).
- ✅ Accès aux API vérifié (avec VPN US).
- ✅ Feuilles de route créées (cette version + `ROADMAP.md`) et règles de mise à jour partagées.
- ✅ Projet rangé en dossiers (`data/raw`, `data/processed`, `notebooks/`, `src/`, `tests/`, `reports/`) ; les données et les secrets sont exclus de GitHub.
- ✅ M0.2 : fiches de rôle de 5 agents (ingénieur données, ingénieur signaux, relecteur, auditeur de backtest, bibliographe signaux), chacun limité à sa zone, et contrôle Git en fin de session.
- ✅ M0.3 : chaque fichier de données échangé entre agents a un format fixe, décrit dans un seul fichier (`docs/contrats.toml`), et une fiche d'identité qui dit d'où il vient. Un calcul déjà fait est retrouvé au lieu d'être refait. Premier fichier produit : la liste des marchés.
- ✅ Premier envoi sur GitHub : dépôt privé https://github.com/flohhp/polyinsider
- ✅ M0.4 (à valider) : petit module pour interroger l'API de Polymarket (`src/polyinsider/api.py`). Il garde chaque réponse sur le disque (`data/cache/api/`) pour ne jamais refaire la même requête, ralentit tout seul quand l'API le demande et prévient si le VPN est coupé. Écrit avec `httpx` plutôt qu'avec le SDK Polymarket, qui ne connaît pas les routes récentes de l'API ; le SDK reste installé pour le temps réel (P4).
- 🔄 **Essai du multi-agents** (plusieurs agents Claude qui travaillent ensemble). On peut revenir en arrière à tout moment :
  - deux sauvegardes de l'état d'avant : l'étiquette Git `avant-multi-agents` (envoyée sur GitHub ✅) et un fichier zip dans `_sauvegardes/` ;
  - tout l'essai se fait sur une branche à part, `essai-multi-agents` (créée ✅). Si l'essai ne te plaît pas, tu reviens sur `main` et tout redevient comme avant ;
  - réglages : les agents « coéquipiers » utilisent Sonnet (moins gourmand pour l'abonnement Pro). Pour envoyer sur GitHub, ils doivent te demander ton accord à chaque fois (depuis le 4 déc.). Ils n'ont pas le droit de lire tes secrets (`.env`), de modifier les données brutes ni de toucher aux sauvegardes ;
  - **premier bilan (2 déc.)** : tu continues à travailler avec Claude Code dans le panneau de VS Code, comme avant. Pour relire le code et proposer des corrections, il lance des sous-agents. Sonnet sert pour les tâches courantes, Opus pour l'architecture et la logique difficile. Les équipes d'agents ne servent que pour les problèmes où plusieurs hypothèses s'affrontent ;
  - reste à tester : plusieurs agents qui avancent seuls sur une série de tâches, avec peu d'interventions de ta part. Puis préparer le projet et définir les rôles.
  - 🔄 **Architecture des agents** (3 déc.) : on la conçoit ensemble sur un [tableau blanc partagé](https://claude.ai/artifact/T5e7c6gnz5LDs3MtfX2SSn). On y trouve les rôles par thème, le modèle de chaque agent, l'importance et l'ordre des missions, ainsi que les règles de mémoire. C'est une proposition à discuter : rien ne sera mis en place avant ta validation.

### P1 — Reproduire la recherche (priorité actuelle)

1. ⏳ **Lecture ciblée (1 à 2 jours)** : lire Mitts & Ofir et le rapport ACDC en entier pour récupérer les seuils exacts, qui manquent dans les résumés. Les deux PDF sont dans `papiers scientifiques/`. Claude Code peut faire une première extraction des seuils pour toi.
2. ⏳ **Données** : vérifier si la base Polymarket-v1 est téléchargeable (elle est publiée sur HuggingFace, mais il reste à voir sa taille et son format). Sinon, passer par l'API data via le VPN. Commencer petit : 5 à 10 marchés contenant les cas connus. Attention, cette base s'arrête en avril 2026. Pour l'API, attention aux réglages par défaut de la route des trades : elle ne montre que le côté « preneur » et cache les très petits montants.
3. ⏳ **Rassembler les cas connus** (adresses complètes, marchés, dates) :
   - les 3 portefeuilles Maduro (janvier 2026, ~630 k$ de gains, créés quelques jours avant) ; leurs adresses se chercheront dans les trades du marché, le classement des « plus gros gagnants » de l'API ne remontant pas si loin ;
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
   - ⏸️ Reporté (4 déc.) : chercher pourquoi le z-score de profit diffère de l'article. Des signaux justes comptent plus qu'une copie exacte des chiffres.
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

- **13 déc. 2026** — ✅ Tu as validé M0.3 (contrats de données). Son dossier va être archivé dans `journal/missions/`.

- **11 déc. 2026** — ✅ (à valider) M0.3 est terminée et fusionnée dans `main`. Les formats des fichiers échangés sont fixés, et le petit module qui les applique est testé et relu deux fois. Sur la vraie liste des marchés, le fichier est produit en 8 s, puis retrouvé en moins de 2 s sans recalcul. Un ordre est maintenant identifié par sa transaction et son numéro d'événement sur la blockchain (`transaction_hash`, `log_index`). Découverte : 15 % des marchés fermés (102 836) ne sont pas comptés comme « résolus » par le code de Mitts & Ofir (bug B1), dont plus de 35 000 qui ont très probablement un vrai gagnant. Ce sera la première correction de M1.2.

- **11 déc. 2026** — ✅ Tu as validé le brief de M0.3 (contrats de données), transmis au coordinateur : `missions/M0.3/brief.md`. Les agents se lisent directement leurs fichiers, sans copie ; chaque nouveau score sera une nouvelle « méthode » dans le même fichier. Un fichier unique fixera le format de chaque fichier de données échangé entre agents, et un petit module retrouvera un calcul déjà fait grâce à l'empreinte de ses entrées, au lieu de le refaire.

- **11 déc. 2026** — ✅ Tu as validé M0.2 (fiches de rôle). Tu as refusé la mission M0.2b : la limite du contrôle de fin de session reste notée dans les pièges, sans test prévu.

- **11 déc. 2026** — ✅ (à valider) M0.2 est terminée et fusionnée dans `main`. Cinq agents ont leur fiche, et chacun ne peut écrire que dans sa zone, définie dans un seul fichier. Les essais réels le confirment. Une limite : le contrôle de fin de session ne peut pas forcer un agent à enregistrer son travail dans Git ; il le signale seulement au coordinateur, qui vérifie après chaque agent. Je propose une petite mission M0.2b pour tester ce point plus tard. Incident : une commande de Claude Code a modifié ton Anaconda ; la cause (réglage de VS Code) est corrigée, et cette commande est désormais interdite.

- **8 déc. 2026** — 🔄 M0.2 démarrée : tu as validé le brief. Claude Code va écrire 5 fiches d'agents, un fichier unique qui dit où chacun peut écrire, un contrôle qui empêche un agent de finir sans avoir enregistré son travail dans Git, puis tester tout ça en réel. Les autres agents auront leur fiche quand leur mission arrivera.

- **8 déc. 2026** — ✅ Tu as validé M0.0 (architecture), M0.1 et M0.1b (mémoire). La phase de mise en place de la mémoire est close ; prochaine mission : M0.2, les fiches de rôle.

- **8 déc. 2026** — ✅ (à valider) M0.1 et M0.1b sont terminées, fusionnées dans `main` et envoyées sur GitHub. La mémoire a un seul fichier de référence par information, un contrôle automatique la vérifie à chaque `pytest`, et des agents neufs y trouvent seuls la bonne réponse (30/30). L'architecture multi-agents du tableau blanc est maintenant aussi dans ton dossier, `docs/architecture.md` : c'est le fichier que liront les agents. ✅ (à valider) M0.0, la conception de l'architecture, est donc terminée. Prochaine mission : M0.2, les fiches de rôle.

- **8 déc. 2026** — 🔄 M0.1b : quiz réussi, **30/30**. Trois agents neufs ont trouvé seuls, dans la mémoire, la bonne réponse aux 30 questions. Ils ont signalé deux points, que j'ai traités : une confusion possible entre le compte rendu d'une mission et ses livrables, et une ancienne version du CLAUDE.md restée dans la session de Claude Code. Il reste la fusion dans `main`, que tu dois accepter, le rapport, puis ta validation de M0.1 et M0.1b ensemble.

- **6 déc. 2026** — 🔄 M0.1b. Le second audit a trouvé 39 problèmes au lieu de 68, presque tous mineurs : des précisions manquantes et de petits doublons. Je les ai corrigés. Le tableau des missions de la ROADMAP est maintenant complet : pour chaque mission, ses tâches, son importance et ses dépendances. Il reste à installer ces corrections, puis à faire passer le quiz de 30 questions.

- **6 déc. 2026** — 🔄 M0.1b. L'agent Opus a relevé 68 problèmes dans la mémoire : 14 contradictions, 11 textes périmés, 8 ambiguïtés, 10 informations difficiles à trouver et 25 doublons. Je les ai tous corrigés. Chaque information a maintenant un seul fichier de référence, les autres fichiers y renvoient, et les textes périmés sont partis dans le journal. Prochaine étape : Claude Code installe les règles corrigées, ajuste le contrôle automatique, refait un audit, puis trois agents neufs passent le quiz de 30 questions.

- **6 déc. 2026** — 🔄 M0.1b démarrée. J'ai écrit 30 questions de contrôle, dont les réponses restent chez moi, hors de ton dossier. Le brief de la première partie est prêt : archiver les missions terminées, faire auditer toute la mémoire par un agent Opus qui ne peut que lire, et créer le contrôle automatique.

- **5 déc. 2026** — Tu as validé les principes de la fiabilisation de la mémoire, sous le nom **M0.1b**, comme suite de M0.1. M0.1 reste donc en cours et sera validée avec M0.1b. Les principes : une seule version de chaque information, pas de texte périmé dans les fichiers lus par les agents, archivage des missions terminées, contrôle automatique à chaque modification, et un grand quiz dont les réponses restent cachées aux agents.

- **5 déc. 2026** — ✅ (à valider) M0.1 est terminée et fusionnée dans `main`. Après corrections, les agents neufs ont eu 5/5 et 10/10. Je t'ai proposé une mission M0.8 pour supprimer à la source les erreurs de recherche dans la mémoire (doublons, textes périmés, réponses du quiz visibles par les agents), avec un contrôle automatique et un grand quiz de vérification.

- **5 déc. 2026** — Au quiz à 10 questions, un agent neuf a eu 9/10 : il n'a pas trouvé le livrable de M1.1, et il a hésité sur le format des messages, parce que deux formats coexistaient. J'ai corrigé ces deux défauts, ainsi qu'une phrase ambiguë sur l'accès aux données de test. On refait les deux quiz avant la fusion.

- **5 déc. 2026** — 🔄 M0.1, étape 5 : le garde-fou fonctionne en conditions réelles, et la mémoire chargée par chaque agent au démarrage est passée de 18 900 à 1 400 tokens, 13 fois moins. Au quiz, un agent neuf s'est trompé sur une question sur 5, parce que la ROADMAP donnait encore l'ancienne définition du go / no-go. Tu as relevé l'exigence à 5/5. J'ai corrigé la ROADMAP et ajouté une règle : toute décision est aussi reportée sur la tâche concernée. Un second quiz complet suivra avant la fusion.

- **5 déc. 2026** — 🔄 M0.1, étape 4 faite. Claude Code a installé les règles qui se chargent selon le dossier, les trois procédures (feuilles de route, rapport, brief) et le garde-fou qui refuse une écriture hors de sa zone, avec ses tests (31 tests réussis). Il reste l'étape 5 : tester le garde-fou en conditions réelles, mesurer le gain en tokens et vérifier qu'un agent neuf trouve seul les informations. Puis la fusion dans `main`, si tu la valides.

- **5 déc. 2026** — 🔄 M0.1 : un agent relecteur a contrôlé la nouvelle mémoire. Rien n'est perdu et aucun lien n'est cassé. Il a relevé quelques incohérences, que j'ai corrigées : le trading réel est bien en phase P5, des renvois vers d'anciennes sections, la tâche P1.1 réécrite selon la nouvelle M1.1, et deux lettres manquantes dans un brouillon.

- **4 déc. 2026** — 🔄 M0.1, étapes 2 et 3 faites. Mesure de départ : chaque agent chargeait environ 19 000 tokens de mémoire au démarrage, presque tous venant de la ROADMAP. J'ai écrit la nouvelle mémoire sur la branche `mission/M0.1`. Le CLAUDE.md fait maintenant 40 lignes, sans charger la ROADMAP, et la ROADMAP est quatre fois plus courte. Le reste est rangé dans `docs/` (ressources, pièges, décisions, carte des zones, fiche Mitts & Ofir), le journal dans `journal/`, et les messages dans `boites/`. Prochaine étape : Claude Code fait relire tout ça par un agent, puis crée les règles, les procédures et le garde-fou qui empêche d'écrire hors de sa zone (brief `missions/M0.1/brief-etape4.md`).

- **4 déc. 2026** — Tu as validé M0.7 ✅ et le tableau de correspondance de M0.1. Les détails techniques de Mitts & Ofir iront dans une fiche à part. Les boîtes aux lettres seront la seule exception à « un fichier, un rédacteur » : tout le monde peut y écrire, mais seulement en ajoutant à la fin. Étape 2 de M0.1 lancée : Claude Code crée la branche de travail et mesure ce que chaque agent charge aujourd'hui au démarrage.

- **4 déc. 2026** — ✅ (à valider) Le multi-agents est adopté. La branche d'essai a été fusionnée dans `main`, sans conflit, et les tests passent. Le tout est envoyé sur GitHub, la branche d'essai est supprimée et l'étiquette de sauvegarde est conservée. Au passage, les 14 tests du 2 décembre et le rapport du relecteur, qui n'avaient jamais été enregistrés, le sont maintenant. Pour M0.1, le tableau qui dit où va chaque morceau de l'ancienne ROADMAP attend ta validation (`missions/M0.1/correspondance.md`).

- **4 déc. 2026** — Tu as décidé que le multi-agents n'est plus un essai mais la nouvelle direction du projet. La branche d'essai sera donc fusionnée dans `main`, qui redevient l'unique version de référence. L'étiquette et le zip de sauvegarde restent disponibles. Le brief de cette fusion (M0.7) est prêt pour Claude Code dans `missions/M0.7/brief.md`. 🔄 M0.1 a démarré : ton plan pour réorganiser la mémoire est validé. La ROADMAP sera allégée et ne sera plus chargée automatiquement par chaque agent.

- **4 déc. 2026** — Cinq nouvelles missions validées. (1) Mettre de côté une période de test que seul l'auditeur verra. (2) Faire le bilan de l'essai multi-agents. (3) Vérifier la qualité des données, notamment les achats pris pour des ventes. (4) Construire un score « temps réel » qui n'utilise pas le résultat final du marché, sinon le gain de copie mesuré serait faussement bon. (5) Suivre le budget de tokens par mission. Reporté : la recherche de l'écart sur le z-score de profit de l'article.

- **4 déc. 2026** — Tu as validé l'organisation du pilotage. **Chef de projet** : ce chat. Il fait les plans, écrit les briefs et la mémoire commune, et prend les décisions avec toi. **Coordinateur** : la session principale de Claude Code dans VS Code (Sonnet). Il lance les agents, fusionne leur travail et rend compte. **Budget** : 70 % de ta limite hebdo pour les agents, 30 % pour toi et le chat ; le but est de consommer 100 % du quota. **Vérification** : un travail n'est jamais vérifié par son auteur. Le code passe par le relecteur puis par toi, les résultats chiffrés par l'auditeur puis par toi. **Critère de go / no-go** : une mise égale sur chaque opportunité, fausses alertes comprises, doit rapporter au moins 5 %. Ce rendement doit être mesuré net de frais, ramené à l'année, et rester solide selon les périodes, avec un délai de réaction réaliste.

- **4 déc. 2026** — Envois sur GitHub : le chef de projet ou Claude Code peut à nouveau les proposer, mais tu dois les accepter à chaque fois, comme avant l'essai multi-agents. Nouvelle règle 9 sur le tableau blanc, « Git : qui fait quoi ». Chaque mission a sa propre branche ; le chef de projet la fusionne quand les tests passent et que le relecteur est d'accord, et c'est toi qui valides si la mission est critique. Tableau des missions précisé : on recense les méthodes statistiques de détection dans tous les papiers, on cherche de nouveaux papiers, tu choisis avec le chef de projet celles à coder, puis un agent les code et les teste.

- **3 déc. 2026** — Début de la conception de l'architecture des agents, sur un tableau blanc partagé. On y voit qui fait quoi, dans quel ordre et avec quel modèle, ainsi que les règles de mémoire. On y trouve aussi mes désaccords et des questions qui attendent tes réponses. Point relevé : la feuille de route complète est chargée dans chaque agent, ce qui coûte cher en tokens. Elle sera réorganisée (première mission).

- **2 déc. 2026** — Premier bilan du multi-agents : retour au panneau de VS Code, avec des sous-agents pour relire. Sonnet par défaut, Opus pour le difficile. Reste à tester une organisation où les agents avancent seuls.

- **2 déc. 2026** — **Tests manquants ajoutés** au code Mitts & Ofir, sans toucher au code lui-même : on passe de 12 à 26 tests automatiques, et tous donnent le résultat prévu. Ils vérifient les marchés gagnés par NON, les marchés à 50/50 ou pas encore fermés, le filtre « z > 2 » et chaque seuil à sa valeur exacte (10 000 $, 3 acheteurs, 500 $, 48 h, dates de début et de fin). Un agent relecteur a volontairement introduit 16 erreurs dans une copie du code : les tests en ont repéré 15. La seizième ne change en fait pas le résultat, elle n'est donc pas repérable. **Défaut trouvé, pas encore corrigé** : si tous les gros parieurs d'un marché misent exactement la même somme, le code ne peut pas calculer l'indicateur de taille du pari, et le score de la paire reste vide au lieu de valoir un nombre. C'est rare, mais c'est à toi de choisir comment le traiter.

- **2 déc. 2026** — **Premier test du multi-agents** : deux agents ont relu le code Mitts & Ofir et ses tests, sans rien modifier. Les 12 tests passent. Coût : environ 1 $ (12 % de ta limite des 5 heures, en comptant aussi le chat). Ils ont trouvé une piste sérieuse pour l'écart du n°8 du classement de l'article : notre code ne considère un marché comme terminé que si ses prix finaux valent exactement 0 et 1, sinon il compte un profit nul. Ils signalent aussi des cas importants qui ne sont pas encore testés (marchés gagnés par NON, marchés à 50/50, marchés pas encore fermés) et un fichier intermédiaire qui n'est jamais recalculé. Rien n'est corrigé pour l'instant.

- **2 déc. 2026** — Étiquette de sauvegarde envoyée sur GitHub, branche d'essai créée, réglages des agents rangés et enregistrés dans Git. Prochaine étape : installer la commande `claude` pour le terminal, puis faire un premier test avec deux agents qui relisent le code sans rien modifier.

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
