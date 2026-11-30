"""Tests du screening Mitts & Ofir sur un mini-jeu de données fabriqué à la main.

Chaque valeur attendue est calculée à la main dans les commentaires, pour vérifier
que le code fait bien ce que décrit l'article (p.60-66).
"""

from datetime import datetime, timezone
from statistics import mean, stdev

import duckdb
import pandas as pd
import pytest

from polyinsider.signals import mitts_ofir as mo

T = int(datetime(2025, 6, 1, tzinfo=timezone.utc).timestamp())  # dans la période d'étude
JOUR = 86_400


def ligne(wallet, marche, direction, usd, tokens, ts, cote="token1", role="taker"):
    return dict(timestamp=ts, address=wallet, role=role, direction=direction,
                usd_amount=float(usd), token_amount=float(tokens),
                condition_id=marche, nonusdc_side=cote)


@pytest.fixture(scope="module")
def resultat(tmp_path_factory):
    d = tmp_path_factory.mktemp("mo")
    lignes = [
        # --- Marché A : résolu, token1 gagne. Volume acheteur = 10 200 $ >= 10 000.
        ligne("w1", "0xa", "BUY", 6000, 10000, T),               # tôt, puis revend un peu
        ligne("w1", "0xa", "SELL", 1000, 1000, T + 3600),
        ligne("w2", "0xa", "BUY", 2000, 5000, T + 10 * JOUR, cote="token2"),  # dernier trade du marché
        ligne("w3", "0xa", "BUY", 1500, 2500, T + 9 * JOUR),     # 24 h avant la fin -> tardif
        ligne("w4", "0xa", "BUY", 600, 1000, T + 1 * JOUR),
        ligne("w5", "0xa", "BUY", 100, 200, T + 1 * JOUR),       # < 500 $ : exclu des paires
        ligne("w6", "0xa", "BUY", 50000, 90000, T, role="maker"),  # fill maker : exclu (aggregate fill filter)
        ligne("w1", "0xa", "BUY", 50000, 90000, T - 600 * JOUR),   # avant février 2024 : exclu
        # --- Marché B : 3 acheteurs mais volume 9 000 $ < 10 000 -> exclu.
        ligne("w1", "0xb", "BUY", 3000, 5000, T),
        ligne("w2", "0xb", "BUY", 3000, 5000, T),
        ligne("w3", "0xb", "BUY", 3000, 5000, T),
        # --- Marché C : volume 20 000 $ mais seulement 2 acheteurs -> exclu.
        ligne("w1", "0xc", "BUY", 10000, 20000, T),
        ligne("w2", "0xc", "BUY", 10000, 20000, T),
        # --- Marché D : non résolu (absent de markets), volume 10 500 $.
        ligne("w2", "0xd", "BUY", 5000, 10000, T),
        ligne("w7", "0xd", "BUY", 3000, 6000, T),
        ligne("w8", "0xd", "BUY", 2500, 5000, T),
    ]
    users = d / "users.parquet"
    pd.DataFrame(lignes).to_parquet(users)

    markets = d / "markets.parquet"
    pd.DataFrame([
        dict(condition_id="0xa", closed=1, outcome_prices="['1', '0']", question="A"),
        dict(condition_id="0xb", closed=1, outcome_prices="['0', '1']", question="B"),
        dict(condition_id="0xc", closed=1, outcome_prices="['0.5', '0.5']", question="C"),
    ]).to_parquet(markets)

    con = duckdb.connect()
    sortie = mo.executer_pipeline(con, str(users), markets, d / "sortie")
    signaux = con.sql("SELECT * FROM signaux").df().set_index(["wallet", "condition_id"])
    final = pd.read_parquet(sortie).set_index(["wallet", "condition_id"])
    return con, signaux, final


