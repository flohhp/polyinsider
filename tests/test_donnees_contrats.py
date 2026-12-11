"""Tests du module polyinsider.contrats (dossier temporaire, petit dépôt Git de test)."""

import itertools
import json
import os
import subprocess
import warnings

import duckdb
import pandas as pd
import pytest

from polyinsider import contrats as ct

CONTRATS_TOML = """
[contrats.essai]
version = 1
statut = "fixe"
producteur = "ingenieur-donnees"
dossier = "donnees/essai"
description = "contrat de test"
cle = ["id"]
colonnes.id = { type = "string" }
colonnes.ts = { type = "int64" }
colonnes.cote = { type = "string", valeurs = ["token1", "token2"] }
colonnes.prix = { type = "float64", min = 0, max = 1 }
colonnes.note = { type = "string", nullable = true }
colonnes.ok = { type = "bool" }

[contrats.brouillon]
version = 0
statut = "esquisse"
producteur = "x"
dossier = "donnees/brouillon"
description = "esquisse"
cle = ["id"]
colonnes.id = { type = "string" }
"""


def git(racine, *args):
    subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@t", *args],
        cwd=racine, check=True, capture_output=True,
    )


def commiter(racine, message="x"):
    git(racine, "add", "-A")
    git(racine, "commit", "-m", message)


@pytest.fixture
def racine(tmp_path):
    (tmp_path / "docs").mkdir()
    (tmp_path / "src").mkdir()
    (tmp_path / "docs" / "contrats.toml").write_text(CONTRATS_TOML, encoding="utf-8")
    (tmp_path / "src" / "mod.py").write_text("A = 1\n", encoding="utf-8")
    (tmp_path / "autre.txt").write_text("a\n", encoding="utf-8")
    git(tmp_path, "init", "-q")
    commiter(tmp_path, "debut")
    return tmp_path


def df_ok(**remplacements):
    df = pd.DataFrame({
        "id": ["a", "b", "c"],
        "ts": [1, 2, 3],
        "cote": ["token1", "token2", "token1"],
        "prix": [0.1, 0.5, 0.9],
        "note": ["x", None, "y"],
        "ok": [True, False, True],
    })
    for k, v in remplacements.items():
        df[k] = v
    return df


def ecrire(racine, df=None, parametres=None, entrees=(), **kw):
    return ct.ecrire(
        df_ok() if df is None else df, "essai", parametres or {"p": 1}, list(entrees),
        "M0.3", "ingenieur-donnees", racine=racine, **kw,
    )


def fichiers(racine):
    return sorted(p.name for p in (racine / "data").rglob("*") if p.is_file())


# --- écrire, vérifier, lire ----------------------------------------------------------------


def test_ecrire_verifier_lire(racine):
    p = ecrire(racine)
    assert p.parent == racine / "data" / "processed" / "donnees" / "essai"
    assert p.name.startswith("essai__") and p.suffix == ".parquet"
    assert ct.verifier(p, racine=racine) == []
    assert ct.verifier(p, complet=True, racine=racine) == []
    m = json.loads(p.with_name(p.name.replace(".parquet", ".manifest.json")).read_text("utf-8"))
    assert m["nombre_lignes"] == 3 and m["code_propre"] is True and m["version"] == 1
    assert m["colonnes"]["prix"] == "float64" and m["identifiant"][:8] in p.name
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        rel = ct.lire(p, racine=racine)
        assert rel.count("*").fetchall()[0][0] == 3
        assert ct.lire(p, colonnes=["id", "prix"], racine=racine).columns == ["id", "prix"]


def test_ecrire_relation_duckdb(racine):
    rel = duckdb.sql(
        "SELECT 'a' AS id, 1::BIGINT AS ts, 'token1' AS cote, 0.5::DOUBLE AS prix, "
        "NULL::VARCHAR AS note, true AS ok"
    )
    p = ecrire(racine, rel)
    assert ct.verifier(p, complet=True, racine=racine) == []


