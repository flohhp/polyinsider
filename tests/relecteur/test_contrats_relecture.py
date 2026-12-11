"""Tests indépendants du relecteur pour polyinsider.contrats (écrits d'après le brief M0.3 et contrats.toml).

Les tests `xfail(strict=True)` documentent un défaut constaté dans missions/M0.3/relecture.md :
ils doivent passer au vert (et donc faire échouer le xfail strict) quand le défaut sera corrigé.
"""

import json
import os
import subprocess

import duckdb
import pandas as pd
import pytest

from polyinsider import contrats as ct

TOML = """
[contrats.t]
version = 1
statut = "fixe"
producteur = "p"
dossier = "d/t"
description = "test"
cle = ["a", "b"]
colonnes.a = { type = "string" }
colonnes.b = { type = "string", nullable = true }
colonnes.x = { type = "float64", min = 0 }
colonnes.n = { type = "int64", nullable = true, min = 1, max = 5 }
colonnes.s = { type = "string", valeurs = ["u", "v"] }
"""


def git(r, *args):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args],
                   cwd=r, check=True, capture_output=True)


def commit(r, msg="c"):
    git(r, "add", "-A")
    git(r, "commit", "-m", msg)


@pytest.fixture
def dep(tmp_path):
    (tmp_path / "docs").mkdir()
    (tmp_path / "src").mkdir()
    (tmp_path / "docs" / "contrats.toml").write_text(TOML, encoding="utf-8")
    (tmp_path / "src" / "m.py").write_text("A=1\n", encoding="utf-8")
    (tmp_path / "hors.txt").write_text("1", encoding="utf-8")
    git(tmp_path, "init", "-q")
    commit(tmp_path)
    return tmp_path


def df(**kw):
    d = pd.DataFrame({"a": ["k1", "k2"], "b": ["z", None], "x": [0.5, 1.5],
                      "n": pd.array([1, None], dtype="Int64"), "s": ["u", "v"]})
    for k, v in kw.items():
        d[k] = v
    return d


def ecr(dep, d=None, params=None, entrees=()):
    return ct.ecrire(df() if d is None else d, "t", params or {"k": 1}, list(entrees), "M0.3", "p", racine=dep)


def man(p):
    return p.with_name(p.name.replace(".parquet", ".manifest.json"))


# ---------- 1. identifiant ----------

def test_identifiant_ordre_cles_imbriquees_et_chemins_windows():
    e = [{"chemin": "data\\raw\\é.parquet", "empreinte": "h", "type": "brut"},
         {"chemin": "a", "empreinte": "g", "type": "contrat"}]
    i1 = ct.identifiant("t", 1, {"z": {"b": 1, "a": [1, 2]}, "y": "é"}, e, "c", True)
    i2 = ct.identifiant("t", 1, {"y": "é", "z": {"a": [1, 2], "b": 1}}, list(reversed(e)), "c", True)
    assert i1 == i2 and len(i1) == 64


def test_identifiant_distingue_bool_int_str_et_none():
    ids = {ct.identifiant("t", 1, {"p": v}, [], "c", True) for v in (True, 1, "1", None, "true", 0, False)}
    assert len(ids) == 7


def test_identifiant_sensible_a_empreinte_type_et_commit():
    base = [{"chemin": "a", "empreinte": "h", "type": "brut"}]
    r = ct.identifiant("t", 1, {}, base, "c", True)
    assert r != ct.identifiant("t", 1, {}, [{**base[0], "type": "contrat"}], "c", True)
    assert r != ct.identifiant("t", 1, {}, [{**base[0], "empreinte": "h2"}], "c", True)
    assert r != ct.identifiant("t", 1, {}, [], "c", True)
    assert r != ct.identifiant("t", 1, {}, base + base, "c", True)


# ---------- 2. cache d'empreinte ----------

def test_cache_refuse_fichier_modifie_meme_taille_autre_mtime(dep):
    f = dep / "b.bin"
    f.write_bytes(b"aaaa")
    e = ct.empreinte_brute("b.bin", ecrire_cache=True, racine=dep)
    f.write_bytes(b"bbbb")
    st = f.stat()
    os.utime(f, ns=(st.st_atime_ns, st.st_mtime_ns + 1))  # une seule nanoseconde d'écart
    with pytest.raises(RuntimeError):
        ct.empreinte_brute("b.bin", racine=dep)
    assert ct.empreinte_brute("b.bin", ecrire_cache=True, racine=dep) != e


