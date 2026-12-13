# Brief — M0.3 : contrats de données entre thèmes (formats, hash des entrées)

- Rédigé par : chef de projet (chat claude.ai), 2026-12-11 — mission **critique**
- Validé par l'utilisateur : **oui** (2026-12-11), décisions D1 à D5 comprises
- Exécutant : coordinateur Claude Code (Sonnet). Code : sous-agent `ingenieur-donnees` (Sonnet). Relecture : sous-agent `relecteur` neuf (Sonnet), jamais l'auteur (règle « Vérification » de `docs/decisions.md`).
- Objectif : fixer, dans un fichier unique, le format de chaque fichier de données échangé entre rôles et thèmes, et fournir un module qui écrit, retrouve et vérifie ces fichiers avec l'empreinte (hash) de leurs entrées et paramètres. Un résultat chiffré doit toujours pouvoir dire de quelles données et de quel code il vient, et un calcul identique ne doit jamais être refait.

## Entrées (lectures obligatoires)
`docs/architecture.md` (section « Échanges de données entre thèmes »), `docs/proprietaires.md`, `.claude/zones.toml`, `docs/pieges.md` (Q1, Q7, Q9, Q12, Q13), `docs/signaux-mitts-ofir.md` (bug B5), `src/polyinsider/signals/mitts_ofir.py` (fonctions `extraire_fills_agreges` et `calculer_signaux` : colonnes produites aujourd'hui), `.claude/rules/donnees.md`, `scripts/verif_memoire.py`.

## Décisions du chef de projet (cadre de la mission, à valider par l'utilisateur)
- **D1. Source unique des formats : `docs/contrats.toml`** (contenu ci-dessous, à copier sans le modifier). Le code le lit ; aucun schéma n'est recopié ailleurs (ni dans le code, ni dans la mémoire).
- **D2. Les trades suspects s'échangent trade par trade**, pas paire par paire. Mitts & Ofir donne un score par paire (wallet, marché) ; le thème 2 a besoin de l'heure et du prix de chaque ordre pour mesurer le prix juste après. Chaque ligne porte `score_connu_au_trade` : vrai seulement si le score n'utilise que des données antérieures au trade (piège Q13). Le thème 2 ne mesure un gain de copie réaliste que sur ces lignes.
- **D3. Rangement** : `data/processed/<dossier du producteur>/<contrat>/`. Les dossiers `donnees/` et `signaux/` sont déjà les zones de `ingenieur-donnees` et `ingenieur-signaux` dans `.claude/zones.toml` : rien à changer dans les zones. `copiabilite/` sera ajouté quand le rôle 2a aura sa fiche (brief de M2.1).
- **D4. Empreinte d'une entrée** : un fichier sous contrat est identifié par l'identifiant de son manifeste (chaînage) ; un fichier brut de `data/raw/` par le SHA-256 de son contenu, calculé une seule fois par `ingenieur-donnees` et gardé dans `data/processed/donnees/empreintes_brutes.json` (recalculé si la taille ou la date de modification change). Les autres rôles lisent ce fichier ; une empreinte manquante est une erreur claire (« demander à ingenieur-donnees »), jamais un calcul silencieux hors zone.
- **D5. Fichiers existants** (`data/processed/mo_*.parquet`, dont 3,7 Go de fills) : **non touchés** par M0.3. Ils seront régénérés ou migrés sous contrat dans M1.2, quand l'ingénieur signaux branchera le code de Mitts & Ofir sur le module (ce qui corrige aussi le bug B5). Le contrat `gains_copie` n'est qu'une **esquisse** : il sera figé par le brief de M2.1.

### Contenu de `docs/contrats.toml`
```toml
# Contrats de données entre rôles et thèmes. Source unique, rédigée par le chef de projet.
# Lu par src/polyinsider/contrats.py. Ne pas recopier ces schémas ailleurs.
#
# Règles communes (version 1) :
# - Format : Parquet, compression zstd. Un fichier de données = un fichier « <nom>.manifest.json » à côté.
# - Chemin : data/processed/<dossier>/<contrat>__<id8>.parquet, où id8 = 8 premiers caractères de l'identifiant.
# - Identifiant = SHA-256 de (contrat, version, paramètres, empreintes des entrées triées, commit du code).
#   Mêmes entrées et mêmes paramètres → même identifiant → on réutilise le fichier au lieu de recalculer.
#   Un ancien fichier n'est jamais écrasé ni supprimé sans l'accord de l'utilisateur.
# - Manifeste : contrat, version, identifiant, producteur (rôle), mission, date UTC, commit et « code propre »
#   (aucune modification non commitée dans src/ ni dans ce fichier), paramètres, entrées (chemin, empreinte,
#   type « contrat » ou « brut »), nombre de lignes, colonnes et types.
# - Un résultat cité dans un rapport ou un livrable vient d'un fichier dont le code était propre.
# - Conventions (piège Q7) : wallet et condition_id en hexadécimal minuscule avec « 0x » ; ts = secondes UTC
#   (int64) ; prix entre 0 et 1 ; montants en dollars USDC (déjà divisés par 10^6) ; cote = token1 ou token2.
# - Changer une colonne = incrémenter « version » et le dire dans le rapport de mission.
#
# Types : string, int64, float64, bool. Contraintes facultatives : nullable (défaut false), min, max, valeurs.

[contrats.fills]
version = 1
statut = "fixe"
producteur = "ingenieur-donnees"
dossier = "donnees/fills"
description = "Un ordre taker agrégé (aggregate fill, piège Q1), toutes adresses confondues. Base du prix après chaque trade (piège Q9)."
cle = ["id_trade"]
colonnes.id_trade = { type = "string" }
colonnes.ts = { type = "int64" }
colonnes.wallet = { type = "string" }
colonnes.condition_id = { type = "string" }
colonnes.cote = { type = "string", valeurs = ["token1", "token2"] }
colonnes.direction = { type = "string", valeurs = ["BUY", "SELL"] }
colonnes.usd_amount = { type = "float64", min = 0 }
colonnes.token_amount = { type = "float64", min = 0 }
colonnes.prix = { type = "float64", min = 0, max = 1 }

[contrats.marches]
version = 1
statut = "fixe"
producteur = "ingenieur-donnees"
dossier = "donnees/marches"
description = "Un marché : question, événement, dates, résolution. Paiements bruts gardés tels quels (bug B1 : un marché à 0,5/0,5 n'est pas « résolu »)."
cle = ["condition_id"]
colonnes.condition_id = { type = "string" }
colonnes.question = { type = "string" }
colonnes.event_id = { type = "string", nullable = true }
colonnes.event_title = { type = "string", nullable = true }
colonnes.neg_risk = { type = "bool", nullable = true }
colonnes.ts_creation = { type = "int64", nullable = true }
colonnes.ts_fin_prevue = { type = "int64", nullable = true }
colonnes.ferme = { type = "bool" }
colonnes.paiement_token1 = { type = "float64", nullable = true, min = 0, max = 1 }
colonnes.paiement_token2 = { type = "float64", nullable = true, min = 0, max = 1 }
colonnes.resolu = { type = "bool" }  # fermé et paiements exactement 0 et 1
colonnes.ts_information_publique = { type = "int64", nullable = true }  # piège Q12 ; vide tant qu'aucune source

[contrats.paires_suspectes]
version = 1
statut = "fixe"
producteur = "ingenieur-signaux"
dossier = "signaux/paires_suspectes"
description = "Une paire (wallet, marché) signalée par une méthode, avec ses signaux et son score. Score calculé après coup : à ne jamais utiliser comme signal en direct (piège Q13)."
cle = ["methode", "wallet", "condition_id", "issue"]
colonnes.methode = { type = "string" }  # ex. mitts_ofir_notre_choix, orca
colonnes.wallet = { type = "string" }
colonnes.condition_id = { type = "string" }
colonnes.issue = { type = "string", valeurs = ["toutes", "token1", "token2"] }
colonnes.achat_usd = { type = "float64", min = 0 }
colonnes.vente_usd = { type = "float64", min = 0 }
colonnes.profit = { type = "float64", nullable = true }
colonnes.marche_resolu = { type = "bool" }
colonnes.score = { type = "float64" }
colonnes.signaux_json = { type = "string" }  # signaux propres à la méthode (z-scores, fractions…), en JSON

[contrats.trades_suspects]
version = 1
statut = "fixe"
producteur = "ingenieur-signaux"
dossier = "signaux/trades_suspects"
description = "Échange 1c → 2a : chaque ordre d'achat d'une paire signalée, avec son heure et son prix. Seules les lignes où score_connu_au_trade est vrai servent à mesurer un gain de copie réaliste."
cle = ["methode", "id_trade"]
# Un nouveau score (temps réel, a posteriori, Orca…) = une nouvelle valeur de « methode », pas une nouvelle colonne.
colonnes.methode = { type = "string" }
colonnes.id_trade = { type = "string" }  # même identifiant que dans fills
colonnes.ts = { type = "int64" }
colonnes.wallet = { type = "string" }
colonnes.condition_id = { type = "string" }
colonnes.cote = { type = "string", valeurs = ["token1", "token2"] }
colonnes.prix = { type = "float64", min = 0, max = 1 }
colonnes.usd_amount = { type = "float64", min = 0 }  # dollars dépensés pour cet ordre
colonnes.token_amount = { type = "float64", min = 0 }  # tokens achetés : chacun rapporte 1 $ si l'issue gagne
colonnes.score = { type = "float64" }  # score de la paire (wallet, marché) selon « methode »
colonnes.score_connu_au_trade = { type = "bool" }
colonnes.rang_dans_marche = { type = "int64", min = 1 }  # rang de la paire parmi les paires signalées du marché, pour cette méthode

[contrats.gains_copie]
version = 0
statut = "esquisse"  # figé par le brief de M2.1
producteur = "2a / 2d (fiches à créer)"
dossier = "copiabilite/gains_copie"
description = "Échanges 2d → 1d et 2d → 3b : gain d'une copie de chaque trade suspect selon le délai de réaction."
cle = ["methode", "id_trade", "delai_s"]
colonnes.methode = { type = "string" }
colonnes.id_trade = { type = "string" }
colonnes.delai_s = { type = "int64" }  # -1 = garder jusqu'à la résolution
colonnes.prix_copie = { type = "float64", nullable = true, min = 0, max = 1 }
colonnes.prix_sortie = { type = "float64", nullable = true, min = 0, max = 1 }
colonnes.gain_brut = { type = "float64", nullable = true }  # par dollar misé
colonnes.frais = { type = "float64", nullable = true }
colonnes.glissement = { type = "float64", nullable = true }
colonnes.gain_net = { type = "float64", nullable = true }
colonnes.duree_immobilisation_s = { type = "int64", nullable = true }
```

## Étape 0 — inventaire
`git branch --show-current` (attendu : `main`), `git status` (attendu : propre, hormis ce brief). Écart : ⏸. Créer la branche `mission/M0.3`. Commit : `M0.3: brief`.
Noter dans le rapport, sans rien modifier :
- le contenu de `data/processed/` (noms, tailles) ;
- les colonnes de `data/raw/users.parquet` (`DESCRIBE` DuckDB, lecture des métadonnées seulement, quelques secondes) : y a-t-il un hash de transaction ? Si oui, `id_trade` l'utilisera (étape 2) ;
- les colonnes et types de `data/raw/markets.parquet` utiles au contrat `marches` (dates : texte ou horodatage ?).

## Étape 1 — installer `docs/contrats.toml`
Créer `docs/contrats.toml` avec le contenu ci-dessus, tel quel. Vérifier qu'il se lit avec `tomllib`. Une erreur dans le contenu se signale dans le rapport (⏸), elle ne se corrige pas sur place. Commit : `M0.3: contrats de données (docs/contrats.toml)`.

## Étape 2 — module `src/polyinsider/contrats.py` (sous-agent `ingenieur-donnees`)
Brief du sous-agent à écrire par le coordinateur dans `missions/M0.3/sous-agents/`, dans ce cadre. Bibliothèque standard, `pyarrow`, `duckdb` et `pandas` seulement : **aucune nouvelle dépendance**. Fonctions courtes, chacune testable :
1. `charger_contrats()` : lit `docs/contrats.toml`.
2. `empreinte_brute(chemin, ecrire_cache=False)` : SHA-256 en lecture par blocs ; cache `data/processed/donnees/empreintes_brutes.json`, clé = (chemin relatif, taille, date de modification). Sans `ecrire_cache`, une empreinte absente du cache lève une erreur claire (D4).
3. `etat_du_code()` : commit courant (`git rev-parse HEAD`) et propreté (`git status --porcelain -- src/ docs/contrats.toml`).
4. `identifiant(contrat, version, parametres, entrees, commit)` : SHA-256 d'un JSON canonique (clés triées, entrées triées).
5. `id_trade(...)` : identifiant déterministe d'un ordre. Avec un hash de transaction (étape 0) : à partir de (hash de transaction, wallet, cote) ; sinon de (wallet, condition_id, cote, direction, ts, token_amount). Expliquer le choix dans le rapport.
6. `trouver(contrat, parametres, entrees)` : chemin du fichier déjà calculé avec le même identifiant, sinon `None`. C'est ce qui évitera de refaire un calcul de 39 minutes, et qui empêche de réutiliser un cache périmé (bug B5).
7. `ecrire(donnees, contrat, parametres, entrees, mission, producteur)` : accepte un DataFrame pandas ou une relation DuckDB (gros volumes, écriture par `COPY`). Vérifie le schéma avant d'écrire ; écrit dans un fichier temporaire puis renomme (pas de fichier à moitié écrit) ; écrit le manifeste ; refuse d'écraser un fichier existant ; refuse un contrat au statut `esquisse`.
8. `verifier(chemin, complet=False)` : manifeste présent, contrat et version cohérents avec `docs/contrats.toml`, colonnes et types exacts (métadonnées Parquet). Avec `complet=True`, par DuckDB : clé unique, pas de vide là où `nullable` est faux, bornes `min` / `max`, `valeurs` autorisées. Renvoie la liste des problèmes (vide si tout va bien).
9. `lire(chemin, colonnes=None)` : vérifie (sans `complet`), puis renvoie une relation DuckDB ; avertit si le code du producteur n'était pas propre.

Tests `tests/test_donnees_contrats.py` (données minuscules en dossier temporaire) : écrire → vérifier → lire ; mêmes entrées → même identifiant → `trouver` le retrouve ; un paramètre ou une entrée change → nouvel identifiant ; colonne manquante, en trop ou mal typée refusée ; version différente refusée ; `prix` hors [0, 1] et clé en double détectés par `complet` ; manifeste absent refusé ; empreinte stable, recalculée si le fichier change ; erreur claire sans cache ; chemin avec accents ; refus d'écraser ; refus d'un contrat `esquisse`.
`uv run pytest` vert. Commit(s) : `M0.3: module contrats` (skill `fin-de-session` du sous-agent ; le coordinateur vérifie `git status` après son retour).

## Étape 3 — relecture (sous-agent `relecteur` neuf)
Lecture du code et des tests de l'étape 2, en cherchant surtout : identifiant qui changerait pour une même entrée (ordre des clés, types, chemins Windows), cache d'empreinte qui accepterait un fichier modifié, écriture non atomique, vérification `complet` qui passerait à côté d'un vide ou d'un doublon. Rendu tel quel dans `missions/M0.3/relecture.md` ; tests indépendants dans `tests/relecteur/`. Corrections par `ingenieur-donnees`, puis le relecteur confirme. Commit : `M0.3: relecture et corrections`.

## Étape 4 — contrôle automatique
Étendre `scripts/verif_memoire.py` (et ses tests) :
- `docs/contrats.toml` se lit, chaque contrat a `version`, `statut`, `producteur`, `dossier`, `cle`, `colonnes` ; chaque colonne de `cle` existe ; types parmi string, int64, float64, bool ;
- un contrat `fixe` a un producteur qui est un rôle de `.claude/zones.toml`, et `data/processed/<dossier>/` est dans la zone de ce rôle ;
- aucun autre fichier de `src/` ne déclare de schéma (recherche simple de noms de colonnes d'un contrat dans un dictionnaire de types : à proposer, ou ⏸ si trop fragile).
`uv run python scripts/verif_memoire.py` → 0 problème ; `uv run pytest` vert. Commit : `M0.3: contrôle des contrats`.

## Étape 5 — essai réel ⏸ (demander l'accord avant)
Par `ingenieur-donnees` :
1. empreinte de `data/raw/markets.parquet` (121 Mo), écrite dans le cache ;
2. production du contrat `marches` depuis `data/raw/markets.parquet` → `data/processed/donnees/marches/` ; `verifier(..., complet=True)` → 0 problème ; relancer la même commande : le fichier doit être retrouvé par `trouver`, pas recalculé. Noter dans le rapport : nombre de marchés, nombre de marchés fermés, résolus, fermés mais non résolus (bug B1).
3. ⏸ séparé, facultatif : empreinte de `data/raw/users.parquet` (51,5 Go, plusieurs minutes de lecture disque). Ne la lancer que si l'utilisateur le demande.
Ne pas produire `fills` ni `paires_suspectes` : c'est M1.2 (D5). Commit du code de production s'il y en a (pas des données).

## Étape 6 — rapport et fusion
Rapport `missions/M0.3/rapport.md` (skill `rapport-de-mission`), avec une section « Pour le chef de projet » (mémoire commune à mettre à jour ; ne pas modifier ces fichiers) : au moins `CLAUDE.md` (ligne « Formats des données échangées → `docs/contrats.toml` » dans « Où trouver quoi »), `docs/proprietaires.md` (ligne `data/processed/`), `docs/architecture.md` (« Échanges de données » → noms des contrats), `.claude/rules/donnees.md` et `.claude/rules/signaux.md` (écrire et lire par `polyinsider.contrats`), `docs/signaux-mitts-ofir.md` (B5 et migration des fichiers `mo_*` dans M1.2).
Fusion (mission critique) seulement après l'accord de l'utilisateur : critères = étapes 1 à 5 réussies, contrôle à 0, `uv run pytest` vert, relecture sans point bloquant. `git switch main`, `git merge --no-ff mission/M0.3 -m "M0.3: contrats de données"`, `uv run pytest`, ⏸ push, ⏸ suppression de la branche.

## Interdits
Ceux de `CLAUDE.md` et de `docs/proprietaires.md`. En plus : ne pas modifier le contenu de `docs/contrats.toml` (copie telle quelle, erreur signalée) ; ne pas modifier `.claude/zones.toml`, `src/polyinsider/signals/` ni les fichiers `data/processed/mo_*` ; rien écrire dans `data/raw/` ; aucune nouvelle dépendance ; aucune requête réseau (l'API n'est pas utile ici) ; aucun calcul de plus de 5 minutes sans ⏸.

## Critère de fin
`docs/contrats.toml` installé ; module et tests verts ; relecture sans point bloquant ; contrôle automatique à 0 ; contrat `marches` produit, vérifié en mode complet et retrouvé sans recalcul ; rapport écrit.

## Budget
Coordinateur, `ingenieur-donnees` et `relecteur` en Sonnet. Environ 2 h de travail ; au-delà, ou en cas d'imprévu, s'arrêter et rendre compte.