# --- identifiant et trouver ---------------------------------------------------------------


def test_trouver_meme_entrees(racine):
    (racine / "brut.bin").write_bytes(b"abc")
    ct.empreinte_brute("brut.bin", ecrire_cache=True, racine=racine)
    entrees = [{"chemin": "brut.bin", "type": "brut"}]
    assert ct.trouver("essai", {"p": 1}, entrees, racine=racine) is None
    p = ecrire(racine, entrees=entrees)
    assert ct.trouver("essai", {"p": 1}, entrees, racine=racine) == p
    assert ct.trouver("essai", {"p": 2}, entrees, racine=racine) is None
    assert ct.trouver("essai", {"p": 1}, [], racine=racine) is None


def test_identifiant_sensible_et_canonique():
    e1 = {"chemin": "a/b", "empreinte": "1", "type": "brut"}
    e2 = {"chemin": "c", "empreinte": "2", "type": "contrat"}
    base = ct.identifiant("c", 1, {"a": 1, "b": 2}, [e1, e2], "k", True)
    assert base == ct.identifiant("c", 1, {"b": 2, "a": 1}, [e2, e1], "k", True)
    assert base == ct.identifiant("c", 1, {"a": 1, "b": 2}, [{**e1, "chemin": "a\\b"}, e2], "k", True)
    assert base != ct.identifiant("c", 1, {"a": 1, "b": 3}, [e1, e2], "k", True)
    assert base != ct.identifiant("c", 1, {"a": 1, "b": 2}, [{**e1, "empreinte": "9"}, e2], "k", True)
    assert base != ct.identifiant("c", 2, {"a": 1, "b": 2}, [e1, e2], "k", True)
    assert base != ct.identifiant("c", 1, {"a": 1, "b": 2}, [e1, e2], "autre", True)
    assert base != ct.identifiant("d", 1, {"a": 1, "b": 2}, [e1, e2], "k", True)
    assert base != ct.identifiant("c", 1, {"a": 1, "b": 2}, [e1, e2], "k", False)


def test_identifiant_refuse_types_non_json():
    with pytest.raises(TypeError):
        ct.identifiant("c", 1, {"a": {1, 2}}, [], "k", True)
    with pytest.raises(TypeError):
        ct.identifiant("c", 1, {"a": float("nan")}, [], "k", True)
    with pytest.raises(TypeError):
        ct.identifiant("c", 1, {1: "a"}, [], "k", True)


def test_identifiant_stable_apres_commit_hors_src(racine):
    avant = ct.etat_du_code(racine)
    (racine / "autre.txt").write_text("b\n", encoding="utf-8")
    commiter(racine, "hors src")
    assert ct.etat_du_code(racine) == avant
    (racine / "src" / "mod.py").write_text("A = 2\n", encoding="utf-8")
    commiter(racine, "src")
    commit, propre = ct.etat_du_code(racine)
    assert commit != avant[0] and propre


def test_trouver_apres_commit_hors_src_et_src(racine):
    p = ecrire(racine)
    (racine / "autre.txt").write_text("b\n", encoding="utf-8")
    commiter(racine, "hors src")
    assert ct.trouver("essai", {"p": 1}, [], racine=racine) == p
    (racine / "src" / "mod.py").write_text("A = 2\n", encoding="utf-8")
    commiter(racine, "src")
    assert ct.trouver("essai", {"p": 1}, [], racine=racine) is None


def test_etat_du_code_fichier_non_suivi_dans_src(racine):
    (racine / "src" / "nouveau.py").write_text("B = 1\n", encoding="utf-8")
    assert ct.etat_du_code(racine)[1] is False


def test_trouver_none_si_code_non_propre(racine):
    ecrire(racine)
    (racine / "src" / "mod.py").write_text("A = 3\n", encoding="utf-8")
    assert ct.trouver("essai", {"p": 1}, [], racine=racine) is None


