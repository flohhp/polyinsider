# Relecture M0.3 étape 3 : `polyinsider.contrats`

Relecteur (Sonnet, neuf), 2026-12-11. Code relu : `src/polyinsider/contrats.py`, `tests/test_donnees_contrats.py`, `docs/contrats.toml`. Tests indépendants : `tests/relecteur/test_contrats_relecture.py` (20 tests verts, 8 `xfail(strict=True)` qui documentent les défauts ci-dessous).

## Points

1. **À corriger** : `trouver` réutilise un Parquet corrompu ou remplacé (`contrats.py:315-323`). Il ne regarde que le manifeste. Scénario : `p.write_bytes(b"n'importe quoi")` avec manifeste intact, et `trouver` renvoie `p`. Un Parquet d'un autre schéma passe aussi. Correction : appeler `verifier(parquet, racine=racine)` (métadonnées seulement, rapide) et renvoyer `None` s'il y a des problèmes. Tests : `test_trouver_refuse_parquet_corrompu`, `test_trouver_refuse_parquet_remplace_par_autre_schema`.

2. **À corriger** : un fichier écrit avec un code non propre bloque la place (`contrats.py:380`). Le manifeste porte `code_propre = false` et l'identifiant ne contient pas ce drapeau. Si le code redevient propre au même commit, `trouver` renvoie `None` (voulu), mais `ecrire` lève `FileExistsError` : il faut que l'utilisateur supprime le fichier à la main. Sur un calcul de 39 minutes, c'est pénible. Avis sur le point douteux de l'auteur : la règle « jamais repris » est bien appliquée, mais le blocage est un défaut de conception. Corrections possibles : (a) quand le code n'est pas propre, écrire sous un autre nom (`<contrat>__<id8>__sale.parquet`) pour ne pas occuper la place du fichier propre ; (b) refuser d'écrire si le code n'est pas propre, sauf paramètre explicite `autoriser_code_non_propre=True`. Il ne faut pas ajouter `code_propre` à l'identifiant sans le dire : la règle de `docs/contrats.toml` (ligne 7) liste les composantes. Test : `test_ecrire_propre_possible_apres_ecriture_sale_au_meme_commit`.

3. **À corriger** : `id_trade` avec hash, `(hash, wallet, cote)`, ignore `condition_id` et `direction` (`contrats.py:213-214`). Brief-conforme, mais deux ordres d'un même wallet, de même côté, dans une même transaction (marchés différents, ou achat et vente) ont le même identifiant. Résultat : doublon de clé dans `fills`, que `verifier(complet=True)` signalera, mais sans solution côté producteur. À faire vérifier par `ingenieur-donnees` sur `users.parquet` (existe-t-il plusieurs lignes `taker` par transaction pour un même wallet ?). Si oui, ajouter `condition_id` et `direction` au hash (décision du chef de projet, car le brief l'impose). Test : `test_id_trade_hash_distingue_les_marches`. Le repli (sans hash) a le même risque quand deux ordres identiques tombent la même seconde.

4. **À corriger (léger)** : `verifier(complet=True)` accepte `+inf` et `-inf` (`contrats.py:463-469`). Seul NaN est contrôlé. `usd_amount = inf` passe (min = 0 seulement), de même `score` et `profit`. Correction : compter `isinf` pour les colonnes float64 comme pour NaN. Test : `test_complet_refuse_infini`.

5. **À corriger (léger)** : `verifier` plante avec un `TypeError` si le manifeste contient `"contrat": ["x"]` (liste non hachable, `contrats.py:491`). La fonction doit renvoyer une liste de problèmes. Correction : `if not isinstance(nom, str) or nom not in contrats`. Test : `test_verifier_manifeste_contrat_non_texte`.

6. **Remarque** : casse des hexadécimaux non normalisée dans `id_trade` (`0xAB` et `0xab` : deux identifiants). La convention Q7 impose le minuscule en amont, mais un oubli de producteur donnerait des doublons invisibles. Soit `.lower()` dans `id_trade` (et `lower()` en SQL), soit vérifier la convention dans `verifier(complet=True)`. Test : `test_id_trade_insensible_a_la_casse_hex`.

7. **Remarque** : la convention « wallet et condition_id en hexadécimal minuscule avec 0x » (Q7) n'est qu'un commentaire de `docs/contrats.toml`, aucun contrôle ne la fait respecter. Idée pour le chef de projet : contrainte `format = "hex0x"` dans le TOML et contrôle dans `verifier`. Je ne modifie pas le fichier.

