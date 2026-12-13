# Pièges et questions à surveiller
> Niveau 3. Un nouveau piège se signale dans le rapport de mission ; le chef de projet l'ajoute ici.

Format : `Qn` [OUVERTE | TRAITEE | NON APPLICABLE] **titre** — phase(s) concernée(s). Description, puis piste.

### Données et mécanique on-chain
- `Q1` [OUVERTE] **Agrégation des fills (aggregate fill filter)** — P1. Un seul ordre taker peut être exécuté contre plusieurs makers et générer plusieurs événements `OrderFilled` dans la même transaction (plus un `OrdersMatched`). Compter chaque fill comme un trade séparé fausse la taille des paris, le nombre de trades et le timing, et peut compter deux fois le volume (côté maker et côté taker). Piste : agréger par (tx hash, taker, token), utiliser `OrdersMatched` comme référence côté taker, et vérifier la méthode utilisée par chaque papier.
  - Résultat du 2026-11-30 : dans users.parquet (dataset wilsonwangwang/Polymarket_data_fixed), les lignes `role='taker'` SONT les aggregate fills (1 par transaction, quantité = somme des fills makers dans 99,9 % des cas, prix = moyenne pondérée). 
  - Mitts & Ofir (p.61, notes 350-352) ne gardent que celles-ci : les fills makers sont exclus.
  - Une ligne taker est identifiée par (`transaction_hash`, `log_index`) : unique sur un échantillon de 9 groupes de lignes (M0.3), à confirmer sur toutes les données par la vérification complète du contrat `fills` (M1.2).
  - Statut : traité pour Mitts & Ofir ; méthode des autres papiers à vérifier dans M1.1.