def test_trouver_none_si_ecrit_avec_code_non_propre(racine):
    (racine / "src" / "mod.py").write_text("A = 3\n", encoding="utf-8")
    p = ecrire(racine)
    manifeste = json.loads(p.with_name(p.name.replace(".parquet", ".manifest.json")).read_text("utf-8"))
    assert manifeste["code_propre"] is False
    with pytest.warns(UserWarning, match="code non propre"):
        ct.lire(p, racine=racine)
    # le code redevient propre au même commit : le fichier sale n'est jamais repris
    (racine / "src" / "mod.py").write_text("A = 1\n", encoding="utf-8")
    assert ct.etat_du_code(racine)[1] is True
    assert ct.trouver("essai", {"p": 1}, [], racine=racine) is None


def test_ecriture_sale_puis_propre_coexistent(racine):
    (racine / "src" / "mod.py").write_text("A = 3\n", encoding="utf-8")
    sale = ecrire(racine)
    (racine / "src" / "mod.py").write_text("A = 1\n", encoding="utf-8")
    assert ct.trouver("essai", {"p": 1}, [], racine=racine) is None
    propre = ecrire(racine)
    assert propre != sale and sale.exists() and propre.exists()
    assert ct.trouver("essai", {"p": 1}, [], racine=racine) == propre


def test_trouver_none_si_manifeste_absent_ou_illisible(racine):
    p = ecrire(racine)
    m = p.with_name(p.name.replace(".parquet", ".manifest.json"))
    m.write_text("pas du json", encoding="utf-8")
    assert ct.trouver("essai", {"p": 1}, [], racine=racine) is None
    m.unlink()
    assert ct.trouver("essai", {"p": 1}, [], racine=racine) is None


def test_entree_de_type_contrat_chainage(racine):
    p1 = ecrire(racine)
    m1 = json.loads(p1.with_name(p1.name.replace(".parquet", ".manifest.json")).read_text("utf-8"))
    rel = p1.relative_to(racine).as_posix()
    p2 = ecrire(racine, parametres={"p": 2}, entrees=[{"chemin": rel, "type": "contrat"}])
    m2 = json.loads(p2.with_name(p2.name.replace(".parquet", ".manifest.json")).read_text("utf-8"))
    assert m2["entrees"] == [{"chemin": rel, "empreinte": m1["identifiant"], "type": "contrat"}]
    assert ct.trouver("essai", {"p": 2}, [{"chemin": rel.replace("/", "\\"), "type": "contrat"}],
                      racine=racine) == p2


# --- schéma et contrat --------------------------------------------------------------------


def test_schema_refuse(racine):
    with pytest.raises(ValueError, match="manquantes"):
        ecrire(racine, df_ok().drop(columns=["prix"]))
    with pytest.raises(ValueError, match="en trop"):
        ecrire(racine, df_ok().assign(extra=1))
    with pytest.raises(ValueError, match="colonne ts : type string"):
        ecrire(racine, df_ok(ts=["1", "2", "3"]))
    with pytest.raises(ValueError, match="colonne ts : type float64"):
        ecrire(racine, df_ok(ts=[1.0, 2.0, 3.0]))
    assert fichiers(racine) == []


def test_producteur_et_esquisse_refuses(racine):
    with pytest.raises(PermissionError):
        ct.ecrire(df_ok(), "essai", {}, [], "M0.3", "ingenieur-signaux", racine=racine)
    with pytest.raises(ValueError, match="esquisse"):
        ct.ecrire(pd.DataFrame({"id": ["a"]}), "brouillon", {}, [], "M0.3", "x", racine=racine)
    with pytest.raises(ValueError, match="inconnu"):
        ct.ecrire(df_ok(), "nimporte", {}, [], "M0.3", "x", racine=racine)
    assert fichiers(racine) == []