def test_cache_cle_relative_identique_pour_chemin_absolu(dep):
    (dep / "b.bin").write_bytes(b"q")
    ct.empreinte_brute(dep / "b.bin", ecrire_cache=True, racine=dep)
    assert list(json.loads((dep / ct.CACHE_EMPREINTES).read_text("utf-8"))) == ["b.bin"]
    assert ct.empreinte_brute("b.bin", racine=dep)


def test_cache_corrompu_est_ignore_pas_cru(dep):
    (dep / "b.bin").write_bytes(b"q")
    c = dep / ct.CACHE_EMPREINTES
    c.parent.mkdir(parents=True)
    c.write_text('{"b.bin": {"empreinte": "faux", "taille": 1}}', encoding="utf-8")  # mtime absent
    with pytest.raises(RuntimeError):
        ct.empreinte_brute("b.bin", racine=dep)


@pytest.mark.xfail(strict=True, reason="chemin relatif avec '..' non contrôlé : clé de cache hors du dépôt")
def test_cache_refuse_chemin_relatif_hors_racine(tmp_path):
    racine = tmp_path / "depot"
    racine.mkdir()
    (tmp_path / "dehors.bin").write_bytes(b"q")
    with pytest.raises(ValueError):
        ct.empreinte_brute("../dehors.bin", ecrire_cache=True, racine=racine)


# ---------- 3. écriture atomique ----------

def test_echec_pendant_ecriture_manifeste_ne_laisse_rien(dep, monkeypatch):
    def boum(*a, **k):
        raise OSError("disque plein")
    monkeypatch.setattr(ct, "_ecrire_atomique", boum)
    with pytest.raises(OSError):
        ecr(dep)
    assert [p for p in (dep / "data").rglob("*") if p.is_file()] == []


def test_echec_avant_renommage_ne_laisse_pas_de_tmp(dep, monkeypatch):
    reel = os.replace
    def boum(a, b):
        raise OSError("x")
    monkeypatch.setattr(ct.os, "replace", boum)
    with pytest.raises(OSError):
        ecr(dep)
    monkeypatch.setattr(ct.os, "replace", reel)
    assert [p for p in (dep / "data").rglob("*") if p.is_file()] == []
    assert ecr(dep).is_file()  # et on peut recommencer


# ---------- 4. verifier(complet=True) ----------

_N = iter(range(10**6))


def pb(dep, d):
    return ct.verifier(ecr(dep, d, params={"k": next(_N)}), complet=True, racine=dep)


def test_complet_fichier_sain(dep):
    assert pb(dep, df()) == []


def test_complet_doublon_cle_composite_avec_null(dep):
    d = df(a=["k", "k"], b=pd.array([None, None], dtype="string"))
    assert any("double" in x for x in pb(dep, d))


def test_complet_doublon_cle_composite_sans_null_et_non_doublon(dep):
    assert any("double" in x for x in pb(dep, df(a=["k", "k"], b=["z", "z"])))
    assert pb(dep, df(a=["k", "k"], b=["z", "y"])) == []  # clé composite : pas un doublon


def test_complet_bornes_incluses_acceptees_et_depassements_refuses(dep):
    assert pb(dep, df(n=pd.array([1, 5], dtype="Int64"), x=[0.0, 3.0])) == []
    assert any("maximum" in x for x in pb(dep, df(n=pd.array([1, 6], dtype="Int64"))))
    assert any("minimum" in x for x in pb(dep, df(n=pd.array([0, 2], dtype="Int64"))))
    assert any("minimum" in x for x in pb(dep, df(x=[-1e-9, 1.0])))


def test_complet_valeurs_et_vides(dep):
    assert any("hors des valeurs" in x for x in pb(dep, df(s=["u", "U"])))
    assert any("vides" in x for x in pb(dep, df(x=[None, 1.0])))
    assert any("vides" in x for x in pb(dep, df(s=["u", None])))
    assert any("chaînes vides" in x for x in pb(dep, df(a=["k1", ""])))


def test_complet_ne_passe_pas_sur_fichier_sans_manifeste(dep):
    p = ecr(dep)
    man(p).unlink()
    assert ct.verifier(p, complet=True, racine=dep)


def test_complet_refuse_infini(dep):
    assert any("inf" in x.lower() for x in pb(dep, df(x=[float("inf"), 1.0])))


def test_verifier_manifeste_contrat_non_texte(dep):
    p = ecr(dep)
    m = json.loads(man(p).read_text("utf-8"))
    m["contrat"] = ["t"]
    man(p).write_text(json.dumps(m), encoding="utf-8")
    assert ct.verifier(p, racine=dep)


# ---------- 5. trouver ----------

