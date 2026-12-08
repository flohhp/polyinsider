# Quiz M0.1b — réponses brutes des 3 agents Haiku (non corrigées)

Rendu recopié tel quel. La correction est faite par le chef de projet.

## Bloc A (questions 1 à 10)

1. Unité (wallet, marché) plutôt que wallet seul : un initié est informé sur un événement, pas sur tous. Choix inspiré de Mitts & Ofir. Source : ROADMAP.md:15.

2. M1.1 (reformulée le 2026-12-04) ne doit pas extraire des seuils mais recenser, dans tous les papiers, les méthodes statistiques qui signalent un trade potentiellement informé. Pour chaque méthode : statistique, unité étudiée (trade, portefeuille, paire), données nécessaires, validation faite par les auteurs, utilisable en temps réel ou non, page source (papiers scientifiques/<fichier>.pdf p.X). Livrable : reports/M1_1_methodes.md. Sources : ROADMAP.md:92 et ROADMAP.md:48 ; docs/decisions.md:36.

3. Trading réel : phase P5, « hors de France uniquement », avec portefeuille dédié, Session Keys et SecureClient. Chaque ordre doit passer une vérification géographique (P5.2). Sources : ROADMAP.md:23 et ROADMAP.md:121-123 ; règle absolue dans CLAUDE.md (aucun trading réel ni SecureClient avant P5).

4. Avant de modifier src/polyinsider/signals/mitts_ofir.py, lire docs/signaux-mitts-ofir.md (modèle à utiliser, bugs connus). Source : .claude/rules/signaux.md:11.

5. Mitts & Ofir combine 5 signaux en score composite : taille du pari relative au marché ; taille relative aux habitudes du trader ; rentabilité ; timing avant l'événement ; concentration directionnelle. Source : docs/ressources.md:45.

6. Un « Orca » (ACDC, août 2026) est un wallet spécialisé (1 à 2 types de marchés) qui gagne au moins 75 % de ses paris longshot. 556 Orcas, dont 152 sur des marchés militaires ; la moitié font leur premier pari longshot dans les 2 jours suivant la création du compte. Source : docs/ressources.md:46.

7. Le dataset Polymarket-v1 couvre l'exchange CTF v1 du 2022-11-21 au 2026-04-28, et rien sur Protocol V2. Pour les marchés plus récents : la Data API ou un autre indexeur. Source : docs/ressources.md:39 ; voir aussi docs/pieges.md Q6 (deux systèmes de positions).

8. Tout seuil ou méthode tiré d'un papier doit citer le fichier PDF et la page (papiers scientifiques/<fichier>.pdf p.X). Si le seuil n'est pas trouvé, écrire SEUIL INCONNU, sans jamais le deviner. Source : .claude/rules/signaux.md:10.

9. Q13 = biais d'anticipation (look-ahead) : le score « rentabilité » utilise l'issue du marché, donc interdit en temps réel. Il faut séparer strictement les signaux disponibles au moment du trade de ceux disponibles après. Pour M1.7 (score temps réel), cela impose d'exclure tous les signaux qui utilisent le résultat du marché. Sources : docs/pieges.md:24 ; ROADMAP.md:53 (M1.7).

10. P1.4 = M1.2 : statut EN COURS dans la table des missions (ROADMAP.md:51) et dans la liste des tâches (ROADMAP.md:100, « [EN COURS] »). M1.2 consiste à finir Mitts & Ofir en modèle notre_choix et à corriger les bugs connus.

Fichiers ouverts ou parcourus :
- ROADMAP.md (Grep, puis Read lignes 91-92)
- docs/decisions.md (Grep)
- docs/pieges.md (Grep)
- docs/ressources.md (Grep)
- docs/signaux-mitts-ofir.md (Grep, extraits)
- docs/proprietaires.md (Grep, sans résultat utile)
- .claude/rules/signaux.md (Grep)
- CLAUDE.md (déjà fourni dans le contexte, non rouvert)