def test_refus_d_ecraser_sans_tmp(racine):
    p = ecrire(racine)
    avant = p.read_bytes()
    with pytest.raises(FileExistsError):
        ecrire(racine)
    assert p.read_bytes() == avant
    assert not [f for f in fichiers(racine) if f.endswith(".tmp")]
    # un fichier incomplet (sans manifeste) est aussi refusé
    p.with_name(p.name.replace(".parquet", ".manifest.json")).unlink()
    with pytest.raises(FileExistsError):
        ecrire(racine)


def test_version_differente_refusee(racine):
    p = ecrire(racine)
    toml = racine / "docs" / "contrats.toml"
    toml.write_text(CONTRATS_TOML.replace("version = 1\nstatut = \"fixe\"", "version = 2\nstatut = \"fixe\""),
                    encoding="utf-8")
    assert any("version" in pb for pb in ct.verifier(p, racine=racine))
    with pytest.raises(ValueError, match="version"):
        ct.lire(p, racine=racine)
    # manifeste modifié
    toml.write_text(CONTRATS_TOML, encoding="utf-8")
    m = p.with_name(p.name.replace(".parquet", ".manifest.json"))
    data = json.loads(m.read_text("utf-8"))
    data["version"] = 7
    m.write_text(json.dumps(data), encoding="utf-8")
    assert any("version" in pb for pb in ct.verifier(p, racine=racine))


def test_manifeste_absent_refuse(racine):
    p = ecrire(racine)
    p.with_name(p.name.replace(".parquet", ".manifest.json")).unlink()
    assert any("manifeste absent" in pb for pb in ct.verifier(p, racine=racine))
    with pytest.raises(ValueError, match="manifeste absent"):
        ct.lire(p, racine=racine)


def test_identifiant_different_du_nom_de_fichier(racine):
    p = ecrire(racine)
    m = p.with_name(p.name.replace(".parquet", ".manifest.json"))
    data = json.loads(m.read_text("utf-8"))
    data["identifiant"] = "0" * 64
    m.write_text(json.dumps(data), encoding="utf-8")
    assert any("identifiant" in pb for pb in ct.verifier(p, racine=racine))


# --- vérification complète ----------------------------------------------------------------


COMPTEUR = itertools.count()


def probleme_complet(racine, df):
    """Écrit un fichier sans contrôle de contenu (écriture directe) et renvoie les problèmes."""
    p = ecrire(racine, df, parametres={"p": next(COMPTEUR)})
    return ct.verifier(p, complet=True, racine=racine)


def test_complet_prix_hors_bornes(racine):
    pb = probleme_complet(racine, df_ok(prix=[0.1, 1.5, -0.2]))
    assert any("prix" in x and "2 lignes" not in x and "maximum" in x for x in pb)
    assert any("prix" in x and "minimum" in x for x in pb)


def test_complet_cle_en_double(racine):
    pb = probleme_complet(racine, df_ok(id=["a", "a", "b"]))
    assert any("en double" in x and "1 clés, 2 lignes" in x for x in pb)


def test_complet_vide_non_nullable(racine):
    pb = probleme_complet(racine, df_ok(ts=pd.array([1, None, 3], dtype="Int64")))
    assert any("colonne ts" in x and "1 valeurs vides" in x for x in pb)
    pb = probleme_complet(racine, df_ok(id=["a", None, "c"]))
    assert any("colonne id" in x and "vides" in x for x in pb)  # colonne de clé
    pb = probleme_complet(racine, df_ok(id=["a", "", "c"]))
    assert any("colonne id" in x and "chaînes vides" in x for x in pb)


def test_complet_valeurs_et_vide_dans_colonne_a_valeurs(racine):
    pb = probleme_complet(racine, df_ok(cote=["token1", "token9", "token1"]))
    assert any("colonne cote" in x and "1 lignes hors" in x for x in pb)
    pb = probleme_complet(racine, df_ok(cote=["token1", None, "token1"]))
    assert any("colonne cote" in x and "vides" in x for x in pb)