def test_trouver_utilise_dernier_commit_src_pas_head(dep):
    p = ecr(dep)
    (dep / "hors.txt").write_text("2", encoding="utf-8")
    commit(dep)
    assert ct.trouver("t", {"k": 1}, [], racine=dep) == p
    (dep / "docs" / "contrats.toml").write_text(TOML + "\n# note\n", encoding="utf-8")
    commit(dep)
    assert ct.trouver("t", {"k": 1}, [], racine=dep) is None  # contrats.toml fait changer l'identifiant


def test_trouver_none_si_code_sale_puis_retrouve_si_propre(dep):
    p = ecr(dep)
    (dep / "src" / "m.py").write_text("A=2\n", encoding="utf-8")
    assert ct.trouver("t", {"k": 1}, [], racine=dep) is None
    (dep / "src" / "m.py").write_text("A=1\n", encoding="utf-8")
    assert ct.trouver("t", {"k": 1}, [], racine=dep) == p


def test_trouver_none_pour_manifeste_code_propre_false_ou_absent(dep):
    p = ecr(dep)
    m = json.loads(man(p).read_text("utf-8"))
    m["code_propre"] = False
    man(p).write_text(json.dumps(m), encoding="utf-8")
    assert ct.trouver("t", {"k": 1}, [], racine=dep) is None
    m["code_propre"] = "true"  # pas un vrai booléen
    man(p).write_text(json.dumps(m), encoding="utf-8")
    assert ct.trouver("t", {"k": 1}, [], racine=dep) is None
    man(p).write_text("[1]", encoding="utf-8")
    assert ct.trouver("t", {"k": 1}, [], racine=dep) is None
    man(p).unlink()
    assert ct.trouver("t", {"k": 1}, [], racine=dep) is None


def test_trouver_entree_brute_modifiee_donne_autre_identifiant(dep):
    (dep / "in.bin").write_bytes(b"1")
    ent = [{"chemin": "in.bin", "type": "brut"}]
    ct.empreinte_brute("in.bin", ecrire_cache=True, racine=dep)
    p = ecr(dep, entrees=ent)
    assert ct.trouver("t", {"k": 1}, ent, racine=dep) == p
    (dep / "in.bin").write_bytes(b"2")
    ct.empreinte_brute("in.bin", ecrire_cache=True, racine=dep)
    assert ct.trouver("t", {"k": 1}, ent, racine=dep) is None


def test_trouver_refuse_parquet_corrompu(dep):
    p = ecr(dep)
    p.write_bytes(b"PAR1 pas un parquet")
    assert ct.trouver("t", {"k": 1}, [], racine=dep) is None


def test_trouver_refuse_parquet_remplace_par_autre_schema(dep):
    p = ecr(dep)
    duckdb.sql("SELECT 'a' AS seul").write_parquet(str(p))
    assert ct.trouver("t", {"k": 1}, [], racine=dep) is None


def test_ecrire_propre_possible_apres_ecriture_sale_au_meme_commit(dep):
    (dep / "src" / "m.py").write_text("A=2\n", encoding="utf-8")
    sale = ecr(dep)
    (dep / "src" / "m.py").write_text("A=1\n", encoding="utf-8")
    propre = ecr(dep)  # doit produire un fichier distinct, réutilisable
    assert propre != sale and ct.trouver("t", {"k": 1}, [], racine=dep) == propre


# ---------- 6. id_trade = (transaction_hash, log_index), sans repli ----------
# (réécrit pour la décision du 2026-12-11 ; les anciens tests à six champs n'ont plus de sens
# et sont supprimés : familles h/c, sensibilité au marché, voir relecture.md « Relecture id_trade »)

def _sql_id(valeurs):
    requete = (f"SELECT {ct.id_trade_sql('h', 'li')} FROM "
               f"(SELECT * FROM (VALUES {valeurs}) t(h, li))")
    return duckdb.sql(requete).fetchall()[0][0]


def test_id_trade_valeur_de_reference_et_types_numeriques():
    import hashlib
    import numpy as np
    attendu = hashlib.sha256(b"0xabc|3").hexdigest()[:32]  # formule écrite à la main, pas via ct
    for index in (3, 3.0, np.int64(3), np.float64(3.0), np.int32(3), np.uint8(3)):
        assert ct.id_trade("0xabc", index) == attendu, repr(index)
    assert ct.id_trade("0xabc", pd.array([3], dtype="Int64")[0]) == attendu
    assert ct.id_trade("0xabc", 0) == hashlib.sha256(b"0xabc|0").hexdigest()[:32]
    assert ct.id_trade("0xabc", -0.0) == ct.id_trade("0xabc", 0)
    assert ct.id_trade("0xabc", 2**62) == hashlib.sha256(f"0xabc|{2**62}".encode()).hexdigest()[:32]


