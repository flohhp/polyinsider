"""Tests de la production du contrat `marches` (petit Parquet brut en dossier temporaire)."""

import shutil
import subprocess

import duckdb
import pytest

from polyinsider import contrats as ct
from polyinsider.data import marches


def git(racine, *args):
    subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@t", *args],
        cwd=racine, check=True, capture_output=True,
    )


@pytest.fixture
def racine(tmp_path):
    (tmp_path / "docs").mkdir()
    (tmp_path / "src").mkdir()
    shutil.copy(ct.RACINE_DEFAUT / "docs" / "contrats.toml", tmp_path / "docs" / "contrats.toml")
    (tmp_path / "src" / "m.py").write_text("A = 1\n", encoding="utf-8")
    (tmp_path / "data" / "raw").mkdir(parents=True)
    duckdb.sql("""
        COPY (
          SELECT * FROM (VALUES
            ('0xa', 'q1', 'e1', 'T1', 0::UTINYINT, '2026-01-01 00:00:00+00'::TIMESTAMPTZ,
             '2026-02-01 00:00:00+00'::TIMESTAMPTZ, 1::UTINYINT, '[''0'', ''1'']'),
            ('0xb', 'q2', NULL, NULL, 1::UTINYINT, NULL, NULL, 1::UTINYINT, '[''0.5'', ''0.5'']'),
            ('0xc', 'q3', 'e1', 'T1', NULL, '2026-01-01 00:00:00+00'::TIMESTAMPTZ,
             NULL, 0::UTINYINT, '[''0.3'', ''0.7'']'),
            ('0xd', 'q4', 'e2', 'T2', 0::UTINYINT, NULL, NULL, 1::UTINYINT, 'illisible'),
            ('0xe', 'q5', 'e2', 'T2', 0::UTINYINT, NULL, NULL, 1::UTINYINT, '[''1'', ''0'']')
          ) t(condition_id, question, event_id, event_title, neg_risk, created_at, end_date,
              closed, outcome_prices)
        ) TO '""" + (tmp_path / "data" / "raw" / "markets.parquet").as_posix() + "' (FORMAT parquet)")
    git(tmp_path, "init", "-q")
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-m", "debut")
    return tmp_path


def test_produire_verifier_puis_retrouver(racine):
    chemin, retrouve = marches.produire(racine)
    assert not retrouve
    assert ct.verifier(chemin, complet=True, racine=racine) == []
    avant = sorted(p.name for p in (racine / "data").rglob("*") if p.is_file())
    chemin2, retrouve2 = marches.produire(racine)
    assert retrouve2 and chemin2 == chemin
    assert sorted(p.name for p in (racine / "data").rglob("*") if p.is_file()) == avant


def test_contenu(racine):
    chemin, _ = marches.produire(racine)
    lignes = {
        r[0]: r for r in ct.lire(chemin, racine=racine).order("condition_id").fetchall()
    }
    cols = ct.lire(chemin, racine=racine).columns
    ligne = lambda cid: dict(zip(cols, lignes[cid]))
    a = ligne("0xa")
    assert (a["ferme"], a["resolu"], a["paiement_token1"], a["paiement_token2"]) == (True, True, 0.0, 1.0)
    assert a["neg_risk"] is False
    assert a["ts_creation"] == 1767225600 and a["ts_fin_prevue"] == 1769904000  # secondes UTC
    b = ligne("0xb")  # fermé à 0,5 / 0,5 : fermé mais non résolu (bug B1)
    assert (b["ferme"], b["resolu"], b["paiement_token1"]) == (True, False, 0.5)
    assert b["neg_risk"] is True and b["ts_creation"] is None and b["event_id"] is None
    c = ligne("0xc")  # ouvert : pas de paiement, neg_risk vide
    assert (c["ferme"], c["resolu"], c["paiement_token1"], c["neg_risk"]) == (False, False, None, None)
    d = ligne("0xd")  # paiement illisible : vide, non résolu
    assert (d["ferme"], d["resolu"], d["paiement_token1"]) == (True, False, None)
    assert ligne("0xe")["resolu"] is True and ligne("0xe")["paiement_token1"] == 1.0
    assert all(v["ts_information_publique"] is None for v in map(ligne, lignes))


def test_code_non_propre_non_reutilise(racine):
    (racine / "src" / "m.py").write_text("A = 2\n", encoding="utf-8")
    _, retrouve = marches.produire(racine)
    assert not retrouve
    with pytest.raises(FileExistsError):  # code sale : jamais de réutilisation, et pas d'écrasement
        marches.produire(racine)