def test_complet_nan(racine):
    rel = duckdb.sql(
        "SELECT 'a' AS id, 1::BIGINT AS ts, 'token1' AS cote, 'NaN'::DOUBLE AS prix, "
        "NULL::VARCHAR AS note, true AS ok"
    )
    pb = ct.verifier(ecrire(racine, rel), complet=True, racine=racine)
    assert any("colonne prix" in x and "1 valeurs NaN" in x for x in pb)
    assert not any("maximum" in x for x in pb)  # un NaN n'est pas compté deux fois


def test_complet_nullable_accepte_vide(racine):
    assert probleme_complet(racine, df_ok(note=pd.array([None, None, None], dtype="string"))) == []


# --- empreinte brute ----------------------------------------------------------------------


def test_empreinte_erreur_sans_cache(racine):
    (racine / "f.bin").write_bytes(b"abc")
    with pytest.raises(RuntimeError, match="empreinte absente pour f.bin : demander à ingenieur-donnees"):
        ct.empreinte_brute("f.bin", racine=racine)
    assert not (racine / ct.CACHE_EMPREINTES).exists()


def test_empreinte_stable_et_cache(racine):
    (racine / "f.bin").write_bytes(b"abc")
    e = ct.empreinte_brute("f.bin", ecrire_cache=True, racine=racine)
    assert e == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    assert ct.empreinte_brute("f.bin", racine=racine) == e
    assert ct.empreinte_brute(racine / "f.bin", racine=racine) == e  # chemin absolu, même clé
    cache = json.loads((racine / ct.CACHE_EMPREINTES).read_text("utf-8"))
    assert list(cache) == ["f.bin"] and cache["f.bin"]["taille"] == 3


def test_empreinte_recalculee_si_fichier_change(racine):
    f = racine / "f.bin"
    f.write_bytes(b"abc")
    e1 = ct.empreinte_brute("f.bin", ecrire_cache=True, racine=racine)
    # même taille, autre contenu, autre date
    f.write_bytes(b"abd")
    st = f.stat()
    os.utime(f, ns=(st.st_atime_ns, st.st_mtime_ns + 5_000_000_000))
    with pytest.raises(RuntimeError, match="absente"):
        ct.empreinte_brute("f.bin", racine=racine)
    e2 = ct.empreinte_brute("f.bin", ecrire_cache=True, racine=racine)
    assert e2 != e1
    # autre taille, même date
    st = f.stat()
    f.write_bytes(b"abdd")
    os.utime(f, ns=(st.st_atime_ns, st.st_mtime_ns))
    with pytest.raises(RuntimeError, match="absente"):
        ct.empreinte_brute("f.bin", racine=racine)
    assert ct.empreinte_brute("f.bin", ecrire_cache=True, racine=racine) != e2


def test_chemin_avec_accents_et_espaces(racine):
    dossier = racine / "données brutes é"
    dossier.mkdir()
    (dossier / "été 1.bin").write_bytes(b"xyz")
    rel = "données brutes é/été 1.bin"
    e = ct.empreinte_brute(rel, ecrire_cache=True, racine=racine)
    assert rel in json.loads((racine / ct.CACHE_EMPREINTES).read_text("utf-8"))
    entrees = [{"chemin": rel.replace("/", "\\"), "type": "brut"}]
    p = ecrire(racine, entrees=entrees)
    m = json.loads(p.with_name(p.name.replace(".parquet", ".manifest.json")).read_text("utf-8"))
    assert m["entrees"] == [{"chemin": rel, "empreinte": e, "type": "brut"}]
    assert ct.trouver("essai", {"p": 1}, entrees, racine=racine) == p


def test_racine_avec_accents_et_espaces(tmp_path):
    base = tmp_path / "dépôt é test"
    base.mkdir()
    (base / "docs").mkdir()
    (base / "src").mkdir()
    (base / "docs" / "contrats.toml").write_text(CONTRATS_TOML, encoding="utf-8")
    (base / "src" / "m.py").write_text("A=1\n", encoding="utf-8")
    git(base, "init", "-q")
    commiter(base)
    p = ecrire(base)
    assert ct.verifier(p, complet=True, racine=base) == []
    assert ct.lire(p, racine=base).count("*").fetchall()[0][0] == 3


