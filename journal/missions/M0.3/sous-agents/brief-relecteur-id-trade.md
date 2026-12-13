# Brief sous-agent — M0.3 : relecture du changement `id_trade` (hash, log_index)

- Rédigé par : coordinateur, 2026-12-11. Exécutant : `relecteur` **neuf** (tu n'as relu ni écrit ce module). Branche `mission/M0.3`. Mission critique.

## Périmètre : le diff seulement
`git diff 7b495c0 bc80456 -- src tests/test_donnees_contrats.py` (commit bc80456). Ne relis pas le reste du module, sauf pour comprendre un appel.

## Décision de l'utilisateur (à ne pas contester)
`id_trade` = SHA-256 de « <transaction_hash>|<log_index> », 32 hexadécimaux, **sans solution de repli** : une ligne sans hash ou sans `log_index` est une erreur claire. Motif : sur 9 groupes de lignes de `data/raw/users.parquet`, `log_index` n'est jamais vide (lignes `taker` comprises) et (hash, log_index) est unique. L'unicité sur toutes les données sera contrôlée par `verifier(complet=True)` du fichier `fills` en M1.2.

## À chercher
1. Python, pandas et SQL (`id_trade_sql`) donnent-ils exactement la même valeur pour toutes les entrées valides (hash en majuscules ou minuscules, `log_index` 0, très grand, `3.0` venant de pandas, type numpy, `Int64` pandas nullable) ?
2. Un hash ou un `log_index` vide, NaN, `pd.NA`, bool, texte ou float non entier peut-il passer sans erreur, en Python, en pandas ou en SQL (NULL silencieux, `concat_ws`, cast implicite VARCHAR) ?
3. Ambiguïté du texte haché (séparateur `|` dans le hash, « 1|2 » contre « 12 »), collisions entre deux couples différents.
4. Restes de l'ancienne formule (paramètres, doc, tests, commentaires) ; tout appel de `id_trade*` ailleurs dans `src/` ou `scripts/` encore à l'ancienne signature.
5. Tests du changement : assertions trop faibles, test qui passerait avec un code faux.

## Rendu
- Section « Relecture id_trade » ajoutée à `missions/M0.3/relecture.md` : points numérotés **bloquant / à corriger / remarque**, avec fichier:ligne et scénario concret. Avis global : bloquant restant, oui ou non.
- `tests/relecteur/test_contrats_relecture.py` (c'est ta zone) : 2 tests échouent (`test_id_trade_deterministe_et_independant_des_types_numeriques`, `test_id_trade_familles_h_et_c_distinctes`) et 2 `xfail(strict)` (`test_id_trade_hash_distingue_les_marches`, `test_id_trade_insensible_a_la_casse_hex`) appellent l'ancienne signature : réécris-les pour la nouvelle règle (ou supprime ceux qui n'ont plus de sens, en le disant dans `relecture.md`). Écris de nouveaux tests indépendants pour chaque défaut trouvé (`xfail(strict=True)` avec la raison). Ne modifie ni le code relu ni `tests/test_donnees_contrats.py`.
- `uv run pytest` doit finir vert. Skill `fin-de-session`, commit `M0.3:`, pas de push. `uv run` seulement, jamais `--active`.
