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


# ===========================================================================
# Tests ajoutés le 2026-12-02 après la relecture en équipe (journal de ROADMAP.md)
# Ordre de priorité : 1. résolution des marchés, 2. filtre z, 3. seuils exacts.
# ===========================================================================

def executer(dossier, lignes, marches, modele="notre_choix"):
    """Lance tout le pipeline sur un mini-jeu de données. Renvoie (con, signaux, final)."""
    users, markets = dossier / "users.parquet", dossier / "markets.parquet"
    pd.DataFrame(lignes).to_parquet(users)
    pd.DataFrame(marches).to_parquet(markets)
    ancien, mo.MODELE = mo.MODELE, modele
    try:
        con = duckdb.connect()
        sortie = mo.executer_pipeline(con, str(users), markets, dossier / "sortie")
        return con, con.sql("SELECT * FROM signaux").df(), pd.read_parquet(sortie)
    finally:
        mo.MODELE = ancien


def marche(cid, prix, closed=1):
    return dict(condition_id=cid, closed=closed, outcome_prices=prix, question=cid)


# --- 1. Résolution des marchés (charger_resolutions, mitts_ofir.py:177-199) ---
# Marché M : passe tous les filtres (10 500 $, 3 acheteurs >= 500 $).
#   b1 achète 10 000 tokens OUI (token1) pour 5 000 $, b2 5 000 OUI pour 3 000 $,
#   b3 5 000 NON (token2) pour 2 500 $.
LIGNES_M = [
    ligne("b1", "0xm", "BUY", 5000, 10000, T),
    ligne("b2", "0xm", "BUY", 3000, 5000, T),
    ligne("b3", "0xm", "BUY", 2500, 5000, T, cote="token2"),
]


def test_resolution_token2_gagne(tmp_path):
    # NON gagne : seuls les tokens token2 paient 1 $.
    #   b1 : -5 000 ; b2 : -3 000 ; b3 : -2 500 + 5 000 = +2 500
    _, s, _ = executer(tmp_path, LIGNES_M, [marche("0xm", "['0', '1']")])
    s = s.set_index("wallet")
    assert s.marche_resolu.all()
    assert s.loc["b1", "profit"] == pytest.approx(-5000)
    assert s.loc["b2", "profit"] == pytest.approx(-3000)
    assert s.loc["b3", "profit"] == pytest.approx(2500)


@pytest.mark.parametrize("prix, closed", [
    ("['0.5', '0.5']", 1),        # marché annulé / partagé
    ("['0.0005', '0.9995']", 1),  # prix finaux presque 0/1 mais pas exactement
    ("['1', '0']", 0),            # prix 0/1 mais marché pas fermé
])
def test_marche_non_resolu(tmp_path, prix, closed):
    # Ces marchés passent les filtres mais ne doivent PAS être traités comme résolus :
    # profit et z_profit_cross vides (ils comptent alors pour 0 dans le score).
    _, s, _ = executer(tmp_path, LIGNES_M, [marche("0xm", prix, closed)])
    assert len(s) == 3                  # le marché est bien retenu par les filtres
    assert not s.marche_resolu.any()
    assert s.profit.isna().all()
    assert s.z_profit_cross.isna().all()


# --- 2. Filtre z > 2 (mitts_ofir.py:357) ---
# Il faut au moins 6 acheteurs pour qu'un z_bet_cross dépasse 2 (max = (n-1)/racine(n)).
# Marché G : g0 achète 10 000 $ (20 000 tokens OUI), g1..g5 achètent 1 000 $ chacun.
#   z(g0) = (10 000 - 2 500) / 3 674,2 = 2,04 ; z(g1..g5) = -0,41.
# NON (token2) gagne : tout le monde perd sa mise -> z_profit(g0) = -2,04.
LIGNES_G = [ligne("g0", "0xg", "BUY", 10000, 20000, T)] + [
    ligne(f"g{i}", "0xg", "BUY", 1000, 2000, T) for i in range(1, 6)
]
ACHATS_G = [10000] + [1000] * 5
Z_G0 = (10000 - mean(ACHATS_G)) / stdev(ACHATS_G)