# --- id_trade -----------------------------------------------------------------------------


def lignes_trade():
    return pd.DataFrame({
        "transaction_hash": ["0xh1", "0xh1", "0xh2", "0xhé ü"],
        "log_index": [0, 1, 7, 123456789],
        "wallet": ["0xw1", "0xw1", "0xw2", "0xw3"],
        "cote": ["token1", "token2", "token1", "token2"],
    })


def test_id_trade_python_egal_duckdb():
    df = lignes_trade()
    attendu = duckdb.sql(f"SELECT {ct.id_trade_sql()} AS i FROM df").df()["i"].tolist()
    assert attendu == ct.id_trades_pandas(df)
    assert attendu == [ct.id_trade(h, i) for h, i in zip(df["transaction_hash"], df["log_index"])]
    assert all(len(i) == 32 for i in attendu) and len(set(attendu)) == 4
    # noms de colonnes personnalisés
    autre = df.rename(columns={"transaction_hash": "h", "log_index": "li"})
    assert duckdb.sql(f"SELECT {ct.id_trade_sql('h', 'li')} AS i FROM autre").df()["i"].tolist() == attendu


def test_id_trade_sensible_a_chaque_champ_et_seuls_ces_champs():
    ref = ct.id_trade("0xh", 3)
    assert ref == ct.id_trade("0xh", 3) == ct.id_trade("0xh", 3.0)
    assert ct.id_trade("0xh2", 3) != ref
    assert ct.id_trade("0xh", 4) != ref
    # wallet et cote ne comptent pas : mêmes hash et log_index, même identifiant
    df = pd.DataFrame({"transaction_hash": ["0xh", "0xh"], "log_index": [3, 3],
                       "wallet": ["a", "b"], "cote": ["token1", "token2"]})
    assert len(set(ct.id_trades_pandas(df))) == 1


@pytest.mark.parametrize("hash_, index, texte", [
    (None, 1, "transaction_hash vide"), ("", 1, "transaction_hash vide"),
    (float("nan"), 1, "transaction_hash vide"),
    ("0xh", None, "log_index vide"), ("0xh", float("nan"), "log_index vide"),
    ("0xh", 1.5, "entier"), ("0xh", True, "entier"), ("0xh", "3", "entier"),
])
def test_id_trade_erreurs_claires_python(hash_, index, texte):
    with pytest.raises(ValueError, match=texte):
        ct.id_trade(hash_, index)


def test_id_trade_erreurs_claires_pandas():
    df = pd.DataFrame({"transaction_hash": ["0xh", None, "", "0xk"], "log_index": [1, 2, None, 4]})
    with pytest.raises(ValueError, match="transaction_hash vide sur 2 lignes"):
        ct.id_trades_pandas(df)
    df = pd.DataFrame({"transaction_hash": ["0xh", "0xk"], "log_index": [1.0, float("nan")]})
    with pytest.raises(ValueError, match="log_index vide sur 1 lignes"):
        ct.id_trades_pandas(df)
    assert ct.id_trades_pandas(pd.DataFrame({"transaction_hash": ["0xh"], "log_index": [2.0]})) == [
        ct.id_trade("0xh", 2)]


@pytest.mark.parametrize("valeurs, texte", [
    ("(NULL::VARCHAR, 1)", "transaction_hash vide"), ("('', 1)", "transaction_hash vide"),
    ("('0xh', NULL::BIGINT)", "log_index vide"), ("('0xh', 'NaN'::DOUBLE)", "log_index vide"),
    ("('0xh', 1.5::DOUBLE)", "entier"),
])
def test_id_trade_erreurs_claires_sql(valeurs, texte):
    requete = (f"SELECT {ct.id_trade_sql('h', 'li')} FROM "
               f"(SELECT * FROM (VALUES {valeurs}) t(h, li))")
    with pytest.raises(duckdb.Error, match=texte):
        duckdb.sql(requete).fetchall()