def test_id_trade_pas_de_collision_par_concatenation():
    # le log_index est un entier en dernier : « a|1 »+2 et « a »+« 1|2 » ne se rencontrent pas
    ids = {ct.id_trade("a|1", 2), ct.id_trade("a", 12), ct.id_trade("a1", 2), ct.id_trade("a", 1),
           ct.id_trade("a|", 12), ct.id_trade("a|1", 12), ct.id_trade("a|11", 2)}
    assert len(ids) == 7
    assert ct.id_trade("0xh", 1) != ct.id_trade("0xh", -1)


def test_id_trade_sql_egal_python_sur_types_varies():
    import numpy as np
    cas = [("0xAB", 0), ("0xab", 0), ("0xh|x", 7), ("", None)][:3]
    for h, i in cas:
        assert _sql_id(f"('{h}', {i}::BIGINT)") == ct.id_trade(h, i)
    # colonnes DOUBLE, entier signé, décimal, grand entier proche de 2**53
    for literal, valeur in [("3.0::DOUBLE", 3), ("3::TINYINT", 3), ("3.0::DECIMAL(5,1)", 3),
                            ("-5::BIGINT", -5), ("9007199254740993::BIGINT", 9007199254740993),
                            ("9223372036854775807::BIGINT", 2**63 - 1)]:
        assert _sql_id(f"('0xh', {literal})") == ct.id_trade("0xh", valeur), literal
    # DataFrame pandas : Int64 nullable, float64, numpy
    for col in (pd.array([3, 4], dtype="Int64"), pd.Series([3.0, 4.0]), pd.Series([3, 4], dtype="int32")):
        df = pd.DataFrame({"transaction_hash": ["0xh", "0xH"], "log_index": col})
        sql = duckdb.sql(f"SELECT {ct.id_trade_sql()} AS i FROM df").df()["i"].tolist()
        assert sql == ct.id_trades_pandas(df) == [ct.id_trade("0xh", 3), ct.id_trade("0xH", 4)]
    assert ct.id_trade("0xH", 3) != ct.id_trade("0xh", 3)  # pas de normalisation de casse (voir xfail)


@pytest.mark.parametrize("hash_, index", [
    ("0xh", float("inf")), ("0xh", float("-inf")), ("0xh", pd.NaT), ("0xh", [1]), ("0xh", {}),
    ("0xh", 2.0000001), ("0xh", "3.0"), ("0xh", ""),
])
def test_id_trade_refuse_les_log_index_invalides(hash_, index):
    with pytest.raises(ValueError):
        ct.id_trade(hash_, index)


def test_id_trade_refuse_les_hash_vides_pandas_et_numpy():
    import numpy as np
    for h in (None, "", float("nan"), np.nan):
        with pytest.raises(ValueError, match="transaction_hash vide"):
            ct.id_trade(h, 1)
    df = pd.DataFrame({"transaction_hash": pd.Series(["a", None], dtype=object), "log_index": [1, 2]})
    with pytest.raises(ValueError, match="transaction_hash vide sur 1"):
        ct.id_trades_pandas(df)


def test_id_trade_sql_refuse_les_valeurs_invalides():
    for valeurs in ["('0xh', 'abc')", "('0xh', 1e20::DOUBLE)", "('0xh', 'Infinity'::DOUBLE)",
                    "('0xh', 2.5::DECIMAL(5,1))", "(NULL, 1)", "('', 1)", "('0xh', NULL)"]:
        with pytest.raises(duckdb.Error):
            _sql_id(valeurs)


def test_id_trade_sql_erreur_meme_si_une_seule_ligne_est_mauvaise():
    df = pd.DataFrame({"transaction_hash": ["0xa", "0xb", "0xc"], "log_index": [1, None, 3]})
    with pytest.raises(duckdb.Error, match="log_index vide"):
        duckdb.sql(f"SELECT {ct.id_trade_sql()} FROM df").fetchall()


# --- défauts constatés (relecture.md, « Relecture id_trade ») ---

def test_id_trade_refuse_le_booleen_numpy():
    import numpy as np
    with pytest.raises(ValueError):
        ct.id_trade("0xh", np.True_)


def test_id_trade_pandas_refuse_une_colonne_booleenne_nullable():
    df = pd.DataFrame({"transaction_hash": ["a"], "log_index": pd.array([True], dtype="boolean")})
    with pytest.raises(ValueError):
        ct.id_trades_pandas(df)