def test_aggregate_fill_filter_et_periode(resultat):
    con, _, _ = resultat
    fills = con.sql("SELECT * FROM paires").df()
    assert "w6" not in set(fills.wallet)  # ligne maker exclue
    a_w1 = fills[(fills.wallet == "w1") & (fills.condition_id == "0xa")].iloc[0]
    assert a_w1.achat_usd == 6000          # l'achat de 2023 n'est pas compté


def test_filtres_marches_et_montant(resultat):
    _, signaux, _ = resultat
    marches = set(signaux.index.get_level_values("condition_id"))
    assert marches == {"0xa", "0xd"}       # B (volume) et C (2 acheteurs) exclus
    assert ("w5", "0xa") not in signaux.index  # achat < 500 $


def test_z_bet_cross(resultat):
    _, signaux, _ = resultat
    achats = [6000, 2000, 1500, 600]       # wallets >= 500 $ du marché A
    attendu = (6000 - mean(achats)) / stdev(achats)
    assert signaux.loc[("w1", "0xa"), "z_bet_cross"] == pytest.approx(attendu)


def test_z_bet_within(resultat):
    _, signaux, _ = resultat
    # w2 : 2 marchés retenus (A : 2 000 $, D : 5 000 $) -> z = -/+ 0,7071
    assert signaux.loc[("w2", "0xa"), "z_bet_within"] == pytest.approx(-0.70710678)
    assert signaux.loc[("w2", "0xd"), "z_bet_within"] == pytest.approx(0.70710678)
    # w1 : un seul marché retenu -> 0 (note 354)
    assert signaux.loc[("w1", "0xa"), "z_bet_within"] == 0


def test_profit_et_z_profit(resultat):
    _, signaux, _ = resultat
    # w1 : -6000 + 1000 + 9000 tokens x 1 $ = 4000 ; w2 a acheté token2 (perdant) : -2000
    # w3 : -1500 + 2500 = 1000 ; w4 : -600 + 1000 = 400
    profits = {"w1": 4000, "w2": -2000, "w3": 1000, "w4": 400}
    for w, p in profits.items():
        assert signaux.loc[(w, "0xa"), "profit"] == pytest.approx(p)
    attendu = (4000 - mean(profits.values())) / stdev(profits.values())
    assert signaux.loc[("w1", "0xa"), "z_profit_cross"] == pytest.approx(attendu)
    assert pd.isna(signaux.loc[("w7", "0xd"), "z_profit_cross"])  # marché non résolu


def test_late_buy_fraction(resultat):
    _, signaux, _ = resultat
    assert signaux.loc[("w1", "0xa"), "late_buy_fraction"] == 0  # 10 jours avant la fin
    assert signaux.loc[("w3", "0xa"), "late_buy_fraction"] == 1  # 24 h avant la fin
    assert signaux.loc[("w2", "0xa"), "late_buy_fraction"] == 1


def test_directional_score(resultat):
    _, signaux, _ = resultat
    assert signaux.loc[("w1", "0xa"), "directional_score"] == pytest.approx(6000 / 7000)
    assert signaux.loc[("w4", "0xa"), "directional_score"] == 1


def test_filtre_z(resultat):
    _, signaux, final = resultat
    # Seules les paires avec z_bet_cross > 2 ou z_bet_within > 2 sont gardées.
    # (Avec 4 wallets par marché, z ne peut pas dépasser 1,5 : le résultat est vide.)
    garde = (signaux.z_bet_cross > 2) | (signaux.z_bet_within > 2)
    assert set(final.index) == set(signaux[garde].index)


def test_score_composite(resultat, monkeypatch):
    con, _, _ = resultat
    monkeypatch.setattr(mo, "SEUIL_Z", -100)  # garder toutes les paires pour tester la formule
    scores = mo.score_composite(con).df()
    assert len(scores) == 7  # 4 paires dans A + 3 dans D
    for _, r in scores.iterrows():
        attendu = (25 * r.z_bet_cross + 20 * r.z_bet_within
                   + 30 * (0 if pd.isna(r.z_profit_cross) else r.z_profit_cross)
                   + 15 * r.late_buy_fraction + 10 * r.directional_score)
        assert r.score == pytest.approx(attendu)