- `Q2` [OUVERTE] **Sens du trade mal classé** — P1. Le papier Polymarket-v1 montre que la classification acheteur / vendeur et maker / taker est souvent erronée, ce qui biaise les mesures d'informed trading. Lire sa méthode de correction avant d'utiliser le dataset.
- `Q3` [OUVERTE] **Un acteur, plusieurs adresses** — P3 (noté par l'utilisateur). Les initiés peuvent répartir leurs paris sur plusieurs wallets (ex. les 3 wallets Maduro). Il faudra relier les adresses : même source de financement, transferts entre elles, retraits vers la même adresse, timing quasi simultané, mêmes marchés. Conséquence : l'analyse par wallet seul sous-estime la taille réelle et la concentration.
- `Q4` [OUVERTE] **Wallet proxy vs EOA** — P1. Sur Polymarket, l'utilisateur trade via un proxy wallet / deposit wallet distinct de son adresse de signature (EOA). Bien distinguer les deux pour l'âge du wallet et l'origine des fonds.
- `Q5` [OUVERTE] **Marchés neg-risk et conversions** — P1. Dans un événement à plusieurs issues, acheter NON sur une issue équivaut à acheter OUI sur les autres ; les conversions, splits et merges créent des positions sans trade sur le carnet. Ne pas les confondre avec des achats directionnels.
- `Q6` [OUVERTE] **Deux systèmes de positions (CTF v1 / Protocol V2)** — P1/P3. Utiliser le champ `version` de Gamma ; couverture de Polymarket-v1 : `docs/ressources.md`. Migration des positions v1 → v2 à suivre (`PositionMigrated`, etc.).
- `Q7` [OUVERTE] **Unités** — P1. Prix entre 0 et 1 ; USDC à 6 décimales on-chain ; horodatages en UTC ; prix en `Decimal` dans le SDK.
- `Q8` [OUVERTE] **Trous et retards dans les données** — toutes phases. Des datasets communautaires (ex. HuggingFace SII-WANGZJ) ont des trous de plusieurs heures à plusieurs jours dans `OrderFilled`. Contrôler la continuité temporelle de toute source ; recouper avec Dune sur un échantillon. Data API : vérifier `/v2/status` (fraîcheur).
- `Q9` [OUVERTE] **Historique de prix grossier** — P2. `/v2/prices-history` : 1 min garanti sur 7 jours seulement ; avant juillet 2026, seulement des points à 3 h / 12 h. Reconstruire le prix à partir des trades (contrat `fills` de `docs/contrats.toml`).
- `Q10` [OUVERTE] **Ordres non visibles** — P4. Le carnet CLOB est hors chaîne : on ne voit on-chain que les ordres exécutés, pas les ordres posés ou annulés. Le temps réel du carnet passe par le WebSocket.

### Méthodologie statistique
- `Q11` [OUVERTE] **Chance vs information** — P1/P3. Sur des milliers de wallets, beaucoup gagnent des longshots par hasard. Il faut une base de comparaison (taux de réussite longshot global ≈ 14 % selon ACDC) et une correction pour tests multiples.
- `Q12` [OUVERTE] **Horodatage de l'information publique** — P1/P2. Le signal « timing » doit se mesurer par rapport au moment où l'information devient publique, pas à la résolution du marché (qui peut venir bien plus tard). Voir ForeSightFlow pour l'horodatage d'événement.
- `Q13` [OUVERTE] **Biais d'anticipation (look-ahead)** — P3/P4. Le score « rentabilité » utilise l'issue du marché : interdit en temps réel. Séparer strictement les signaux disponibles au moment du trade de ceux disponibles après.
- `Q14` [OUVERTE] **Wash trading** — P1/P3 (noté par l'utilisateur). Achats et ventes du même actif (souvent entre wallets liés) pour créer du faux volume. Peut gonfler les signaux de taille. Piste : détecter les allers-retours rapides et les contreparties récurrentes.
- `Q15` [OUVERTE] **Biais de sélection des cas connus** — P1. Les cas Maduro / Iran / Axiom sont célèbres car spectaculaires. Un filtre calibré uniquement sur eux risque de rater les initiés discrets (ex. cas Van Dyke, tâche P1.3 de `ROADMAP.md`).
- `Q16` [OUVERTE] **Hétérogénéité des catégories** — P3. Politique, sport, crypto, culture ont des mécanismes d'information différents ; un score unique pour toute la plateforme peut être trompeur. Envisager des seuils par catégorie.
- `Q17` [OUVERTE] **Market makers et arbitrageurs** — P1. Gros volumes et bonnes performances sans information privilégiée. Les exclure ou les identifier (beaucoup de marchés, positions des deux côtés).

### Stratégie de copie et exécution
- `Q18` [OUVERTE] **Concurrence des bots** — P2/P4. Les trades suspects sont déjà copiés par des bots et baleines (ACDC). Mesurer le prix restant après leur passage.
- `Q19` [OUVERTE] **Liquidité et impact** — P2/P4. Marchés de niche peu profonds : l'ordre du copieur déplace le prix. Modéliser l'impact.
- `Q20` [OUVERTE] **Frais** — P2. Frais taker et rabais taker ; frais de gaz pris en charge ou non par le relayer.
- `Q21` [OUVERTE] **Risque de résolution** — P2/P5. Litiges et résolutions contestées (oracle UMA), délais de résolution, capital immobilisé.

### Opérationnel, juridique, sécurité
- `Q22` [OUVERTE] **Accès depuis la France** — toutes phases. Blocage Bitdefender / ANJ (conduite à tenir : `CLAUDE.md`). Le trading depuis la France est en close-only (on peut seulement fermer des positions).
- `Q23` [OUVERTE] **Cadre légal** — P5. Copier des trades publics est légal selon ACDC ; le trading sur information privilégiée ne l'est pas. Le statut juridique du trading sur Polymarket dépend du pays de résidence ; à vérifier avant P5.
- `Q24` [OUVERTE] **Sécurité des clés** — P5. Règle : `CLAUDE.md` (règles absolues) ; mise en œuvre en P5.1.
- `Q25` [TRAITEE] **`uv run --active` écrit dans l'environnement actif** — toutes phases. Le 2026-12-10, `VIRTUAL_ENV` pointait sur l'Anaconda de l'utilisateur : uv y a désinstallé 44 paquets et en a installé 67. Cause corrigée le 2026-12-11 (VS Code active désormais le `.venv` du projet) ; l'option reste interdite.
- `Q26` [OUVERTE] **Hook `SubagentStop` non bloquant** — toutes phases. En M0.2, le code 2 du hook de fin de session n'a jamais fait continuer un sous-agent lancé en arrière-plan (4 essais) ; seul son signalement dans la boîte du coordinateur fonctionne. Piste : tester en avant-plan, peut-être lié au réglage `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS` de `.claude/settings.json` (test non prévu pour l'instant).
- `Q27` [OUVERTE] **Casse hexadécimale des hashs** — P1. `id_trade` ne normalise pas la casse du hash de transaction (`0xAB` ≠ `0xab`). Piste : vérifier à la production de `fills` (M1.2) que tous les hashs sont en minuscules (convention Q7), sinon les y mettre avant le calcul de `id_trade`.
- `Q28` [OUVERTE] **Réglages par défaut de /v2/trades** — P1/P2. `taker_only` vrai par défaut (côté maker absent), `filter_amount` = 0,01 par défaut (0 ne désactive pas le filtre), fenêtre de 3 ans, aucun identifiant autre que `transaction_hash`. Noms en snake_case, différents de l'ancienne route `/trades` du SDK. Piste : fixer explicitement ces paramètres dans M1.6 et comparer à Polymarket-v1.
- `Q29` [OUVERTE] **Curseur lié aux filtres** — toutes phases. `offset` provoque une erreur 400 ; chaque page doit renvoyer exactement les mêmes filtres, sinon erreur 400. Géré par `polyinsider.api`.
- `Q30` [OUVERTE] **/v2/biggest-winners n'est pas un historique** — P1. Classement limité (top par fenêtre), dernières 24 h par défaut. Ne sert pas à retrouver les cas connus (P1.3) : passer par /v2/trades filtrée sur le marché.
- `Q31` [OUVERTE] **Cache figé** — toutes phases. Une réponse en cache est une photo datée (`recu_le`) : juste pour un marché fermé et résolu, mais pas pour l'historique d'un wallet qui continue de trader, un classement, ou un marché contesté (Q21). Utiliser `rafraichir=True` ou `duree_max_s` dans ces cas.
