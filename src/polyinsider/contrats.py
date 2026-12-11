"""Contrats de données : écrire, retrouver, vérifier et lire des fichiers Parquet sous contrat.

Les formats sont dans `docs/contrats.toml` (source unique). Chaque fonction accepte `racine`
(défaut : racine du dépôt) pour pouvoir travailler dans un dossier temporaire.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import subprocess
import tomllib
import warnings
from datetime import datetime, timezone
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

RACINE_DEFAUT = Path(__file__).resolve().parents[2]
FICHIER_CONTRATS = "docs/contrats.toml"
CACHE_EMPREINTES = "data/processed/donnees/empreintes_brutes.json"
BLOC = 8 * 1024 * 1024
TYPES_DUCKDB = {"VARCHAR": "string", "BIGINT": "int64", "DOUBLE": "float64", "BOOLEAN": "bool"}


def _racine(racine) -> Path:
    """Racine du dépôt (défaut : celle déduite de ce fichier)."""
    return Path(racine) if racine is not None else RACINE_DEFAUT


def _relatif(chemin, racine: Path) -> str:
    """Chemin relatif à la racine, écrit avec des `/`."""
    p = Path(chemin)
    if not p.is_absolute():
        return p.as_posix()
    try:
        return p.resolve().relative_to(racine.resolve()).as_posix()
    except ValueError:
        raise ValueError(f"chemin hors de la racine du dépôt : {chemin}") from None


def _absolu(chemin, racine: Path) -> Path:
    """Chemin absolu (un chemin relatif est relatif à la racine)."""
    p = Path(chemin)
    return p if p.is_absolute() else racine / p


def _ecrire_atomique(chemin: Path, texte: str) -> None:
    """Écrit un fichier texte via un fichier temporaire puis renommage."""
    chemin.parent.mkdir(parents=True, exist_ok=True)
    tmp = chemin.with_name(chemin.name + ".tmp")
    try:
        tmp.write_text(texte, encoding="utf-8")
        os.replace(tmp, chemin)
    finally:
        tmp.unlink(missing_ok=True)


def _sql_chaine(texte) -> str:
    """Littéral SQL entre apostrophes."""
    return "'" + str(texte).replace("'", "''") + "'"


def _sql_id(nom: str) -> str:
    """Nom de colonne SQL entre guillemets."""
    return '"' + nom.replace('"', '""') + '"'


# 1. Contrats --------------------------------------------------------------------------------


def charger_contrats(racine=None) -> dict:
    """Lit `docs/contrats.toml` et renvoie le dict des contrats."""
    with open(_racine(racine) / FICHIER_CONTRATS, "rb") as f:
        return tomllib.load(f)["contrats"]


# 2. Empreintes des fichiers bruts -----------------------------------------------------------


def _lire_cache(racine: Path) -> dict:
    """Cache des empreintes (vide s'il est absent ou illisible)."""
    chemin = racine / CACHE_EMPREINTES
    try:
        donnees = json.loads(chemin.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return donnees if isinstance(donnees, dict) else {}


def _sha256_fichier(chemin: Path) -> str:
    """SHA-256 d'un fichier lu par blocs de 8 Mo."""
    h = hashlib.sha256()
    with open(chemin, "rb") as f:
        while bloc := f.read(BLOC):
            h.update(bloc)
    return h.hexdigest()


def empreinte_brute(chemin, ecrire_cache=False, racine=None) -> str:
    """SHA-256 d'un fichier brut, d'après le cache (taille et date de modification contrôlées)."""
    racine = _racine(racine)
    cle = _relatif(chemin, racine)
    fichier = _absolu(chemin, racine)
    st = fichier.stat()
    entree = _lire_cache(racine).get(cle)
    if (
        isinstance(entree, dict)
        and entree.get("taille") == st.st_size
        and entree.get("mtime_ns") == st.st_mtime_ns
        and isinstance(entree.get("empreinte"), str)
    ):
        return entree["empreinte"]
    if not ecrire_cache:
        raise RuntimeError(f"empreinte absente pour {cle} : demander à ingenieur-donnees")
    empreinte = _sha256_fichier(fichier)
    st2 = fichier.stat()
    if (st2.st_size, st2.st_mtime_ns) != (st.st_size, st.st_mtime_ns):
        raise RuntimeError(f"{cle} a changé pendant le calcul de l'empreinte : recommencer")
    cache = _lire_cache(racine)  # relu juste avant d'écrire
    cache[cle] = {"empreinte": empreinte, "taille": st.st_size, "mtime_ns": st.st_mtime_ns}
    _ecrire_atomique(racine / CACHE_EMPREINTES, json.dumps(cache, sort_keys=True, indent=1))
    return empreinte


# 3. État du code ----------------------------------------------------------------------------


def _git(args: list[str], racine: Path) -> str:
    """Sortie d'une commande git exécutée dans la racine."""
    res = subprocess.run(
        ["git", *args], cwd=racine, capture_output=True, text=True, encoding="utf-8", check=False
    )
    if res.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} a échoué : {res.stderr.strip()}")
    return res.stdout


def etat_du_code(racine=None) -> tuple[str, bool]:
    """Renvoie (dernier commit touchant src/ ou docs/contrats.toml, code propre)."""
    racine = _racine(racine)
    commit = _git(["log", "-1", "--format=%H", "--", "src", FICHIER_CONTRATS], racine).strip()
    propre = _git(["status", "--porcelain", "--", "src", FICHIER_CONTRATS], racine).strip() == ""
    return commit or "sans-commit", propre


# 4. Identifiant -----------------------------------------------------------------------------


def _verifier_json(valeur, chemin="parametres") -> None:
    """Refuse tout ce qui n'est pas un type JSON simple (clés texte, nombres finis)."""
    if valeur is None or isinstance(valeur, (bool, int, str)):
        return
    if isinstance(valeur, float):
        if not math.isfinite(valeur):
            raise TypeError(f"{chemin} : nombre non fini ({valeur})")
        return
    if isinstance(valeur, (list, tuple)):
        for i, v in enumerate(valeur):
            _verifier_json(v, f"{chemin}[{i}]")
        return
    if isinstance(valeur, dict):
        for k, v in valeur.items():
            if not isinstance(k, str):
                raise TypeError(f"{chemin} : clé non texte ({k!r})")
            _verifier_json(v, f"{chemin}.{k}")
        return
    raise TypeError(f"{chemin} : type non JSON ({type(valeur).__name__})")


def _normaliser_entrees(entrees) -> list[dict]:
    """Entrées {chemin, empreinte, type} avec chemin en `/`, triées."""
    sortie = []
    for e in entrees:
        chemin = str(e["chemin"]).replace("\\", "/")
        if chemin.startswith("/") or (len(chemin) > 1 and chemin[1] == ":"):
            raise ValueError(f"chemin d'entrée absolu (attendu : relatif à la racine) : {chemin}")
        sortie.append({"chemin": chemin, "empreinte": str(e["empreinte"]), "type": str(e["type"])})
    return sorted(sortie, key=lambda e: (e["chemin"], e["empreinte"], e["type"]))


def identifiant(contrat, version, parametres, entrees, commit, code_propre) -> str:
    """SHA-256 (hexadécimal) d'un JSON canonique de contrat, version, paramètres, entrées, commit, code propre."""
    _verifier_json(parametres)
    corps = {
        "contrat": contrat,
        "version": version,
        "parametres": parametres,
        "entrees": _normaliser_entrees(entrees),
        "commit": commit,
        "code_propre": bool(code_propre),
    }
    texte = json.dumps(
        corps, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    )
    return hashlib.sha256(texte.encode("utf-8")).hexdigest()


# 5. Identifiant d'un trade ------------------------------------------------------------------


BIGINT_MIN, BIGINT_MAX = -(2**63), 2**63 - 1


def _vide(valeur) -> bool:
    """Vrai si la valeur est absente (None, NaN, pd.NA) ; une chaîne n'est jamais « absente » ici."""
    if valeur is None:
        return True
    if isinstance(valeur, (str, bytes)):
        return False
    resultat = pd.isna(valeur)
    return isinstance(resultat, (bool, np.bool_)) and bool(resultat)


def _hash_manquant(valeur) -> bool:
    """Vrai si le hash de transaction est absent (None, NaN, pd.NA ou chaîne vide)."""
    return _vide(valeur) or (isinstance(valeur, str) and valeur == "")


def _index_manquant(valeur) -> bool:
    """Vrai si le log_index est absent (None, NaN ou pd.NA)."""
    return _vide(valeur)


def _entier(valeur) -> int:
    """log_index en entier int64 ; refuse booléens (Python et numpy), texte, non entier, hors plage."""
    erreur = ValueError(f"id_trade : log_index doit être un entier int64, reçu {valeur!r}")
    if isinstance(valeur, (bool, np.bool_, str, bytes)):
        raise erreur
    try:
        entier = int(valeur)
        egal = entier == valeur
    except (TypeError, ValueError, OverflowError):
        raise erreur from None
    if not egal or not BIGINT_MIN <= entier <= BIGINT_MAX:
        raise erreur
    return entier


def id_trade(transaction_hash, log_index) -> str:
    """Identifiant d'un ordre : SHA-256 (32 hex) de (transaction_hash, log_index), sans repli."""
    if _hash_manquant(transaction_hash):
        raise ValueError("id_trade : transaction_hash vide")
    if not isinstance(transaction_hash, str):
        raise ValueError(f"id_trade : transaction_hash doit être du texte, reçu {transaction_hash!r}")
    if _index_manquant(log_index):
        raise ValueError("id_trade : log_index vide")
    texte = f"{transaction_hash}|{_entier(log_index)}"
    return hashlib.sha256(texte.encode("utf-8")).hexdigest()[:32]


def id_trades_pandas(df) -> list[str]:
    """Identifiants d'un DataFrame (colonnes transaction_hash et log_index) ; erreur claire si vides."""
    manquants_hash = sum(_hash_manquant(v) for v in df["transaction_hash"])
    manquants_index = sum(_index_manquant(v) for v in df["log_index"])
    if manquants_hash:
        raise ValueError(f"id_trade : colonne transaction_hash vide sur {manquants_hash} lignes")
    if manquants_index:
        raise ValueError(f"id_trade : colonne log_index vide sur {manquants_index} lignes")
    return [id_trade(h, i) for h, i in zip(df["transaction_hash"], df["log_index"])]


TYPES_ENTIERS_SQL = (
    r"^(U?(TINYINT|SMALLINT|INTEGER|BIGINT|HUGEINT)|FLOAT|DOUBLE|DECIMAL\(.*\))$"
)


def id_trade_sql(transaction_hash="transaction_hash", log_index="log_index") -> str:
    """Fragment SQL DuckDB de même valeur que `id_trade` ; la requête échoue si une valeur est refusée."""
    h, li = transaction_hash, log_index
    idx = f"CAST({li} AS DOUBLE)"
    return (
        f"CASE WHEN typeof({h}) <> 'VARCHAR' "
        f"THEN error('id_trade : transaction_hash doit être du texte (VARCHAR)') "
        f"WHEN {h} IS NULL OR {h} = '' THEN error('id_trade : transaction_hash vide') "
        f"WHEN NOT regexp_full_match(typeof({li}), '{TYPES_ENTIERS_SQL}') "
        f"THEN error('id_trade : log_index doit être un entier (type numérique, ni texte ni booléen)') "
        f"WHEN {li} IS NULL OR isnan({idx}) THEN error('id_trade : log_index vide') "
        f"WHEN {idx} <> floor({idx}) THEN error('id_trade : log_index doit être un entier') "
        f"WHEN TRY_CAST({li} AS BIGINT) IS NULL THEN error('id_trade : log_index hors plage int64') "
        f"ELSE left(sha256(concat({h}, '|', CAST({li} AS BIGINT)::VARCHAR)), 32) END"
    )


# Chemins et manifestes ----------------------------------------------------------------------


def _chemin_manifeste(parquet: Path) -> Path:
    """Chemin du manifeste à côté d'un fichier Parquet."""
    nom = parquet.name
    base = nom[: -len(".parquet")] if nom.endswith(".parquet") else nom
    return parquet.with_name(base + ".manifest.json")


def _lire_manifeste(parquet: Path) -> dict:
    """Manifeste d'un fichier Parquet (lève une erreur s'il est absent ou illisible)."""
    m = json.loads(_chemin_manifeste(parquet).read_text(encoding="utf-8"))
    if not isinstance(m, dict):
        raise ValueError("manifeste illisible (pas un objet JSON)")
    return m


def _chemin_sortie(contrats: dict, contrat: str, ident: str, racine: Path) -> Path:
    """Chemin du fichier Parquet d'un contrat pour un identifiant."""
    dossier = contrats[contrat]["dossier"]
    return racine / "data" / "processed" / dossier / f"{contrat}__{ident[:8]}.parquet"


def _resoudre_entrees(entrees, racine: Path) -> list[dict]:
    """Complète chaque entrée {chemin, type} avec son empreinte (brut : cache ; contrat : manifeste)."""
    sortie = []
    for e in entrees:
        chemin = _relatif(e["chemin"], racine)
        if e["type"] == "brut":
            empreinte = empreinte_brute(chemin, racine=racine)
        elif e["type"] == "contrat":
            parquet = _absolu(chemin, racine)
            problemes = verifier(parquet, racine=racine)
            if problemes:
                raise ValueError(f"entrée {chemin} non conforme : {'; '.join(problemes)}")
            empreinte = _lire_manifeste(parquet)["identifiant"]
        else:
            raise ValueError(f"type d'entrée inconnu pour {chemin} : {e['type']!r}")
        sortie.append({"chemin": chemin, "empreinte": empreinte, "type": e["type"]})
    return sortie


# 6. Retrouver -------------------------------------------------------------------------------


def trouver(contrat, parametres, entrees, racine=None) -> Path | None:
    """Chemin d'un fichier déjà produit avec le même identifiant et un code propre, sinon None."""
    racine = _racine(racine)
    contrats = charger_contrats(racine)
    if contrat not in contrats:
        raise ValueError(f"contrat inconnu : {contrat}")
    if contrats[contrat]["statut"] == "esquisse":
        return None
    commit, propre = etat_du_code(racine)
    if not propre:
        return None
    ident = identifiant(
        contrat, contrats[contrat]["version"], parametres, _resoudre_entrees(entrees, racine), commit,
        True,
    )
    parquet = _chemin_sortie(contrats, contrat, ident, racine)
    if not parquet.is_file():
        return None
    if verifier(parquet, racine=racine):
        return None
    try:
        manifeste = _lire_manifeste(parquet)
    except (OSError, ValueError):
        return None
    if manifeste.get("code_propre") is not True or manifeste.get("identifiant") != ident:
        return None
    return parquet


# 7. Écrire ----------------------------------------------------------------------------------


def _relation(donnees, con):
    """Relation DuckDB à partir d'un DataFrame pandas ou d'une relation DuckDB."""
    if isinstance(donnees, duckdb.DuckDBPyRelation):
        return donnees
    return con.from_df(donnees)


def _types_relation(rel) -> dict[str, str]:
    """Types (noms du contrat) des colonnes d'une relation DuckDB."""
    return {c: TYPES_DUCKDB.get(str(t), str(t)) for c, t in zip(rel.columns, rel.types)}


def _verifier_schema(types_reels: dict, colonnes_contrat: dict) -> list[str]:
    """Écarts entre les colonnes reçues et celles du contrat."""
    problemes = []
    manquantes = [c for c in colonnes_contrat if c not in types_reels]
    en_trop = [c for c in types_reels if c not in colonnes_contrat]
    if manquantes:
        problemes.append(f"colonnes manquantes : {manquantes}")
    if en_trop:
        problemes.append(f"colonnes en trop : {en_trop}")
    for c, spec in colonnes_contrat.items():
        if c in types_reels and types_reels[c] != spec["type"]:
            problemes.append(f"colonne {c} : type {types_reels[c]} au lieu de {spec['type']}")
    return problemes


def ecrire(donnees, contrat, parametres, entrees, mission, producteur, racine=None) -> Path:
    """Écrit un fichier Parquet sous contrat et son manifeste ; renvoie le chemin du Parquet."""
    racine = _racine(racine)
    contrats = charger_contrats(racine)
    if contrat not in contrats:
        raise ValueError(f"contrat inconnu : {contrat}")
    c = contrats[contrat]
    if c["statut"] == "esquisse":
        raise ValueError(f"le contrat {contrat} est une esquisse : écriture refusée")
    if producteur != c["producteur"]:
        raise PermissionError(
            f"producteur {producteur!r} refusé pour {contrat} (producteur du contrat : {c['producteur']!r})"
        )
    con = duckdb.connect()
    rel = _relation(donnees, con)
    problemes = _verifier_schema(_types_relation(rel), c["colonnes"])
    if problemes:
        raise ValueError(f"schéma non conforme au contrat {contrat} : {'; '.join(problemes)}")
    _verifier_json(parametres)
    entrees_ok = _resoudre_entrees(entrees, racine)
    commit, propre = etat_du_code(racine)
    ident = identifiant(contrat, c["version"], parametres, entrees_ok, commit, propre)
    parquet = _chemin_sortie(contrats, contrat, ident, racine)
    manifeste_chemin = _chemin_manifeste(parquet)
    if parquet.exists() or manifeste_chemin.exists():
        raise FileExistsError(
            f"{parquet.name} existe déjà (écrasement refusé). S'il est incomplet ou écrit avec un "
            "code non propre, demander à l'utilisateur de le supprimer."
        )
    parquet.parent.mkdir(parents=True, exist_ok=True)
    tmp = parquet.with_name(parquet.name + ".tmp")
    tmp.unlink(missing_ok=True)
    try:
        rel.project(", ".join(_sql_id(col) for col in c["colonnes"])).write_parquet(
            str(tmp), compression="zstd"
        )
        nb_lignes = pq.ParquetFile(tmp).metadata.num_rows
        os.replace(tmp, parquet)
        manifeste = {
            "contrat": contrat,
            "version": c["version"],
            "identifiant": ident,
            "producteur": producteur,
            "mission": mission,
            "date_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "commit": commit,
            "code_propre": propre,
            "parametres": parametres,
            "entrees": _normaliser_entrees(entrees_ok),
            "nombre_lignes": nb_lignes,
            "colonnes": {col: spec["type"] for col, spec in c["colonnes"].items()},
        }
        _ecrire_atomique(
            manifeste_chemin, json.dumps(manifeste, sort_keys=True, indent=1, ensure_ascii=False)
        )
    except BaseException:
        tmp.unlink(missing_ok=True)
        if not manifeste_chemin.exists():
            parquet.unlink(missing_ok=True)  # fichier que nous venons de créer, sans manifeste
        raise
    return parquet


# 8. Vérifier --------------------------------------------------------------------------------


def _types_parquet(parquet: Path) -> dict[str, str]:
    """Types (noms du contrat) lus dans les métadonnées Parquet."""
    correspondance = {
        pa.types.is_string: "string",
        pa.types.is_large_string: "string",
        pa.types.is_int64: "int64",
        pa.types.is_float64: "float64",
        pa.types.is_boolean: "bool",
    }
    sortie = {}
    for champ in pq.read_schema(parquet):
        sortie[champ.name] = next(
            (nom for test, nom in correspondance.items() if test(champ.type)), str(champ.type)
        )
    return sortie


def _problemes_contenu(parquet: Path, c: dict) -> list[str]:
    """Contrôles complets par DuckDB : clé, vides, bornes, valeurs autorisées, NaN."""
    con = duckdb.connect()
    src = f"read_parquet({_sql_chaine(parquet.as_posix())})"
    problemes = []

    def compter(condition: str) -> int:
        return con.execute(f"SELECT count(*) FROM {src} WHERE {condition}").fetchone()[0]

    cle = ", ".join(_sql_id(k) for k in c["cle"])
    doublons = con.execute(
        f"SELECT count(*), coalesce(sum(n), 0) FROM "
        f"(SELECT count(*) AS n FROM {src} GROUP BY {cle} HAVING count(*) > 1)"
    ).fetchone()
    if doublons[0]:
        problemes.append(f"clé {c['cle']} en double : {doublons[0]} clés, {doublons[1]} lignes")
    for col, spec in c["colonnes"].items():
        q, type_ = _sql_id(col), spec["type"]
        if not spec.get("nullable", False):
            n = compter(f"{q} IS NULL")
            if n:
                problemes.append(f"colonne {col} : {n} valeurs vides (colonne non nullable)")
            if type_ == "string" and (n := compter(f"{q} = ''")):
                problemes.append(f"colonne {col} : {n} chaînes vides (colonne non nullable)")
        if type_ == "float64" and (n := compter(f"isnan({q})")):
            problemes.append(f"colonne {col} : {n} valeurs NaN")
        if type_ == "float64" and (n := compter(f"isinf({q})")):
            problemes.append(f"colonne {col} : {n} valeurs infinies (+inf ou -inf)")
        hors_nan = f"{q} IS NOT NULL" + (f" AND NOT isnan({q}) AND NOT isinf({q})" if type_ == "float64" else "")
        if "min" in spec and (n := compter(f"{hors_nan} AND {q} < {spec['min']}")):
            problemes.append(f"colonne {col} : {n} lignes sous le minimum {spec['min']}")
        if "max" in spec and (n := compter(f"{hors_nan} AND {q} > {spec['max']}")):
            problemes.append(f"colonne {col} : {n} lignes au-dessus du maximum {spec['max']}")
        if "valeurs" in spec:
            liste = ", ".join(_sql_chaine(v) for v in spec["valeurs"])
            if n := compter(f"{q} IS NOT NULL AND {q} NOT IN ({liste})"):
                problemes.append(f"colonne {col} : {n} lignes hors des valeurs {spec['valeurs']}")
    return problemes


def verifier(chemin, complet=False, racine=None) -> list[str]:
    """Liste des problèmes d'un fichier sous contrat (vide si tout va bien)."""
    racine = _racine(racine)
    parquet = _absolu(chemin, racine)
    if not parquet.is_file():
        return [f"fichier absent : {parquet.name}"]
    try:
        manifeste = _lire_manifeste(parquet)
    except FileNotFoundError:
        return [f"manifeste absent pour {parquet.name}"]
    except (OSError, ValueError) as e:
        return [f"manifeste illisible pour {parquet.name} : {e}"]
    contrats = charger_contrats(racine)
    nom = manifeste.get("contrat")
    if not isinstance(nom, str) or nom not in contrats:
        return [f"contrat {nom!r} du manifeste absent de {FICHIER_CONTRATS}"]
    c = contrats[nom]
    problemes = []
    if manifeste.get("version") != c["version"]:
        problemes.append(f"version {manifeste.get('version')} du manifeste, contrat en version {c['version']}")
    ident = manifeste.get("identifiant", "")
    if not isinstance(ident, str):
        return problemes + [f"identifiant du manifeste illisible : {ident!r}"]
    if parquet.name != f"{nom}__{ident[:8]}.parquet" or len(ident) != 64:
        problemes.append(f"identifiant du manifeste ({ident[:8]}) différent du nom de fichier {parquet.name}")
    try:
        types = _types_parquet(parquet)
        nb = pq.ParquetFile(parquet).metadata.num_rows
    except Exception as e:  # fichier Parquet illisible
        return problemes + [f"Parquet illisible : {e}"]
    problemes += _verifier_schema(types, c["colonnes"])
    if manifeste.get("nombre_lignes") != nb:
        problemes.append(f"nombre de lignes : manifeste {manifeste.get('nombre_lignes')}, Parquet {nb}")
    if complet and not problemes:
        problemes += _problemes_contenu(parquet, c)
    return problemes


# 9. Lire ------------------------------------------------------------------------------------


def lire(chemin, colonnes=None, racine=None):
    """Relation DuckDB d'un fichier vérifié (sans `complet`) ; avertit si le code n'était pas propre."""
    racine = _racine(racine)
    parquet = _absolu(chemin, racine)
    problemes = verifier(parquet, racine=racine)
    if problemes:
        raise ValueError(f"{parquet.name} non conforme : {'; '.join(problemes)}")
    if _lire_manifeste(parquet).get("code_propre") is not True:
        warnings.warn(
            f"{parquet.name} a été produit avec un code non propre : ne pas citer ses résultats",
            stacklevel=2,
        )
    rel = duckdb.connect().read_parquet(str(parquet))
    if colonnes:
        rel = rel.project(", ".join(_sql_id(col) for col in colonnes))
    return rel