# --- id_trade : corrections après relecture ----------------------------------------------

import numpy as np  # noqa: E402

VALEURS_REFERENCE = [  # calculées indépendamment par hashlib.sha256(f"{hash}|{index}")[:32]
    ("0xabc", 3, "690f5f9f674eaafbc71198a5094584e9"),
    ("0xabc", 0, "2e3e8dd0f9bc9a58bbc0b83df96464b7"),
    ("0xdef", -1, "c5bb28a0158e077031e86c73dbe354ab"),
    ("0xabc", 2**63 - 1, "ab52710163bf68d8bd434dade4085310"),
]


def sql_id(valeur_sql, hash_sql="'0xabc'"):
    """Exécute le fragment SQL sur une ligne (hash, log_index) donnée en SQL."""
    sql = ct.id_trade_sql("h", "li")
    return duckdb.sql(f"SELECT {sql} FROM (SELECT {hash_sql} AS h, {valeur_sql} AS li)").fetchall()[0][0]


@pytest.mark.parametrize("h, i, attendu", VALEURS_REFERENCE)
def test_id_trade_valeurs_absolues(h, i, attendu):
    assert ct.id_trade(h, i) == attendu
    assert sql_id(f"{i}::BIGINT", f"'{h}'") == attendu
    assert ct.id_trades_pandas(pd.DataFrame({"transaction_hash": [h], "log_index": [i]})) == [attendu]


@pytest.mark.parametrize("valeur", [
    "3", "3::DOUBLE", "3::FLOAT", "3::TINYINT", "3::UBIGINT", "3.0::DECIMAL(5,1)", "3::HUGEINT",
])
def test_id_trade_sql_types_numeriques_valides(valeur):
    assert sql_id(valeur) == "690f5f9f674eaafbc71198a5094584e9"


@pytest.mark.parametrize("valeur, texte", [
    ("'3'", "numérique"), ("'3.0'", "numérique"), ("true", "numérique"),
    ("1.5::DOUBLE", "entier"), ("1e20::DOUBLE", "hors plage"),
    ("9223372036854775808::UBIGINT", "hors plage"), ("NULL::BIGINT", "vide"),
])
def test_id_trade_sql_refuse_comme_python(valeur, texte):
    with pytest.raises(duckdb.Error, match=texte):
        sql_id(valeur)


@pytest.mark.parametrize("hash_sql", ["5", "1.5::DOUBLE", "true", "'0xab'::BLOB"])
def test_id_trade_sql_hash_non_texte(hash_sql):
    with pytest.raises(duckdb.Error, match="VARCHAR"):
        sql_id("1", hash_sql)


@pytest.mark.parametrize("index", [
    np.True_, np.False_, True, False, "3", "3.0", b"3", 1.5, float("inf"), 2**63, -(2**63) - 1,
    1e20, np.float32(1.5),
])
def test_id_trade_python_refuse_index(index):
    with pytest.raises(ValueError, match="log_index"):
        ct.id_trade("0xabc", index)


@pytest.mark.parametrize("index", [3, 3.0, np.int64(3), np.int32(3), np.uint8(3), np.float64(3.0)])
def test_id_trade_python_accepte_entiers(index):
    assert ct.id_trade("0xabc", index) == "690f5f9f674eaafbc71198a5094584e9"


@pytest.mark.parametrize("hash_", [5, b"ab", 1.5, np.float32("nan"), np.str_("")])
def test_id_trade_refuse_hash_non_texte_ou_vide(hash_):
    with pytest.raises(ValueError, match="transaction_hash"):
        ct.id_trade(hash_, 1)


def test_id_trade_pd_na():
    with pytest.raises(ValueError, match="transaction_hash vide"):
        ct.id_trade(pd.NA, 1)
    with pytest.raises(ValueError, match="log_index vide"):
        ct.id_trade("0xabc", pd.NA)


