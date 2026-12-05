# Pièges et questions à surveiller (Q1 à Q24)
> Niveau 3 : lu à la demande. Rédacteur : chef de projet (les agents signalent un nouveau piège dans leur rapport). Déplacé de l'ancienne `ROADMAP.md` (§5) le 2026-12-04, sans modification.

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