8. **Remarque** : `empreinte_brute("../x")` accepte un chemin relatif sortant du dépôt (`_relatif`, `contrats.py:37-39` ne contrôle que les chemins absolus). Clé de cache hors dépôt, sans danger immédiat. Test : `test_cache_refuse_chemin_relatif_hors_racine`.

9. **Remarque** : le chaînage D4 s'appuie sur l'identifiant du manifeste, pas sur le contenu du Parquet. Un Parquet remplacé par un autre de même schéma et même nombre de lignes passe `verifier` et `trouver`. C'est le choix du brief ; une empreinte de contenu dans le manifeste (coûteuse sur 3,7 Go) ou au moins la taille du fichier réglerait en partie le point 1. Je recommande d'enregistrer `taille_octets` dans le manifeste et de la comparer.

10. **Remarque** : `ecrire` n'est pas sûr en cas d'écritures concurrentes (contrôle d'existence puis `os.replace` : le second écrit par-dessus le premier). Même nom `.tmp` pour deux processus. À traiter seulement si on lance deux producteurs en parallèle. Même chose pour le cache d'empreintes (lecture, modification, écriture : une mise à jour peut être perdue, sans conséquence grave : elle se recalcule).

11. **Remarque** : le cache d'empreinte ne détecte pas un fichier modifié qui garde exactement la même taille et la même date (copie avec dates conservées). Limite inhérente à D4, à connaître ; le test avec un écart d'une nanoseconde passe.

12. **Remarque** : `read_parquet('<chemin>')` de DuckDB interprète `*`, `?` et `[ ]` comme des jokers (`contrats.py:442`, `528`). Un dépôt placé dans un dossier contenant `[` serait mal lu. Peu probable ; l'auteur utilise `str(parquet)` dans `lire` et `as_posix` dans le contrôle complet (incohérent, sans effet ici).

13. **Remarque** : `identifiant` distingue `1` et `1.0` dans les paramètres (JSON `1` et `1.0`) : un appelant qui passe tantôt un entier, tantôt un flottant recalcule inutilement. Sens sûr (jamais de faux positif), pas de correction demandée. Idem pour NFC/NFD des accents et la casse des chemins Windows (sens sûr).

14. **Remarque** : `trouver` renvoie `None` silencieusement pour un contrat inconnu (faute de frappe) ; une `ValueError` serait plus claire. `ecrire` n'exécute pas `verifier(complet=True)` avant d'écrire (brief : schéma seulement, conforme).

15. **Remarque** : tests de l'auteur. Solides sur l'essentiel (identifiant, canonique, cache, accents, refus d'écraser). Faiblesses : aucun test d'échec pendant l'écriture (atomicité, ajouté dans mes tests), aucun doublon de clé composite avec NULL, `trouver` jamais testé avec un Parquet abîmé, `test_complet_prix_hors_bornes` contient une condition `"2 lignes" not in x` sans objet. Aucun test ne passe avec un code faux de manière évidente.

## Points vérifiés sans défaut
Identifiant canonique (ordre des clés, des entrées, `\` converti), bool/int/str/None distincts ; cache refuse un écart d'une nanoseconde de mtime ; chemin absolu et relatif donnent la même clé ; écriture : un échec pendant le manifeste ou le renommage ne laisse ni `.tmp` ni Parquet orphelin, et on peut recommencer ; `trouver` utilise bien le dernier commit touchant `src/` ou `docs/contrats.toml` (pas HEAD), renvoie `None` si le code est sale, si `code_propre` n'est pas exactement `true`, si le manifeste est absent, illisible ou non-objet ; `complet` détecte doublons (clé composite, y compris avec NULL), vides, chaînes vides, bornes (inclusives), valeurs hors liste, NaN.

## `docs/contrats.toml`
Aucun défaut de syntaxe. Voir le point 7 (convention Q7 non vérifiable). `producteur = "2a / 2d (fiches à créer)"` de `gains_copie` n'est pas un rôle : acceptable pour une esquisse, mais l'étape 4 ne doit pas l'exiger.

## Avis global
Bloquant restant : **non**. Les points 1 à 3 sont à corriger avant le premier usage réel en production (1 et 2 par `ingenieur-donnees` ; 3 demande une vérification des données et une décision du chef de projet avant M1.2). Le contrat `marches` de l'étape 5 (clé `condition_id`, pas d'`id_trade`) n'est pas concerné par le point 3.

## Confirmation (diff 295afa0..0db5a46)

- **Point 1 (trouver et Parquet abîmé) : confirmé.** `trouver` appelle maintenant `verifier(parquet)` avant de lire le manifeste (`contrats.py` après la ligne 318). Tests `test_trouver_refuse_parquet_corrompu` et `..._autre_schema` passent, sans xfail.
- **Point 2 (fichier sale qui bloque la place) : confirmé.** `code_propre` entre dans l'identifiant (argument obligatoire) : un fichier sale et un fichier propre au même commit ont deux noms. Tests : `test_fichier_sale_et_fichier_propre_ont_deux_noms_et_seul_le_propre_est_retrouve`, et `test_manifeste_falsifie_code_propre_true_sur_fichier_sale_non_retrouve` (un manifeste falsifié ne suffit pas : le nom porte l'identifiant « sale »). Cohérence : `trouver` passe `True` en dur, ce qui est correct car il renvoie `None` avant si le code n'est pas propre ; `ecrire` passe la propreté réelle. Aucun défaut introduit. Cet écart avec la règle de `docs/contrats.toml` (ligne 7, liste des composantes de l'identifiant) est à faire acter par le chef de projet, qui devra y ajouter « code propre ».
- **Point 4 (inf) : confirmé.** `isinf` contrôlé, et exclu des comptes min/max (pas de double compte).
- **Point 5 (manifeste mal formé) : confirmé.** `contrat` non texte et `identifiant` non texte renvoient une liste de problèmes.
- **Contrat inconnu dans `trouver` : confirmé** (`ValueError`), test ajouté.
- **Nouveau paramètre** : trois tests d'identifiant adaptés (`True` passé), plus `test_identifiant_depend_de_code_propre`. Aucun test affaibli.
- **Remarque résiduelle** : deux écritures sales successives au même commit avec un code sale différent donnent le même identifiant (même commit, même drapeau) : la seconde lève `FileExistsError`. Acceptable (fichiers sales non citables) ; l'utilisateur peut les supprimer. Restent les points 3 (id_trade), 6 à 14 (remarques), inchangés : 3 xfail dans mes tests (id_trade ×2, chemin relatif `..`).
- **Bloquant restant : non.**

## Relecture id_trade (diff 7b495c0..bc80456, relecteur neuf, 2026-12-11)

Périmètre : `id_trade`, `id_trades_pandas`, `id_trade_sql` (`src/polyinsider/contrats.py:206-260`) et les tests du diff. Décision utilisateur (SHA-256 de « hash|log_index », sans repli) non contestée. Essais faits avec DuckDB et pandas réels ; tests dans `tests/relecteur/test_contrats_relecture.py` (section 6, 14 tests verts, 13 xfail stricts).

**Vérifié sans défaut** : Python, pandas et SQL donnent la même valeur pour hash en majuscules ou minuscules (aucune normalisation des deux côtés), `log_index` 0, négatif, -0.0, `3.0`, `np.int64/int32/uint8/float64`, `Decimal`, `Int64` nullable, colonnes DuckDB DOUBLE/TINYINT/DECIMAL/UBIGINT/BIGINT, et 9007199254740993 (au-delà de 2^53, le détour par DOUBLE ne fausse pas la valeur). NULL, '', NaN, inf, 1.5 (Python, pandas, SQL) : erreur, jamais de NULL silencieux (`CASE ... error()` n'est évalué que sur la ligne fautive, une ligne mauvaise sur trois fait échouer la requête). Pas d'ambiguïté du texte : le `log_index` est un entier placé en dernier, donc (« a|1 », 2) et (« a », 12) ou (« a », « 1|2 ») ne se rencontrent pas. Aucun reste de l'ancienne formule dans `src/` (seul `mitts_ofir.py` utilise `token_amount`, sans lien) ni dans `docs/contrats.toml` (`id_trade` y est juste une colonne string, clé de `fills`). Pas d'appel de `id_trade*` hors du module et des tests ; `scripts/` ne contient que `verif_memoire.py`.

Aucun bloquant. Points :

1. **À corriger** : `np.bool_` n'est pas refusé (`contrats.py:213-226`, `isinstance(valeur, bool)` est faux pour `np.True_`) : `id_trade("0xh", np.True_)` renvoie l'identifiant de `log_index` 1, donc collision silencieuse. Même cause pour une colonne pandas de dtype `boolean` (`id_trades_pandas` renvoie un résultat). Une colonne `bool` classique est, elle, refusée (Python les lit comme `bool`). Test : `test_id_trade_refuse_le_booleen_numpy`, `test_id_trade_pandas_refuse_une_colonne_booleenne_nullable`. Correction : refuser aussi `np.bool_` (`isinstance(valeur, (bool, np.bool_))`) ou n'accepter que `numbers.Integral` et les flottants entiers.

2. **À corriger** : SQL plus permissif que Python (`contrats.py:252`, `CAST(log_index AS DOUBLE)`). Un `log_index` VARCHAR `'3'` ou `'3.0'`, ou BOOLEAN, passe en SQL et donne la valeur de 3 ou de 1, alors que Python lève une erreur. Scénario : une colonne mal typée à la lecture du Parquet donne des identifiants sans erreur côté SQL. Test : `test_id_trade_sql_refuse_booleen_et_texte_comme_python` (3 cas). Correction : tester `typeof(...)` dans l'expression ou documenter que le fragment suppose une colonne numérique.

3. **À corriger (mineur)** : le hash n'est pas contrôlé en type. `id_trade(5, 1)`, `id_trade(b"ab", 1)`, `id_trade(1.5, 1)` et `np.float32("nan")` (qui n'est pas une sous-classe de `float`) sont acceptés et hachés via `f"{...}"` (« nan|1 », « b'ab'|1 »). Test : `test_id_trade_refuse_un_hash_non_texte`. Correction : exiger `isinstance(transaction_hash, str)`.

4. **Remarque** : `pd.NA` comme hash lève `TypeError: boolean value of NA is ambiguous` (`contrats.py:206-208`, `valeur == ""` renvoie NA) au lieu de la `ValueError` claire ; ça atteint `id_trades_pandas` avec une colonne `string[python]` contenant `<NA>`. Une erreur reste levée, donc pas de donnée fausse. Test : `test_id_trade_hash_pd_na_donne_une_valueerror`.

5. **Remarque** : un `log_index` `<NA>` (colonne `Int64`) est refusé mais avec « doit être un entier, reçu <NA> » et non « colonne log_index vide sur N lignes » : le compte des manquants de `id_trades_pandas` ignore `pd.NA`. Test : `test_id_trades_pandas_na_compte_comme_vide`. Le SQL donne le bon message.

6. **Remarque** : un `log_index` > 2^63 ou 1e20 donne un identifiant en Python (entiers Python illimités) et une erreur de conversion en SQL (`CAST AS BIGINT`). Jamais silencieux, et irréaliste (valeurs réelles : < 10^9), mais la même donnée a deux comportements. Test : `test_id_trade_python_refuse_hors_bigint_comme_sql`.

7. **Remarque** : casse hexadécimale (ancien point 6, toujours vrai) : `0xAB` et `0xab` donnent deux identifiants, et il n'y a aucun contrôle de la convention Q7. Si `users.parquet` mélange les casses entre deux sources, les doublons seront invisibles à la clé unique. Test : `test_id_trade_insensible_a_la_casse_hex` (xfail).

8. **Remarque de fond (M1.2)** : `wallet` et `cote` ne font plus partie de l'identifiant. Ça marche si une ligne `fills` est exactement une ligne `taker` (contrôlé sur 9 groupes). Mais `docs/contrats.toml` décrit `fills` comme « toutes adresses confondues » : si des lignes `maker` entraient dans `fills`, elles partageraient (hash, log_index) avec la ligne taker de la même exécution, et `verifier(complet=True)` le signalerait. À garder en tête pour le filtre `role = 'taker'` de M1.2. Cela ne change pas la validité de la décision.

9. **Tests de l'auteur** (`tests/test_donnees_contrats.py`, diff) : solides sur les erreurs (Python, pandas, SQL) et l'égalité Python/SQL. Faiblesses : aucun test ne fixe la valeur absolue de l'identifiant (si on changeait le séparateur ou la troncature dans les trois fonctions à la fois, rien ne casserait : je compare à `hashlib.sha256(b"0xabc|3")` dans mon test) ; `float 3.0`, `numpy`, `Int64` et le très grand `log_index` ne sont pas testés en SQL ; `np.bool_`/`boolean` jamais testés. Pas de test qui passerait avec un code faux de façon évidente, hors le point sur la valeur absolue.

**Tests retirés/réécrits** (ancienne signature à six champs) : `test_id_trade_deterministe_et_independant_des_types_numeriques` et `test_id_trade_familles_h_et_c_distinctes` supprimés (famille de repli disparue), remplacés par `test_id_trade_valeur_de_reference_et_types_numeriques` et `test_id_trade_pas_de_collision_par_concatenation` ; `test_id_trade_hash_distingue_les_marches` supprimé (le défaut était voulu par la décision : le marché ne compte plus, `log_index` le remplace) ; `test_id_trade_insensible_a_la_casse_hex` réécrit pour la nouvelle signature (toujours xfail).

**Avis global : bloquant restant : non.** Les points 1 à 3 sont à corriger avant la production de `fills` (M1.2), par `ingenieur-donnees` ; leurs tests sont des xfail stricts qui passeront au vert à ce moment-là.

## Confirmation id_trade (diff 53634ef..a2dbd94)

- **Point 1 (np.bool_, dtype `boolean`) : confirmé.** `_entier` refuse `np.bool_` ; colonne pandas `boolean` refusée. Test `test_id_trade_refuse_le_booleen_numpy` et `..._pandas_refuse_une_colonne_booleenne_nullable` : xfail retirés, passent.
- **Point 2 (SQL plus permissif) : confirmé.** `typeof(log_index)` doit être entier, FLOAT, DOUBLE ou DECIMAL ; BOOLEAN et VARCHAR sont refusés (`test_id_trade_sql_refuse_booleen_et_texte_comme_python`, 3 cas, xfail retiré).
- **Point 3 (hash non texte) : confirmé** en Python (`isinstance str`, `np.str_` reste accepté) et en SQL (`typeof(hash) = VARCHAR`, BLOB et entier refusés).
- **Points 4, 5 (pd.NA) : confirmés.** `_vide` utilise `pd.isna` : `pd.NA` hash donne la `ValueError` claire, `Int64`/`Float64` avec `<NA>` donnent « vide sur N lignes ». Un tableau ou une liste passés en hash ou en index donne une `ValueError`, pas d'exception sourde.
- **Point 6 (hors BIGINT) : confirmé.** Python refuse hors [-2^63, 2^63-1] (entiers, `np.uint64(2^63)`, `float(2^63)`) ; les bornes -2^63 et 2^63-1 passent et sont égales en SQL ; HUGEINT, DOUBLE 1e20, DECIMAL(38,0) hors plage échouent en SQL. Test renforcé (bornes, SQL) ; xfail retiré.
- **Point 7 (casse hexadécimale)** : non décidé, xfail conservé.

Contrôle des défauts possibles introduits par les nouveaux contrôles : aucune valeur valide refusée. Égalité Python/SQL vérifiée (même valeur, ou erreur des deux côtés) sur BIGINT (y compris 2^63-1 et -2^63 via une vraie colonne), INTEGER 16777217, UTINYINT, UBIGINT 2^63-1, UHUGEINT, FLOAT, DOUBLE (1e18, -2^63), DECIMAL(3,1) et DECIMAL(38,0), colonnes pandas `int64[pyarrow]`, `Float64`, `UInt64`, `Int64`, `np.integer`, `np.str_` pour le hash. Colonnes entièrement vides (None) : erreur dans les deux langages.

Résidus, tous sans effet sur des données réelles :
1. **Remarque** : un DECIMAL avec fraction inférieure à la précision d'un DOUBLE (`3.0000000000000000001::DECIMAL(30,19)`) est accepté en SQL (vaut 3 via le détour DOUBLE) alors que Python (`Decimal`) le refuse. Jamais produit par un Parquet de ce projet. Test `test_id_trade_sql_decimal_non_entier_refuse_comme_python` (xfail strict).
2. **Remarque** : message différent pour des colonnes mal typées en SQL : une colonne `log_index` entièrement NULL non typée ou une colonne hash entièrement None disent « doit être un entier / du texte » et non « vide ». Erreur dans tous les cas.
3. Piège de test : `-9223372036854775808::BIGINT` en littéral SQL échoue au parsing (négation d'un nombre trop grand), pas dans le code ; avec une vraie colonne, la borne passe.

**Bloquant restant : non.** Seul xfail id_trade restant en dehors du point 1 : la casse hexadécimale (décision attendue).
