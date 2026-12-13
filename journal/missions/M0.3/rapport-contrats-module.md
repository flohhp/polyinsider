# Rapport M0.3 étape 2 — module `polyinsider.contrats`

1. **Exécutant** : ingenieur-donnees (Sonnet), 2026-12-11. Statut : terminée.

2. **Fait** : `src/polyinsider/contrats.py` (9 fonctions imposées + `id_trade_sql`, `id_trades_pandas`) et `tests/test_donnees_contrats.py`. Commit : `M0.3: module contrats`.

3. **Résultats** : 32 tests du module ; aucun accès à `data/raw/`, aucun réseau, aucune dépendance ajoutée.

4. **Tests** : `uv run pytest` -> 110 passed, 1 xfailed (le xfail existait déjà).

5. **Écarts et points douteux**
   - `id_trade` : (hash, wallet, cote) si hash non vide, sinon (wallet, condition_id, cote, direction, ts, token_amount), joints par `|` avec un préfixe `h` ou `c` (les deux familles ne collisionnent pas). `token_amount` entre dans le hash en millionièmes entiers (`floor(x*1e6+0.5)`) : le texte d'un float diffère entre Python et DuckDB (`1e+16` / `1e16`), un entier non. Python = DuckDB vérifié par test (hash présent, absent, vide). Les champs ne doivent pas être NULL (erreur en Python ; en SQL `concat_ws` ignorerait un NULL : contrôler en amont). Le choix (hash, wallet, cote) est celui du brief.
   - Collision possible : l'identifiant ne contient pas `code_propre`. Un fichier écrit avec un code non propre, puis code redevenu propre au même commit, donne le même identifiant : `trouver` renvoie `None` (voulu), mais `ecrire` refuse d'écraser (voulu aussi) et demande à l'utilisateur de supprimer le fichier. À valider.
   - Colonnes envoyées dans un autre ordre : acceptées, réordonnées selon le contrat.
   - NaN contrôlé dans toute colonne float64 (nullable ou non), plus strict que le brief. Chaîne vide `''` comptée comme vide dans une colonne string non nullable.
   - DuckDB 2.0.1 convertit les NaN pandas en NULL (`from_df`) : un NaN pandas est donc vu comme vide, pas comme NaN. Le NaN pur ne vient que d'une relation DuckDB.
   - Une colonne pandas entièrement vide d'type objet est typée `NULL` et refusée (à caster en `string`).
   - Les relations DuckDB 2.0.1 n'ont plus `fetchone()` : utiliser `.fetchall()[0][0]`. `lire` renvoie une relation sur une connexion propre.
   - `verifier(complet=True)` ne lance les contrôles de contenu que si les contrôles de métadonnées sont passés.
   - Un `ecrire` interrompu après le renommage du Parquet supprime ce Parquet s'il n'a pas de manifeste.
   - Non fait : rien du brief.

6. **Faits nouveaux** (vérifiés par les tests) : DuckDB 2.0.1 a `sha256()` ; ses relations n'ont plus `fetchone`.

7. **Fichiers lus** : brief du sous-agent, `missions/M0.3/brief.md`, `docs/contrats.toml`, `.claude/zones.toml`, `.claude/rules/donnees.md`, `docs/pieges.md` (Q7), `pyproject.toml`.

8. **Questions ouvertes** : point « collision » ci-dessus ; faut-il faire entrer `code_propre` dans l'identifiant ? L'échantillon `users.parquet` (une ligne `taker` par transaction) n'a pas été revérifié ici.

## Corrections après relecture (2026-12-11)