def test_id_trade_pandas_booleen_na_et_int64():
    with pytest.raises(ValueError, match="log_index"):
        ct.id_trades_pandas(pd.DataFrame({"transaction_hash": ["a", "b"],
                                          "log_index": pd.array([True, False], dtype="boolean")}))
    with pytest.raises(ValueError, match="log_index"):
        ct.id_trades_pandas(pd.DataFrame({"transaction_hash": ["a", "b"], "log_index": [True, False]}))
    df = pd.DataFrame({"transaction_hash": ["a", "b", "c"],
                       "log_index": pd.array([1, None, pd.NA], dtype="Int64")})
    with pytest.raises(ValueError, match="log_index vide sur 2 lignes"):
        ct.id_trades_pandas(df)
    df = pd.DataFrame({"transaction_hash": pd.array(["a", pd.NA], dtype="string"), "log_index": [1, 2]})
    with pytest.raises(ValueError, match="transaction_hash vide sur 1 lignes"):
        ct.id_trades_pandas(df)
    ok = pd.DataFrame({"transaction_hash": ["0xabc"], "log_index": pd.array([3], dtype="Int64")})
    assert ct.id_trades_pandas(ok) == ["690f5f9f674eaafbc71198a5094584e9"]


# --- corrections après relecture ----------------------------------------------------------


def test_trouver_refuse_parquet_corrompu_ou_remplace(racine):
    p = ecrire(racine)
    sauvegarde = p.read_bytes()
    p.write_bytes(b"n'importe quoi")
    assert ct.trouver("essai", {"p": 1}, [], racine=racine) is None
    duckdb.sql("SELECT 'a' AS id").write_parquet(str(p))
    assert ct.trouver("essai", {"p": 1}, [], racine=racine) is None
    p.write_bytes(sauvegarde)
    assert ct.trouver("essai", {"p": 1}, [], racine=racine) == p


def test_trouver_contrat_inconnu_leve_une_erreur(racine):
    with pytest.raises(ValueError, match="inconnu"):
        ct.trouver("essay", {}, [], racine=racine)


def test_complet_refuse_infini(racine):
    rel = duckdb.sql(
        "SELECT 'a' AS id, 1::BIGINT AS ts, 'token1' AS cote, 'inf'::DOUBLE AS prix, "
        "NULL::VARCHAR AS note, true AS ok"
    )
    pb = ct.verifier(ecrire(racine, rel), complet=True, racine=racine)
    assert any("colonne prix" in x and "1 valeurs infinies" in x for x in pb)
    assert not any("maximum" in x for x in pb)
    rel = duckdb.sql(
        "SELECT 'a' AS id, 1::BIGINT AS ts, 'token1' AS cote, '-inf'::DOUBLE AS prix, "
        "NULL::VARCHAR AS note, true AS ok"
    )
    pb = ct.verifier(ecrire(racine, rel, parametres={"p": 2}), complet=True, racine=racine)
    assert any("colonne prix" in x and "infinies" in x for x in pb)


@pytest.mark.parametrize("champ, valeur", [
    ("contrat", ["x"]), ("contrat", {"a": 1}), ("contrat", 3), ("identifiant", ["x"]),
    ("identifiant", 5), ("version", ["x"]), ("nombre_lignes", {"a": 1}),
])
def test_verifier_manifeste_mal_forme_ne_plante_pas(racine, champ, valeur):
    p = ecrire(racine)
    m = p.with_name(p.name.replace(".parquet", ".manifest.json"))
    data = json.loads(m.read_text("utf-8"))
    data[champ] = valeur
    m.write_text(json.dumps(data), encoding="utf-8")
    assert ct.verifier(p, racine=racine)
    assert ct.verifier(p, complet=True, racine=racine)
    assert ct.trouver("essai", {"p": 1}, [], racine=racine) is None
