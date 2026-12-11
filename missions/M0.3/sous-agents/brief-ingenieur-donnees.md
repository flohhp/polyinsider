# Brief sous-agent — M0.3 étape 2 : module `polyinsider.contrats`

- Rédigé par : coordinateur, 2026-12-11, à partir de `missions/M0.3/brief.md` (étape 2) et de deux ajouts de l'utilisateur (section « Version du code »)
- Exécutant : `ingenieur-donnees` (Sonnet). Branche : `mission/M0.3` (déjà créée, tu y es). Mission critique.

## Objectif
Écrire `src/polyinsider/contrats.py` et `tests/test_donnees_contrats.py` : un module qui lit `docs/contrats.toml`, écrit un fichier Parquet sous contrat avec son manifeste, le retrouve par son identifiant, le vérifie et le lit.

## Lectures obligatoires
`missions/M0.3/brief.md` (étape 2 et le contenu de `docs/contrats.toml`, qui est la seule source des formats), `docs/contrats.toml`, `.claude/zones.toml`, `.claude/rules/donnees.md`, `docs/pieges.md` (Q7).

## Cadre
- Bibliothèque standard, `pyarrow`, `duckdb`, `pandas` : **aucune nouvelle dépendance**. Lancer par `uv run ...`, jamais `--active`.
- Ne modifie pas `docs/contrats.toml` (hors de ta zone) : une erreur dedans se signale à `boites/coordinateur.md`.
- Ne touche ni à `src/polyinsider/signals/`, ni à `data/processed/mo_*`, ni à `data/raw/`. Aucune requête réseau. Aucun calcul de plus de 5 minutes.
- Chaque fonction accepte un paramètre `racine` (défaut : racine du dépôt, déduite de `__file__`) pour que les tests travaillent dans un dossier temporaire (avec son propre petit dépôt Git créé par le test).
- Fonctions courtes, docstrings en français d'une ligne, noms en français comme le reste du dépôt.

## Fonctions (noms imposés)
1. `charger_contrats(racine=None)` : dict des contrats lu dans `docs/contrats.toml`.
2. `empreinte_brute(chemin, ecrire_cache=False, racine=None)` : SHA-256 en lecture par blocs de 8 Mo ; cache `data/processed/donnees/empreintes_brutes.json`, clé = chemin relatif en `/` ; valeur = empreinte + taille + date de modification (`st_mtime_ns`). Une entrée du cache dont la taille ou la date a changé est ignorée. Sans `ecrire_cache=True`, une empreinte absente ou périmée lève une erreur claire : « empreinte absente pour <chemin> : demander à ingenieur-donnees ». Le cache s'écrit de façon atomique (fichier temporaire puis renommage).
3. `etat_du_code(racine=None)` : renvoie `(commit, propre)`. **`commit` = dernier commit qui a touché `src/` ou `docs/contrats.toml`** (`git log -1 --format=%H -- src docs/contrats.toml`), **pas HEAD**. `propre` = `git status --porcelain -- src docs/contrats.toml` vide (les fichiers non suivis dans `src/` comptent comme modifications).
4. `identifiant(contrat, version, parametres, entrees, commit)` : SHA-256 d'un JSON canonique (`sort_keys`, séparateurs fixes, `ensure_ascii=False`, UTF-8), entrées triées. `entrees` = liste de dicts `{chemin, empreinte, type}` ; chemins toujours relatifs à la racine et en `/` (pas de `\` Windows). Les paramètres ne contiennent que des types JSON (sinon erreur).
5. `id_trade(...)` : identifiant déterministe d'un ordre. Avec `transaction_hash` : SHA-256 de (hash de transaction, wallet, cote), tronqué à 32 caractères hexadécimaux. Sans : de (wallet, condition_id, cote, direction, ts, token_amount). Doit fonctionner sur des colonnes (DataFrame ou expression DuckDB) : propose une version DuckDB (renvoie le fragment SQL `md5(...)`/`sha256(...)` à insérer dans une requête) en plus de la version Python ; **les deux doivent donner exactement la même valeur** (test). Explique le choix dans le rapport (échantillon vérifié : une seule ligne `taker` par transaction ; `log_index` existe aussi dans `users.parquet` mais le brief fixe (hash, wallet, cote)).
6. `trouver(contrat, parametres, entrees, racine=None)` : renvoie le chemin d'un fichier existant avec le même identifiant, sinon `None`. Règles :
   - l'identifiant est calculé avec `etat_du_code()` ; si le code **n'est pas propre** aujourd'hui, `trouver` renvoie `None` (aucune réutilisation) ;
   - **ajout de l'utilisateur** : `trouver` ne reprend **jamais** un fichier dont le manifeste indique `code_propre = false`, même si le code est redevenu propre depuis. Le manifeste est donc lu, et un manifeste absent ou illisible = pas de réutilisation ;
   - le fichier doit exister avec son manifeste.