Fait, dans `src/polyinsider/contrats.py` et `tests/test_donnees_contrats.py` :
1. **Décision de l'utilisateur** : `code_propre` entre dans l'identifiant (`identifiant(contrat, version, parametres, entrees, commit, code_propre)`, paramètre obligatoire, sans valeur par défaut pour ne pas l'oublier). `ecrire` l'utilise avec la propreté réelle, `trouver` avec `True` (et renvoie `None` si le code est sale aujourd'hui). Un fichier sale et un fichier propre du même calcul ont des noms différents et coexistent ; `trouver` ne reprend toujours jamais un manifeste `code_propre = false`. Tests : `test_ecriture_sale_puis_propre_coexistent` (nouveau), test du fichier sale adapté (plus de blocage).
2. `trouver` appelle `verifier(parquet)` (métadonnées) et renvoie `None` au moindre problème (Parquet corrompu ou schéma remplacé).
3. `verifier(complet=True)` signale `+inf` / `-inf` dans les colonnes float64 (un infini n'est pas compté en plus dans min/max).
4. `verifier` ne plante plus sur un manifeste mal formé (`contrat`, `identifiant` non texte ; version ou nombre de lignes de type étrange) : il renvoie un problème.
5. `trouver` avec un contrat inconnu lève `ValueError`.
Non faits, comme demandé : casse hexadécimale, `../x`, concurrence, jokers DuckDB, `id_trade` (point 3 de la relecture, au coordinateur).

**Tests** : `uv run pytest` -> 8 failed, 138 passed, 4 xfailed. Les 8 échecs sont tous dans `tests/relecteur/test_contrats_relecture.py` (non modifié) :
- 5 `xfail(strict)` qui passent maintenant (XPASS strict) : `test_complet_refuse_infini`, `test_verifier_manifeste_contrat_non_texte`, `test_trouver_refuse_parquet_corrompu`, `test_trouver_refuse_parquet_remplace_par_autre_schema`, `test_ecrire_propre_possible_apres_ecriture_sale_au_meme_commit` : le relecteur doit retirer leur `xfail`.
- 3 tests appellent `identifiant(...)` avec 5 arguments (`test_identifiant_ordre_cles_imbriquees_et_chemins_windows`, `test_identifiant_distingue_bool_int_str_et_none`, `test_identifiant_sensible_a_empreinte_type_et_commit`) : TypeError, à adapter (ajouter `code_propre`).
Tous les tests de `tests/test_donnees_contrats.py` passent.

## Étape 5 — contrat `marches` produit depuis `data/raw/markets.parquet`

Code : `src/polyinsider/data/marches.py` (`uv run python -m polyinsider.data.marches`), tests `tests/test_donnees_marches.py` (3 tests), commités avant la production (`M0.3: production du contrat marches`). `uv run pytest` : 162 passed, 4 xfailed. Aucun fichier non commité dans `src/` ni `docs/contrats.toml` au moment de la production.

**Production** (aucune lecture de `users.parquet`, rien hors `data/processed/donnees/`) :
- Empreinte de `markets.parquet` écrite dans `data/processed/donnees/empreintes_brutes.json` : `591252151d4b0e2d...c9cad7`.
- 1re commande : 14,6 s (18 s avec le démarrage), fichier produit, `verifier(complet=True)` -> **0 problème**.
- 2e commande identique : « retrouvé sans recalcul », 1,1 s (dont la vérification complète), toujours 3 fichiers dans `data/processed/donnees/` (aucun nouveau).
- Fichiers : `data/processed/donnees/marches/marches__fb77ee38.parquet` (37 042 857 octets) et `marches__fb77ee38.manifest.json` ; cache `empreintes_brutes.json` (183 octets).
- Identifiant : `fb77ee38b18efc7700e98578920a262c623d600c609cb91df098ed209bab9bfe` ; commit du code `af1ed74a04d920f7fc7522694e312d970cd62708` ; `code_propre = true` ; 734 790 lignes.

**Comptes**
- Marchés : 734 790 ; fermés : 684 077 ; résolus (paiements exactement 0/1, somme 1) : 581 241 ; fermés non résolus : 102 836 (bug B1).
- Fermés non résolus, paiements les plus fréquents (token1/token2) : 0,5/0,5 : 32 071 ; 0,0005/0,9995 : 21 894 ; 0,9995/0,0005 : 13 227 ; 0,505/0,495 : 5 756 ; 0,495/0,505 : 2 240 ; 0,1/0,9 : 878 ; 0,005/0,995 : 761 ; 0,9/0,1 : 686.
- Paiements NULL (illisibles) parmi les fermés : 175 (ils sont aussi dans les « non résolus »).
- Non calculé : nombre de `neg_risk` vides (ma requête de comptage était mal écrite) ; la vérification complète n'a rien signalé.

**Choix** : `ferme = (closed = 1) IS TRUE` (closed vide -> faux) ; `ts_*` = `floor(epoch(...))` (indépendant du fuseau Europe/Paris de la session) ; `resolu` suit `charger_resolutions` (même règle). Relancer avec un code non propre : `ecrire` lève `FileExistsError` à la 2e exécution (même identifiant sale, pas d'écrasement) ; voulu.

## id_trade (hash, log_index)

Décision de l'utilisateur, après test de `log_index` sur 9 groupes de lignes de `users.parquet` : `log_index` n'est jamais vide (y compris sur les lignes `taker`), (`transaction_hash`, `log_index`) est unique, 0 doublon. Nouvelle règle, sans repli : `id_trade` = SHA-256 (32 hex) de `"<transaction_hash>|<log_index>"`. Cela corrige aussi le point 3 de la relecture (deux ordres d'un même wallet dans une transaction ne se confondent plus) ; wallet et cote ne comptent plus.

Dans `src/polyinsider/contrats.py` : `id_trade(transaction_hash, log_index)`, `id_trades_pandas(df)`, `id_trade_sql(transaction_hash="transaction_hash", log_index="log_index")`. Supprimés : la formule de repli, `_unites_millionniemes`, les paramètres wallet, cote, condition_id, direction, ts, token_amount.
- Erreurs claires : hash vide (None, NaN, `''`) ou `log_index` vide (None, NaN) -> `ValueError` ; en pandas, le message donne la colonne et le nombre de lignes (« transaction_hash vide sur 2 lignes ») ; en SQL, `error('...')` dans un `CASE` fait échouer la requête. `log_index` doit être entier : un booléen, un texte ou un flottant non entier est refusé (un flottant entier comme `3.0`, produit par pandas quand la colonne a des vides, est accepté et vaut `3`).
- Tests (`tests/test_donnees_contrats.py`) : Python = DuckDB (colonnes par défaut et personnalisées), sensibilité au hash et au `log_index`, wallet et cote sans effet, erreurs Python / pandas / SQL.

**Tests** : `uv run pytest` -> 173 passed, 4 xfailed, 2 failed. Les 2 échecs sont dans `tests/relecteur/test_contrats_relecture.py` (non modifié), à cause de l'ancienne signature : `test_id_trade_deterministe_et_independant_des_types_numeriques` et `test_id_trade_familles_h_et_c_distinctes` (TypeError). Les xfail strict `test_id_trade_hash_distingue_les_marches` et `test_id_trade_insensible_a_la_casse_hex` restent « xfail » mais seulement parce qu'ils appellent l'ancienne signature (TypeError) : le relecteur doit les réécrire. Casse hexadécimale non normalisée (non demandé). `marches` non reproduit : le changement de `src/` change l'identifiant, la production sera refaite après la relecture.

## id_trade : corrections après la relecture (hash, log_index)

Faites dans `src/polyinsider/contrats.py` et `tests/test_donnees_contrats.py` (le module importe maintenant `numpy` et `pandas`, déjà dépendances du projet) :
1. `np.bool_`, `np.False_`, bool Python et dtype pandas `boolean` refusés comme `log_index` (aucun booléen ne donne plus l'identifiant du `log_index` 1).
2. `id_trade_sql` refuse comme Python : `log_index` de type texte ou booléen (contrôle `typeof` par liste blanche : entiers, FLOAT, DOUBLE, DECIMAL), non entier, hors plage int64 (`TRY_CAST(... AS BIGINT)`), vide ; plus de cast DOUBLE implicite pour la valeur (le DOUBLE ne sert qu'aux tests NaN et non entier ; la valeur hachée est le `BIGINT`). Valeurs valides identiques à Python : 0, négatif, 3.0, DECIMAL, jusqu'à 2^63-1.
3. Le hash doit être du texte non vide : `5`, `bytes`, flottants, `np.float32("nan")` refusés par `ValueError` claire en Python et pandas ; en SQL, une colonne non VARCHAR échoue avec « transaction_hash doit être du texte (VARCHAR) ».
4. `pd.NA` (hash ou `log_index`) donne la `ValueError` « vide » ; une colonne `Int64` avec `<NA>` donne « log_index vide sur N lignes » ; `log_index` hors int64 refusé aussi en Python.
5. Casse hexadécimale non normalisée (non décidé par l'utilisateur) : le xfail du relecteur reste xfail.
6. Tests : valeurs absolues en dur (4 couples calculés indépendamment avec hashlib, vérifiés en Python, SQL et pandas ; un changement de séparateur ou de troncature les casse), `3.0`, types numpy, `Int64`, 2^63-1 en SQL, et les refus ci-dessus.

**Tests** : `uv run pytest` -> 235 passed, 3 xfailed, 12 failed. Les 12 échecs sont tous des `xfail(strict)` du relecteur qui passent maintenant (XPASS), dans `tests/relecteur/test_contrats_relecture.py`, à retirer par le relecteur (fichier non modifié) :
- `test_id_trade_refuse_le_booleen_numpy`
- `test_id_trade_pandas_refuse_une_colonne_booleenne_nullable`
- `test_id_trade_sql_refuse_booleen_et_texte_comme_python` (3 cas : `true`, `'3'`, `'3.0'`)
- `test_id_trade_refuse_un_hash_non_texte` (4 cas)
- `test_id_trade_hash_pd_na_donne_une_valueerror`
- `test_id_trades_pandas_na_compte_comme_vide`
- `test_id_trade_python_refuse_hors_bigint_comme_sql`

`marches` n'a pas été reproduit (l'identifiant change avec `src/`).