@pytest.mark.parametrize("modele", ["notre_choix", "article"])
def test_filtre_z_garde_seulement_z_superieur_a_2(tmp_path, modele):
    _, _, final = executer(tmp_path, LIGNES_G, [marche("0xg", "['0', '1']")], modele)
    assert list(final.wallet) == ["g0"]  # seul z > 2 : les 5 autres (z = -0,41) sont exclus
    g0 = final.iloc[0]
    assert g0.z_bet_cross == pytest.approx(Z_G0)
    # Le fichier garde le z brut, négatif, même en modèle "article"...
    assert g0.z_profit_cross == pytest.approx(-Z_G0)
    # ...mais le score l'écrête à 0 en modèle "article" seulement (late = 1, dir = 1).
    z_profit_dans_score = 0 if modele == "article" else -Z_G0
    assert g0.score == pytest.approx(25 * Z_G0 + 30 * z_profit_dans_score + 15 + 10)


def test_filtre_z_est_strict(tmp_path, monkeypatch):
    # « z > 2 » et non « z >= 2 » : une paire exactement au seuil est exclue.
    con, s, _ = executer(tmp_path, LIGNES_G, [marche("0xg", "['0', '1']")])
    z = s.set_index("wallet").loc["g0", "z_bet_cross"]
    monkeypatch.setattr(mo, "SEUIL_Z", z)
    assert len(mo.score_composite(con).df()) == 0
    monkeypatch.setattr(mo, "SEUIL_Z", z - 1e-9)
    assert list(mo.score_composite(con).df().wallet) == ["g0"]


# Écart-type nul : wallet W dans 6 marchés.
#   N1..N5 : W 500 $ + deux autres wallets à 5 000 $ (10 500 $, 3 acheteurs).
#   N6     : W, q1, q2 achètent tous 10 000 $ -> écart-type du marché = 0 -> z_bet_cross vide.
#   z_bet_within(W, N6) = (10 000 - 2 083) / 3 878 = 2,04 > 2.
LIGNES_SIGMA_NUL = [
    l for k in range(1, 6) for l in (
        ligne("W", f"0xn{k}", "BUY", 500, 1000, T),
        ligne(f"o{k}a", f"0xn{k}", "BUY", 5000, 10000, T),
        ligne(f"o{k}b", f"0xn{k}", "BUY", 5000, 10000, T),
    )
] + [ligne(w, "0xn6", "BUY", 10000, 20000, T) for w in ("W", "q1", "q2")]
MARCHES_SIGMA_NUL = [marche(f"0xn{k}", "['1', '0']") for k in range(1, 7)]


def test_ecart_type_nul(tmp_path):
    _, s, final = executer(tmp_path, LIGNES_SIGMA_NUL, MARCHES_SIGMA_NUL)
    s = s.set_index(["wallet", "condition_id"])
    assert pd.isna(s.loc[("q1", "0xn6"), "z_bet_cross"])
    # q1, q2 : z_bet_cross vide et un seul marché -> éliminés sans avertissement.
    assert not set(final.wallet) & {"q1", "q2"}
    # W dans N6 : z_bet_cross vide, mais z_bet_within > 2 -> la paire est retenue.
    assert s.loc[("W", "0xn6"), "z_bet_within"] > 2
    assert ((final.wallet == "W") & (final.condition_id == "0xn6")).any()


@pytest.mark.xfail(strict=True, reason=(
    "BUG CONNU (non corrigé, choix à faire) : z_bet_cross vide (écart-type nul) n'est pas "
    "remplacé par 0 dans le score, contrairement à z_profit_cross -> score vide (NaN) "
    "pour une paire pourtant retenue. mitts_ofir.py:351"))
def test_ecart_type_nul_score_defini(tmp_path):
    _, _, final = executer(tmp_path, LIGNES_SIGMA_NUL, MARCHES_SIGMA_NUL)
    w = final[(final.wallet == "W") & (final.condition_id == "0xn6")].iloc[0]
    assert not pd.isna(w.score)