# ---------------------------------------------------------------------------
# Les deux modèles (voir l'encadré « CHOIX DU MODÈLE » en haut de mitts_ofir.py)
# ---------------------------------------------------------------------------
# Marché E, résolu, token1 (OUI) gagne. Le wallet x1 achète les DEUX côtés.
#   OUI : x1 6 000 $, x2 3 000 $, x3 2 000 $  -> 11 000 $, 3 acheteurs
#   NON : x1 5 000 $, x4 4 000 $, x5 2 000 $  -> 11 000 $, 3 acheteurs
LIGNES_E = [
    ligne("x1", "0xe", "BUY", 6000, 10000, T), ligne("x2", "0xe", "BUY", 3000, 5000, T),
    ligne("x3", "0xe", "BUY", 2000, 4000, T),
    ligne("x1", "0xe", "BUY", 5000, 10000, T, cote="token2"),
    ligne("x4", "0xe", "BUY", 4000, 8000, T, cote="token2"),
    ligne("x5", "0xe", "BUY", 2000, 4000, T, cote="token2"),
]


def lancer(dossier, modele):
    users, markets = dossier / "users_e.parquet", dossier / "markets_e.parquet"
    pd.DataFrame(LIGNES_E).to_parquet(users)
    pd.DataFrame([dict(condition_id="0xe", closed=1, outcome_prices="['1', '0']",
                       question="E")]).to_parquet(markets)
    ancien, mo.MODELE = mo.MODELE, modele
    try:
        con = duckdb.connect()
        mo.executer_pipeline(con, str(users), markets, dossier / modele)
        return con, con.sql("SELECT * FROM signaux").df()
    finally:
        mo.MODELE = ancien


def test_modele_notre_choix_additionne_oui_et_non(tmp_path):
    _, s = lancer(tmp_path, "notre_choix")
    assert len(s) == 5                      # x1 n'a qu'une paire
    x1 = s[s.wallet == "x1"].iloc[0]
    assert x1.issue == "toutes"
    assert x1.achat_usd == 11000            # 6 000 (OUI) + 5 000 (NON)
    assert x1.profit == pytest.approx(-1000)  # -11 000 payés + 10 000 OUI x 1 $


def test_modele_article_separe_oui_et_non(tmp_path):
    _, s = lancer(tmp_path, "article")
    assert len(s) == 6                      # x1 a deux paires
    x1 = s[s.wallet == "x1"].set_index("issue")
    assert x1.loc["token1", "achat_usd"] == 6000
    assert x1.loc["token1", "profit"] == pytest.approx(4000)    # « gagnant »
    assert x1.loc["token2", "profit"] == pytest.approx(-5000)   # « perdant »
    # z_bet_cross calculé parmi les seuls acheteurs du même token
    assert x1.loc["token2", "z_bet_cross"] == pytest.approx(
        (5000 - mean([5000, 4000, 2000])) / stdev([5000, 4000, 2000]))
    # x1 a maintenant 2 « marchés » -> z_bet_within = -/+ 0,7071
    assert x1.loc["token1", "z_bet_within"] == pytest.approx(0.70710678)


def test_modele_article_ecrete_les_z_negatifs(tmp_path, monkeypatch):
    con, _ = lancer(tmp_path, "article")
    monkeypatch.setattr(mo, "MODELE", "article")
    monkeypatch.setattr(mo, "SEUIL_Z", -100)
    scores = mo.score_composite(con).df()
    assert (scores.z_profit_cross < 0).any()  # le test a bien des z négatifs à écrêter
    for _, r in scores.iterrows():
        attendu = (25 * max(r.z_bet_cross, 0) + 20 * max(r.z_bet_within, 0)
                   + 30 * max(r.z_profit_cross, 0)
                   + 15 * r.late_buy_fraction + 10 * r.directional_score)
        assert r.score == pytest.approx(attendu)