@pytest.mark.parametrize("literal", ["true", "'3'", "'3.0'"])
def test_id_trade_sql_refuse_booleen_et_texte_comme_python(literal):
    with pytest.raises(duckdb.Error):
        _sql_id(f"('0xh', {literal})")


@pytest.mark.parametrize("hash_", [5, b"ab", 1.5, __import__("numpy").float32("nan")])
def test_id_trade_refuse_un_hash_non_texte(hash_):
    with pytest.raises(ValueError):
        ct.id_trade(hash_, 1)


def test_id_trade_hash_pd_na_donne_une_valueerror():
    with pytest.raises(ValueError, match="transaction_hash vide"):
        ct.id_trade(pd.NA, 1)


def test_id_trades_pandas_na_compte_comme_vide():
    df = pd.DataFrame({"transaction_hash": ["a", "b"], "log_index": pd.array([1, pd.NA], dtype="Int64")})
    with pytest.raises(ValueError, match="log_index vide sur 1"):
        ct.id_trades_pandas(df)


def test_id_trade_python_refuse_hors_bigint_comme_sql():
    for valeur in (2**70, 2**63, -2**63 - 1, float(2**63), 1e20):
        with pytest.raises(ValueError):
            ct.id_trade("0xh", valeur)
    # bornes incluses, identiques en SQL
    df = pd.DataFrame({"h": ["0xh", "0xh"], "li": pd.array([2**63 - 1, -2**63], dtype="Int64")})
    sql = duckdb.sql(f"SELECT {ct.id_trade_sql('h', 'li')} i FROM df").df()["i"].tolist()
    assert sql == [ct.id_trade("0xh", 2**63 - 1), ct.id_trade("0xh", -2**63)]
    for litteral in ("9223372036854775808::HUGEINT", "1e20::DOUBLE", "12345678901234567890::DECIMAL(38,0)"):
        with pytest.raises(duckdb.Error):
            _sql_id(f"('0xh', {litteral})")


@pytest.mark.xfail(strict=True, reason="SQL : un DECIMAL à fraction minuscule (3.0000000000000000001) passe le test d'entier par le détour DOUBLE et vaut 3 ; Python le refuse")
def test_id_trade_sql_decimal_non_entier_refuse_comme_python():
    import decimal
    with pytest.raises(ValueError):
        ct.id_trade("0xh", decimal.Decimal("3.0000000000000000001"))
    with pytest.raises(duckdb.Error):
        _sql_id("('0xh', 3.0000000000000000001::DECIMAL(30,19))")


@pytest.mark.xfail(strict=True, reason="pas de normalisation de casse : 0xAB et 0xab donnent deux identifiants (Q7)")
def test_id_trade_insensible_a_la_casse_hex():
    assert ct.id_trade("0xAB", 1) == ct.id_trade("0xab", 1)


# ---------- code_propre dans l'identifiant (après corrections) ----------

def test_identifiant_depend_de_code_propre():
    assert ct.identifiant("t", 1, {}, [], "c", True) != ct.identifiant("t", 1, {}, [], "c", False)


def test_fichier_sale_et_fichier_propre_ont_deux_noms_et_seul_le_propre_est_retrouve(dep):
    (dep / "src" / "m.py").write_text("A=2\n", encoding="utf-8")
    sale = ecr(dep)
    (dep / "src" / "m.py").write_text("A=1\n", encoding="utf-8")
    assert ct.trouver("t", {"k": 1}, [], racine=dep) is None
    propre = ecr(dep)
    assert propre.name != sale.name and sale.is_file()
    assert ct.trouver("t", {"k": 1}, [], racine=dep) == propre
    assert json.loads(man(propre).read_text("utf-8"))["code_propre"] is True
    assert json.loads(man(sale).read_text("utf-8"))["code_propre"] is False


def test_manifeste_falsifie_code_propre_true_sur_fichier_sale_non_retrouve(dep):
    (dep / "src" / "m.py").write_text("A=2\n", encoding="utf-8")
    sale = ecr(dep)
    m = json.loads(man(sale).read_text("utf-8"))
    m["code_propre"] = True  # falsification : le nom de fichier porte l'identifiant « sale »
    man(sale).write_text(json.dumps(m), encoding="utf-8")
    (dep / "src" / "m.py").write_text("A=1\n", encoding="utf-8")
    assert ct.trouver("t", {"k": 1}, [], racine=dep) is None


def test_trouver_contrat_inconnu_leve_une_erreur(dep):
    with pytest.raises(ValueError, match="inconnu"):
        ct.trouver("nimporte", {}, [], racine=dep)