# --- 3. Seuils à leur valeur exacte ---
DEBUT = int(datetime(2024, 2, 1, tzinfo=timezone.utc).timestamp())
FIN = int(datetime(2026, 3, 1, tzinfo=timezone.utc).timestamp())
H48 = 48 * 3600
LIGNES_SEUILS = [
    # V1 : volume exactement 10 000 $ -> retenu
    ligne("v1a", "0xv1", "BUY", 5000, 1, T), ligne("v1b", "0xv1", "BUY", 3000, 1, T),
    ligne("v1c", "0xv1", "BUY", 2000, 1, T),
    # V2 : volume 9 999,99 $ -> exclu
    ligne("v2a", "0xv2", "BUY", 5000, 1, T), ligne("v2b", "0xv2", "BUY", 3000, 1, T),
    ligne("v2c", "0xv2", "BUY", 1999.99, 1, T),
    # A3 : 3 acheteurs dont un à 100 $ -> retenu (acheteurs comptés AVANT le filtre 500 $)
    ligne("a3a", "0xa3", "BUY", 6000, 1, T), ligne("a3b", "0xa3", "BUY", 4000, 1, T),
    ligne("a3c", "0xa3", "BUY", 100, 1, T),
    # A4 : 2 acheteurs + un wallet qui ne fait que vendre -> exclu (le vendeur ne compte pas)
    ligne("a4a", "0xa4", "BUY", 6000, 1, T), ligne("a4b", "0xa4", "BUY", 4500, 1, T),
    ligne("a4c", "0xa4", "SELL", 1000, 1, T),
    # P5 : achat exactement 500 $ -> gardé ; 499,99 $ -> exclu
    ligne("p500", "0xp5", "BUY", 500, 1, T), ligne("p499", "0xp5", "BUY", 499.99, 1, T),
    ligne("p5x", "0xp5", "BUY", 9500, 1, T),
    # L6 : fenêtre tardive de 48 h avant le dernier trade du marché (T + 10 jours)
    ligne("l6z", "0xl6", "BUY", 5000, 1, T + 10 * JOUR),
    ligne("l6in", "0xl6", "BUY", 3000, 1, T + 10 * JOUR - H48),       # pile 48 h avant -> tardif
    ligne("l6out", "0xl6", "BUY", 2500, 1, T + 10 * JOUR - H48 - 1),  # 1 s de plus -> pas tardif
    # D7 : bornes de la période d'étude [1er février 2024, 1er mars 2026[
    ligne("d_debut", "0xd7", "BUY", 1000, 1, DEBUT),
    ligne("d_avant", "0xd7", "BUY", 1000, 1, DEBUT - 1),
    ligne("d_fin", "0xd7", "BUY", 1000, 1, FIN - 1),
    ligne("d_apres", "0xd7", "BUY", 1000, 1, FIN),
]


@pytest.fixture(scope="module")
def seuils(tmp_path_factory):
    return executer(tmp_path_factory.mktemp("seuils"), LIGNES_SEUILS,
                    [marche("0xv1", "['1', '0']")])


def test_seuil_volume_marche(seuils):
    _, s, _ = seuils
    assert set(s[s.condition_id == "0xv1"].wallet) == {"v1a", "v1b", "v1c"}  # 10 000 $ : gardé
    assert "0xv2" not in set(s.condition_id)                                # 9 999,99 $ : exclu


def test_seuil_nombre_acheteurs(seuils):
    _, s, _ = seuils
    assert set(s[s.condition_id == "0xa3"].wallet) == {"a3a", "a3b"}  # marché gardé, a3c < 500 $
    assert "0xa4" not in set(s.condition_id)                          # le vendeur ne compte pas


def test_seuil_achat_wallet(seuils):
    _, s, _ = seuils
    assert set(s[s.condition_id == "0xp5"].wallet) == {"p500", "p5x"}


def test_seuil_fenetre_tardive(seuils):
    _, s, _ = seuils
    late = s[s.condition_id == "0xl6"].set_index("wallet").late_buy_fraction
    assert late["l6z"] == 1 and late["l6in"] == 1 and late["l6out"] == 0


def test_bornes_periode_etude(seuils):
    con, _, _ = seuils
    wallets = set(con.sql("SELECT wallet FROM paires WHERE condition_id = '0xd7'").df().wallet)
    assert wallets == {"d_debut", "d_fin"}