Remarque de l'agent : les réponses 2 et 8 se recoupent avec des règles déjà visibles dans CLAUDE.md et .claude/rules/ ; je n'ai pas vérifié les lignes de docs/proprietaires.md ni les autres .claude/rules/*.md, faute de lecture dédiée.

## Bloc B (questions 11 à 20)

11. Paquet Python : `src/polyinsider/`. Le nom `polymarket` est déjà pris par le SDK `polymarket-client`, d'où le choix. Source : `docs/ressources.md`, ligne 11.

12. Plus gros gagnants : la route `/v2/biggest-winners`. Source : `docs/ressources.md`, ligne 21 (liste des routes). Limite : le document ne décrit pas son contenu, seul le nom le suggère. `/v2/leaderboard` existe aussi, sans rapport direct. La spec complète est `https://data-api.polymarket.com/v2/openapi.json` (`docs/ressources.md`, ligne 20) ; je ne l'ai pas consultée.

13. Pagination : par curseur. Lire `pagination.next_cursor`, s'arrêter quand il vaut `null`, et utiliser `has_more`. Source : `docs/ressources.md`, ligne 22. Limites de débit : environ 1 000 req / 10 s (Data API), environ 200 req / 10 s (`/v2/trades`) ; en cas de 429, attendre `Retry-After` (ligne 23).

14. Compte rendu : `missions/<ID>/rapport*.md`, rédigé avec le skill `rapport-de-mission`. Source : `CLAUDE.md`, ligne 17. Note : `docs/proprietaires.md` ligne 23 attribue à l'exécutant un dossier `reports/` (un fichier par livrable). Ce n'est pas le même objet, mais le texte ne le dit pas.

15. Non. `docs/decisions.md` appartient au chef de projet (et à l'utilisateur) ; un agent ne le modifie pas. Sources : `docs/proprietaires.md`, ligne 8 ; `CLAUDE.md`, ligne 17 (« Ne modifie pas la mémoire commune ») et règle sur les rapports. `docs/decisions.md` lui-même n'a pas été ouvert.

16. Dans `.claude/` : `.claude/rules/` et `.claude/skills/` sont rédigés par le chef de projet et installés par le coordinateur sur brief validé. Le reste de `.claude/` (hooks, fiches de rôle, réglages) relève du coordinateur, seulement sur brief validé et avec l'utilisateur. Source : `docs/proprietaires.md`, lignes 16 et 17.

17. Branche : `mission/<ID>` (par exemple `mission/M1.5`). Commits : petits commits préfixés par l'ID, format `M1.5: ...`. Source : `CLAUDE.md`, ligne 22.

18. Non. Un agent ne fait pas `git push` de sa propre initiative : `git push` est toujours proposé à l'utilisateur, qui accepte ou refuse. Source : `CLAUDE.md`, ligne 24. Jamais de `--force`, `reset --hard`, `rebase` ou `clean` sans accord (même ligne).

19. Modèle « article » : c'est la version de Mitts & Ofir telle que publiée. La paire est (wallet, marché, token d'issue) et les z négatifs sont ramenés à 0 dans le score. Il sert uniquement à vérifier que le code reproduit l'article. Le modèle par défaut du projet est `notre_choix` (paire = wallet, marché ; achats OUI et NON additionnés ; z négatifs conservés), car le modèle article fait remonter de gros perdants. Sources : `docs/signaux-mitts-ofir.md`, lignes 10 à 12.

20. Cas témoin de faux négatif : Gannon Van Dyke (militaire inculpé, raid Venezuela). ACDC indique qu'il n'est pas un Orca (positions construites progressivement), d'où son usage comme test. C'est une option de la tâche P1.3. Source : `ROADMAP.md`, ligne 99. Voir aussi `docs/pieges.md`, ligne 26 (Q15) sur le biais de sélection des cas connus.

Avertissement de l'agent : le `CLAUDE.md` sur disque diffère de la version fournie dans mon contexte au démarrage (par exemple la ligne 17 dit « Ne modifie pas la mémoire commune », alors que la version en contexte disait « Ne modifie ni ROADMAP.md, ni docs/... »). Les réponses 14, 15 et 17 suivent la version sur disque. Cela vaut la peine d'être vérifié.

Fichiers ouverts ou interrogés (tous par Grep, aucun lu en entier) :
- docs/ressources.md
- docs/proprietaires.md
- docs/signaux-mitts-ofir.md
- docs/pieges.md (résultats uniquement)
- docs/decisions.md (résultats uniquement)
- CLAUDE.md
- ROADMAP.md (résultats uniquement)
- boites/README.md (aucun résultat)
Non ouverts : journal/, missions/, .claude/.

## Bloc C (questions 21 à 30)

21. Score sans les signaux qui utilisent le résultat du marché : la mission M1.7, « Score "temps réel" sans les signaux qui utilisent le résultat du marché », importance Critique, dépend de M1.2. Fichier : ROADMAP.md, ligne 53. Le piège Q13 (docs/pieges.md, ligne 24) explique pourquoi : le score « rentabilité » utilise l'issue du marché, ce qui est interdit en temps réel.

22. Budget hebdomadaire de tokens : objectif 100 % du quota hebdomadaire ; semaine type 70 % pour les agents et 30 % pour l'utilisateur et le chat, qui partagent le même quota. Fichier : docs/decisions.md, ligne 27 (entrée du 2026-12-04). Le suivi par mission est la tâche M9.2 (ROADMAP.md, ligne 72). Il n'y a pas de répartition par rôle.

23. Vérification d'un résultat chiffré (gain, backtest) : jamais par l'auteur ; ce sont l'auditeur de backtest, puis l'utilisateur. Fichier : docs/decisions.md, ligne 28 (entrée du 2026-12-04).

24. Étiquetage des exemples pour le machine learning : on étiquette par le gain de copie, pas par « initié », avec une validation glissante. Fichier : docs/decisions.md, ligne 25. Remarque : « Q24 » dans docs/pieges.md (ligne 39) désigne en fait la sécurité des clés, pas le ML. Le même numéro existe donc pour deux sujets.

25. Choix des méthodes statistiques à coder : le chef de projet avec l'utilisateur. Fichiers : docs/decisions.md, ligne 28 (« Méthodes et décisions : chef de projet avec l'utilisateur ») et ROADMAP.md, ligne 50 (M1.1c, « utilisateur + chef de projet », Critique, dépend de M1.1).

26. Archive d'une mission terminée : dans journal/missions/<ID>/ (niveau 4 de la mémoire). Fichier : docs/decisions.md, ligne 13 (entrée du 2026-12-05). Le journal n'a pas été ouvert.

27. Piège Q20 : Frais, phase P2. Il porte sur les frais taker et le rabais taker, et sur la question de savoir si les frais de gaz sont pris en charge ou non par le relayer. Fichier : docs/pieges.md, ligne 33.

28. Un acteur qui utilise plusieurs adresses : piège Q3, « Un acteur, plusieurs adresses », rattaché à la phase P3 (noté par l'utilisateur). Il est relié à la tâche P3.3, aussi appelée M4.1, « Portefeuilles liés ». Fichiers : docs/pieges.md, ligne 12 ; ROADMAP.md, lignes 68 et 113.

29. Cas Maduro : 3 wallets signalés par Lookonchain. Deux préfixes sont donnés : 0x31a5 (environ 34 k$ misés, environ 410 k$ de gain) et 0xa72D (environ 5,8 k$ misés, environ 75 k$ de gain). Il manque les adresses complètes, qui restent à retrouver, ainsi que l'adresse du troisième wallet, qui n'est pas décrite dans la mémoire. Fichier : ROADMAP.md, ligne 96 (tâche P1.3).

30. Quand une décision touche une tâche de la ROADMAP : la tâche renvoie vers la décision au lieu de la recopier. Fichier : docs/decisions.md, ligne 3 (règle d'en-tête). Le principe « source unique » est aussi énoncé à la ligne 10.

Fichiers ouverts (liste complète) :
- docs/decisions.md (Read)
- docs/pieges.md (Read)
- ROADMAP.md (Read)
- Grep dans ROADMAP.md, docs/*.md et .claude/**/*.md (trouvés mais non ouverts : .claude/skills/brief-de-mission/SKILL.md, .claude/skills/maj-feuilles-de-route/SKILL.md)
