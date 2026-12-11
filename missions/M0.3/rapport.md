# Rapport M0.3 — contrats de données entre thèmes

## 1. Exécutant, date, statut
Coordinateur (Sonnet), avec `ingenieur-donnees` (code) et `relecteur` (relecture), 2026-12-11. Statut : **terminée, en attente de fusion** (accord de l'utilisateur requis). Détails des sous-agents : `missions/M0.3/rapport-contrats-module.md`, `missions/M0.3/relecture.md`.

## 2. Ce qui a été fait
Branche `mission/M0.3`. Avant : commit sur `main` des écritures du chef de projet (d67bc1d), accord de l'utilisateur.
- Étape 0, inventaire : voir section 3.
- Étape 1 : `docs/contrats.toml` copié tel quel du brief (extraction par script, relu par `tomllib`) — d1e1d48.
- Étape 2 : `src/polyinsider/contrats.py` (9 fonctions imposées + `id_trades_pandas`, `id_trade_sql`) et `tests/test_donnees_contrats.py` — 295afa0.
- Étape 3 : relecture (e56e506), corrections (0db5a46), confirmation par le relecteur (fdb6d6e). Aucun point bloquant.
- Étape 4 : `scripts/verif_memoire.py` (+ `tests/test_memoire.py`) : contrôles « Contrats » et « Schémas dupliqués » — abd8bec.
- Étape 5 (accord de l'utilisateur) : `src/polyinsider/data/marches.py` (`uv run python -m polyinsider.data.marches`) — af1ed74 ; rapport — 31159dc.
- Après l'étape 5, sur décision de l'utilisateur : test de `log_index` sur `users.parquet`, puis `id_trade` = (`transaction_hash`, `log_index`) sans repli — bc80456 ; relecture du diff par un relecteur neuf — 53634ef ; corrections — a2dbd94 ; confirmation — 0d6c349. `marches` reproduit avec le code final (voir section 3).
- Briefs des sous-agents : `missions/M0.3/sous-agents/`.

## 3. Résultats chiffrés
**Inventaire (étape 0)**
- `data/processed/` : `mo_fills_agreges.parquet` 3,7 Go, `mo_paires_suspectes_article.parquet` 32 Mo, `mo_paires_suspectes_notre_choix.parquet` 33 Mo, deux journaux `mo_execution*.log`, dossier `duckdb_tmp/` vide. Non touchés (D5).
- `users.parquet` (933 335 553 lignes) : `timestamp`, `block_number`, **`transaction_hash`**, `log_index`, `address`, `role`, `direction`, `usd_amount`, `token_amount`, `price`, `market_id`, `condition_id`, `event_id`, `nonusdc_side`. Donc `id_trade` = (hash de transaction, wallet, cote).
- `markets.parquet` (734 790 lignes) : `closed`, `neg_risk` en entier 0/1 ; `outcome_prices` en **texte** (`"['0', '1']"`) ; `created_at`, `end_date`, `updated_at` en **horodatage avec fuseau** (converties en secondes UTC) ; `condition_id` tous uniques, en minuscules, longueur 66.
- **Test de `log_index`** (9 groupes de lignes répartis de 1 à 937 sur 939, de ~2 000 à 1 048 576 lignes chacun, lecture de 3 à 5 colonnes) : `log_index` jamais vide (0 sur toutes les lignes, lignes `taker` comprises) ; `transaction_hash` jamais vide sur les lignes `taker` ; (`transaction_hash`, `log_index`) unique sur toutes les lignes de chaque groupe (0 doublon) ; 1 seule ligne `taker` par transaction. Les groupes 0 et 938 ne contiennent aucune ligne `taker`. **Limite : échantillon, pas les 933 millions de lignes ; l'unicité sur toutes les données sera contrôlée par `verifier(complet=True)` du fichier `fills` en M1.2.**
- Décision de l'utilisateur sur ce résultat : `id_trade` = SHA-256 (32 hexadécimaux) de « <transaction_hash>|<log_index> », sans solution de repli ; hash ou `log_index` vide, booléen, texte ou hors int64 = erreur claire (Python, pandas, SQL).

**Contrat `marches` produit** : fichier **à citer** `data/processed/donnees/marches/marches__39f543dc.parquet` (37 042 857 octets) et son `.manifest.json`. Identifiant `39f543dc4a6d13dd96781743de1d2e992752f874e576d0a76b411a0d423017a3`, commit du code `a2dbd94` (dernier commit touchant `src/`), `code_propre = true`. Production en 8,3 s ; relance : fichier retrouvé en 1,7 s, aucun nouveau fichier. Le premier fichier (`marches__fb77ee38.*`, code `af1ed74`) est **périmé** : tout commit dans `src/` change l'identifiant, et `id_trade` a changé après lui. Il contient les mêmes données ; il est gardé, **à supprimer sur ton accord** (jamais supprimé sans accord). Empreinte de `markets.parquet` : `591252151d4b0e2d4b0ae51c1a004a8cfc2d3a1f35557bb7851d18f477c9cad7` (cache `data/processed/donnees/empreintes_brutes.json`).
`verifier(complet=True)` = 0 problème (relancé par le coordinateur). Comptes (vérifiés par requête indépendante) :

| | Marchés |
|---|---|
| Total | 734 790 |
| Fermés | 684 077 |
| Résolus (paiements exactement 0 et 1) | 581 241 |
| Fermés non résolus (bug B1) | 102 836 |

Fermés non résolus, paiements token1/token2 les plus fréquents : 0,5/0,5 → 32 071 ; 0,0005/0,9995 → 21 894 ; 0,9995/0,0005 → 13 227 ; 0,505/0,495 → 5 756 ; 0,495/0,505 → 2 240. Paiements illisibles (NULL) parmi les fermés : 175 (comptés dans les non résolus). `neg_risk` vide : 0. `ts_creation` vide : 0. `ts_information_publique` vide partout (aucune source, piège Q12).

## 4. Tests
`uv run pytest` : **247 passed, 4 xfailed** (dernier commit 0d6c349). Les 4 xfailed : 3 tests du relecteur qui documentent des défauts non corrigés (casse hexadécimale de `id_trade`, DECIMAL à fraction minuscule en SQL, chemin relatif `..`) et 1 qui existait déjà. `uv run python scripts/verif_memoire.py` : 0 problème.

## 5. Écarts au brief et imprévus
- **Version du code dans l'identifiant** (décision de l'utilisateur) : le brief disait `git rev-parse HEAD` ; on utilise le **dernier commit qui a touché `src/` ou `docs/contrats.toml`**. Raison : tout commit change HEAD et ferait refaire un calcul de 39 min ; inversement, du code non commité ne changeait pas l'identifiant (risque de cache périmé, comme B5).
- `trouver` renvoie `None` si le code n'est pas propre aujourd'hui, et **ne reprend jamais un manifeste `code_propre = false`**, même si le code est redevenu propre (test dédié ; demande de l'utilisateur).
- **`code_propre` entre dans l'identifiant** (décision de l'utilisateur après la relecture) : un fichier écrit avec du code non propre et le même calcul avec du code propre ont deux noms et coexistent (sinon `ecrire` bloquait sur un fichier à supprimer à la main). La règle de `docs/contrats.toml` (ligne 7, composantes de l'identifiant) doit être mise à jour par le chef de projet.
- `trouver` vérifie aussi le Parquet (`verifier` sans `complet`) ; contrat inconnu = `ValueError` ; `verifier` ne plante plus sur un manifeste mal formé ; `inf` / `-inf` détectés par `complet`.
- Plus strict que le brief : NaN refusé dans toute colonne float64 ; chaîne vide comptée comme vide dans une colonne string non nullable.
- Comportement à connaître : un NaN pandas devient NULL dans DuckDB ; une colonne pandas entièrement vide est typée NULL et refusée (caster en `string`) ; des colonnes dans un autre ordre sont réordonnées.
- Contrôle automatique (étape 4) : le point « aucun autre fichier de `src/` ne déclare de schéma » est une recherche simple (`"colonne": "type"` sur une ligne) ; elle ne voit pas un schéma écrit autrement. Pas jugée trop fragile pour être gardée. Le contrat `gains_copie` (esquisse) n'exige pas de rôle producteur.
- **`id_trade`** : le brief imposait (hash, wallet, cote). La relecture a montré que cette clé ignore `condition_id` et `direction` ; après le test de `log_index` (section 3), l'utilisateur a décidé (hash, `log_index`) sans repli. Conséquences : `wallet` et `cote` ne comptent plus dans l'identifiant ; si des lignes `maker` entraient dans `fills`, elles auraient le même couple que la ligne `taker` de leur transaction, ce que la vérification complète signalerait : **le filtre `role = 'taker'` doit rester en tête de la production de `fills`**. Corrections de la relecture : `np.bool_` et dtype pandas `boolean` refusés comme `log_index` ; SQL aligné sur Python (pas de cast DOUBLE implicite) ; hash non texte refusé ; `pd.NA` et `Int64` avec vides en erreur claire ; `log_index` hors int64 refusé.
- Deux écarts mineurs connus, non corrigés : un DECIMAL à fraction minuscule (3,0000000000000000001) est accepté en SQL où il vaut 3, refusé en Python ; une colonne entièrement vide donne « doit être un entier » au lieu de « vide » (erreur dans tous les cas).
- Une 2e exécution avec un code sale **identique** lève `FileExistsError` (voulu).
- Le brief disait « données nettoyées dans `data/processed/` » : le fichier `empreintes_brutes.json` y est aussi (D4).

## 6. Faits nouveaux
- DuckDB 2.0.1 a `sha256()` ; ses relations n'ont plus `fetchone()` (utiliser `.fetchall()`). Vérifié par les tests.
- `markets.parquet` : 102 836 marchés fermés non résolus sur 684 077 (15 %), dont 32 071 à 0,5/0,5 (vérifié par requête, ce rapport). Source : `data/processed/donnees/marches/`.
- `users.parquet` : sur 9 groupes de lignes répartis, `log_index` est toujours renseigné et (`transaction_hash`, `log_index`) est unique (statut : vérifié sur échantillon seulement, par le coordinateur, requête DuckDB du 2026-12-11). Le contrôle `complet` (clé unique) de `fills` en M1.2 le vérifiera sur toutes les données.

## Pour le chef de projet (mémoire commune à mettre à jour ; je n'ai modifié aucun de ces fichiers)
- `CLAUDE.md` : ajouter « Formats des données échangées → `docs/contrats.toml` » dans « Où trouver quoi ».
- `docs/contrats.toml` : ligne 7 (identifiant), ajouter « code propre » aux composantes, et préciser « dernier commit touchant `src/` ou `docs/contrats.toml` » ; le champ `producteur` de `gains_copie` n'est pas un rôle (accepté pour une esquisse).
- `docs/proprietaires.md` : ligne `data/processed/` (producteur désigné par le contrat : `donnees/` → `ingenieur-donnees`, `signaux/` → `ingenieur-signaux`) ; `scripts/verif_memoire.py` contrôle maintenant ce point.
- `docs/architecture.md`, « Échanges de données » : noms des contrats `fills`, `marches`, `paires_suspectes`, `trades_suspects`, `gains_copie` (esquisse).
- `.claude/rules/donnees.md` et `.claude/rules/signaux.md` : écrire et lire par `polyinsider.contrats` (`trouver` avant de calculer, `ecrire`, `verifier`, `lire`).
- `docs/signaux-mitts-ofir.md` : B5 (cache périmé) corrigé par `trouver` quand `mo_*` sera branché ; migration des fichiers `mo_*` dans M1.2 ; fichier `mo_fills_agreges.parquet` sans `transaction_hash` donc à régénérer pour produire `fills`.
- `docs/pieges.md` : Q1 (les lignes `taker` sont identifiées par (`transaction_hash`, `log_index`)) ; Q9 : `fills` est la base du prix après trade.
- `docs/contrats.toml`, commentaire de `trades_suspects.id_trade` et de `fills.id_trade` : préciser « SHA-256 de (`transaction_hash`, `log_index`) » ; `fills` aura besoin de ces deux colonnes en entrée de production.
- `ROADMAP.md` : M0.3 → à fusionner puis « Fait » ; M1.2 devra produire `fills` et `paires_suspectes` ; M2.1 figera `gains_copie`.

## 7. Fichiers lus
`missions/M0.3/brief.md`, `boites/README.md`, `boites/coordinateur.md`, `docs/proprietaires.md`, `docs/pieges.md`, `docs/architecture.md`, `.claude/zones.toml`, `.claude/rules/donnees.md` et `signaux.md`, `.claude/agents/ingenieur-donnees.md` et `relecteur.md`, skills `brief-de-mission`, `fin-de-session`, `rapport-de-mission`, `src/polyinsider/signals/mitts_ofir.py` (lecture seule), `scripts/verif_memoire.py`, `tests/test_memoire.py`, `pyproject.toml`. Données : métadonnées de `users.parquet`, `markets.parquet`, un groupe de lignes de `users.parquet`.

## 8. Questions ouvertes
1. Casse hexadécimale : `id_trade` ne normalise pas la casse du hash (`0xAB` ≠ `0xab`). Les hashs de `users.parquet` sont-ils tous en minuscules (convention Q7) ? À vérifier à la production de `fills` (xfail du relecteur laissé en place).
2. Supprimer l'ancien fichier `marches__fb77ee38.*` (périmé, section 3) ?
3. Empreinte de `users.parquet` (51,5 Go) : non lancée (⏸ facultatif de l'étape 5) ; nécessaire avant de produire `fills` en M1.2.
4. Remarques mineures de la relecture non traitées (chemin `..` dans `empreinte_brute`, écritures concurrentes, jokers DuckDB dans les chemins, convention Q7 seulement en commentaire dans `contrats.toml`) : liste dans `missions/M0.3/relecture.md`.
5. Fusion dans `main`, push et suppression de la branche : accord de l'utilisateur.