7. `ecrire(donnees, contrat, parametres, entrees, mission, producteur, racine=None)` : `donnees` = DataFrame pandas ou relation DuckDB (écriture par `COPY ... (FORMAT parquet, COMPRESSION zstd)`, sans passer par pandas). Dans l'ordre : refuse un contrat `statut = "esquisse"` ; refuse si `producteur` ≠ producteur du contrat ; vérifie le schéma (colonnes exactes, types exacts, pas de colonne en plus ni en moins) **avant** d'écrire ; refuse d'écraser un fichier existant (même s'il est incomplet : erreur claire) ; écrit `<nom>.parquet.tmp` puis renomme ; écrit ensuite le manifeste (atomique aussi). Chemin : `data/processed/<dossier du contrat>/<contrat>__<id8>.parquet` et `<contrat>__<id8>.manifest.json` à côté. Manifeste : contrat, version, identifiant, producteur, mission, date UTC (ISO), commit, `code_propre`, paramètres, entrées, nombre de lignes, colonnes et types. Les entrées de type `contrat` ont pour empreinte l'identifiant du manifeste de ce fichier (lu et contrôlé), celles de type `brut` ont l'empreinte de `empreinte_brute(chemin)` (sans écrire le cache).
8. `verifier(chemin, complet=False, racine=None)` : renvoie la liste des problèmes (vide si tout va bien). Sans `complet` : manifeste présent et lisible ; contrat et version identiques à `docs/contrats.toml` ; colonnes et types exacts d'après les métadonnées Parquet ; identifiant du manifeste = id8 du nom de fichier. Avec `complet=True`, en plus, par DuckDB : clé unique ; aucun vide là où `nullable` est faux (y compris colonne de clé) ; bornes `min` / `max` ; `valeurs` autorisées (une valeur vide dans une colonne à `valeurs` est un problème sauf si `nullable`). Un NaN dans une colonne float64 non nullable est un problème. Messages précis (colonne, nombre de lignes fautives).
9. `lire(chemin, colonnes=None, racine=None)` : appelle `verifier` (sans `complet`), lève une erreur s'il y a des problèmes, émet un `warnings.warn` si `code_propre` est faux, renvoie une relation DuckDB (sélection des `colonnes` demandées).

## Tests `tests/test_donnees_contrats.py`
Données minuscules, dossier temporaire (`tmp_path`) avec un faux `docs/contrats.toml` minimal et un petit dépôt Git de test. Aucun accès à `data/raw/`. Couvrir au minimum :
- écrire → vérifier (vide) → lire ;
- mêmes entrées et paramètres → même identifiant → `trouver` retrouve le fichier ; un paramètre ou une entrée change → nouvel identifiant ; l'ordre des clés ou des entrées ne change pas l'identifiant ; chemin écrit avec `\` ou `/` → même identifiant ;
- l'identifiant ne change pas après un commit qui ne touche ni `src/` ni `docs/contrats.toml`, et change après un commit qui touche `src/` ;
- code non propre aujourd'hui → `trouver` renvoie `None` ; **fichier écrit avec code non propre (`code_propre = false`), code redevenu propre ensuite → `trouver` renvoie `None`** (cas demandé par l'utilisateur) ; manifeste absent → `None` ;
- colonne manquante, en trop, mal typée refusée à l'écriture ; version différente refusée (manifeste ou contrat modifié) ; mauvais producteur refusé ;
- `complet` détecte : `prix` hors [0, 1], clé en double, vide dans colonne non nullable, valeur hors `valeurs`, NaN ;
- manifeste absent refusé par `verifier` et `lire` ;
- empreinte stable ; recalculée si le fichier change (taille ou date) ; erreur claire sans cache ; cache écrit seulement avec `ecrire_cache=True` ;
- chemin avec accents et espaces ;
- refus d'écraser ; refus d'un contrat `esquisse` ; aucun fichier `.tmp` ni demi-fichier laissé après un refus ;
- `id_trade` : version Python = version DuckDB ; avec et sans hash de transaction ; sensible à chaque champ.
`uv run pytest` doit passer en entier (les tests existants aussi).

## Fin de ta mission
Skill `fin-de-session` (commits par chemins explicites : `src/polyinsider/contrats.py`, `tests/test_donnees_contrats.py`, `missions/M0.3/sous-agents/`…), préfixe `M0.3:`. Ne pousse pas. Rends compte en quelques lignes : fonctions écrites, tests, points douteux, tout ce que tu n'as pas pu faire.
