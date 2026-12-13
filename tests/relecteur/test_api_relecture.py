"""Tests indépendants de polyinsider.api (relecture M0.4). Aucun réseau.

Les tests marqués xfail documentent un défaut constaté (voir missions/M0.4/relecture.md) :
ils passeront (XPASS non strict) quand le défaut sera corrigé.
"""

import gzip
import json

import httpx
import pytest

from polyinsider import api
from polyinsider.api import AccesBloque, ClientAPI, ErreurAPI, Limiteur, cle_cache


class Horloge:
    def __init__(self):
        self.t = 1_800_000_000.0
        self.attentes = []

    def __call__(self):
        return self.t

    def dormir(self, s):
        self.attentes.append(s)
        self.t += s


def faire(tmp_path, fonction):
    h = Horloge()
    requetes = []

    def transport(rq):
        requetes.append(rq)
        return fonction(rq, len(requetes))

    c = ClientAPI(
        base="https://exemple.test",
        dossier_cache=tmp_path / "c",
        transport=httpx.MockTransport(transport),
        horloge=h,
        dormir=h.dormir,
    )
    return c, h, requetes


def fichiers(tmp_path):
    return [p for p in (tmp_path / "c").rglob("*") if p.is_file()]


def page(data, suivant=None, has_more=None):
    return httpx.Response(
        200,
        json={
            "data": data,
            "pagination": {
                "limit": 1,
                "offset": 0,
                "has_more": (suivant is not None) if has_more is None else has_more,
                "next_cursor": suivant,
            },
        },
    )


# --- clé de cache -----------------------------------------------------------------------------


def test_cle_stable_et_distincte_par_base():
    assert cle_cache("https://a", "/v2/x", {"k": 1}) == cle_cache("https://a/", "v2/x/", {"k": 1})
    assert cle_cache("https://a", "/v2/x", {}) != cle_cache("https://b", "/v2/x", {})


def test_cle_valeur_vide_differente_de_absente():
    assert cle_cache("b", "/v2/x", {"a": ""}) != cle_cache("b", "/v2/x", {})


def test_cle_booleens_et_nombres_ne_collisionnent_pas():
    assert cle_cache("b", "/v2/x", {"a": True}) != cle_cache("b", "/v2/x", {"a": 1})
    assert cle_cache("b", "/v2/x", {"a": False}) != cle_cache("b", "/v2/x", {"a": 0})


def test_cle_accents_stables():
    assert cle_cache("b", "/v2/x", {"é": "ü"}) == cle_cache("b", "/v2/x", {"é": "ü"})


def test_route_avec_remontee_de_dossier_refusee(tmp_path):
    c, _, _ = faire(tmp_path, lambda r, n: page([]))
    for route in ("/v2/../x", "/..", "/v2/a\\b", "/"):
        with pytest.raises(ValueError):
            c.chemin_cache(route)


def test_cache_dans_le_dossier_prevu(tmp_path):
    c, _, _ = faire(tmp_path, lambda r, n: page([]))
    p = c.chemin_cache("/v2/a/b", {"x": 1})
    assert (tmp_path / "c") in p.parents


@pytest.mark.xfail(reason="alias camelCase / snake_case = deux clés (doublon de cache, non bloquant)", strict=False)
def test_cle_alias_condition():
    assert cle_cache("b", "/v2/trades", {"condition_id": "0x1"}) == cle_cache("b", "/v2/trades", {"conditionId": "0x1"})


@pytest.mark.xfail(reason="ordre d'une liste et 1 / 1.0 changent la clé (non bloquant)", strict=False)
def test_cle_liste_ordre_et_flottant():
    assert cle_cache("b", "/v2/x", {"c": ["a", "b"]}) == cle_cache("b", "/v2/x", {"c": ["b", "a"]})


# --- cache ------------------------------------------------------------------------------------


@pytest.mark.xfail(reason="zlib.error (corps gzip corrompu, en-tête valide) n'est pas attrapé par _lire_cache", strict=False)
def test_cache_gzip_corps_corrompu_refait_la_requete(tmp_path):
    c, _, rq = faire(tmp_path, lambda r, n: page([n]))
    c.get("/v2/trades")
    (p,) = fichiers(tmp_path)
    brut = bytearray(p.read_bytes())
    for i in range(12, len(brut) - 8):
        brut[i] ^= 0xFF
    p.write_bytes(bytes(brut))
    with pytest.warns(UserWarning):
        assert c.get("/v2/trades")["elements"] == [2]


def test_cache_tronque_refait_la_requete(tmp_path):
    c, _, rq = faire(tmp_path, lambda r, n: page([n]))
    c.get("/v2/trades")
    (p,) = fichiers(tmp_path)
    p.write_bytes(p.read_bytes()[:-10])
    with pytest.warns(UserWarning):
        assert c.get("/v2/trades")["elements"] == [2]


def test_cache_recu_le_invalide(tmp_path):
    c, _, rq = faire(tmp_path, lambda r, n: page([n]))
    c.get("/v2/trades")
    (p,) = fichiers(tmp_path)
    contenu = json.loads(gzip.open(p, "rt").read())
    contenu["recu_le"] = "hier"
    with gzip.open(p, "wt") as f:
        json.dump(contenu, f)
    with pytest.warns(UserWarning):
        assert c.get("/v2/trades")["elements"] == [2]


def test_echec_de_rafraichissement_garde_l_ancien_cache(tmp_path):
    etat = {"ok": True}

    def f(r, n):
        return page([1]) if etat["ok"] else httpx.Response(500, json={})

    c, _, _ = faire(tmp_path, f)
    c.get("/v2/trades")
    etat["ok"] = False
    with pytest.raises(ErreurAPI):
        c.get("/v2/trades", rafraichir=True)
    assert c.get("/v2/trades")["elements"] == [1]


def test_params_differents_fichiers_differents(tmp_path):
    c, _, rq = faire(tmp_path, lambda r, n: page([n]))
    c.get("/v2/trades", {"user": "0x1"})
    c.get("/v2/trades", {"user": "0x2"})
    assert len(rq) == 2 and len(fichiers(tmp_path)) == 2


def test_cache_contient_requete_sans_curseur(tmp_path):
    def f(r, n):
        return page([n], "c1" if n == 1 else None)

    c, _, _ = faire(tmp_path, f)
    r = c.get("/v2/trades", {"limit": 1})
    assert "cursor" not in r["requete"]["params"]
    assert r["requete"]["params"] == {"limit": "1"}


# --- réseau, erreurs --------------------------------------------------------------------------


def test_seulement_des_get(tmp_path):
    c, _, rq = faire(tmp_path, lambda r, n: page([1]))
    c.get("/v2/trades")
    c.statut()
    assert {r.method for r in rq} == {"GET"}


def test_delai_maximal_configure(tmp_path):
    c, _, _ = faire(tmp_path, lambda r, n: page([]))
    t = c._http.timeout
    assert all(v is not None and v <= 60 for v in (t.connect, t.read, t.write, t.pool))


def test_erreur_ne_divulgue_pas_les_parametres(tmp_path):
    c, _, _ = faire(tmp_path, lambda r, n: httpx.Response(400, json={"error": "x"}))
    with pytest.raises(ErreurAPI) as e:
        c.get("/v2/trades", {"user": "0xSECRETWALLET"})
    assert "0xSECRETWALLET" not in str(e.value)


def test_retry_after_plafonne_et_negatif(tmp_path):
    reps = iter([
        httpx.Response(429, headers={"Retry-After": "99999"}, json={}),
        httpx.Response(429, headers={"Retry-After": "-5"}, json={}),
        page([1]),
    ])
    c, h, _ = faire(tmp_path, lambda r, n: next(reps))
    c.get("/v2/trades")
    assert h.attentes == [api.ATTENTE_MAX_S, 0.0]


def test_retry_after_date_http_repli_exponentiel(tmp_path):
    reps = iter([
        httpx.Response(503, headers={"Retry-After": "Wed, 21 Oct 2026 07:28:00 GMT"}, json={}),
        page([1]),
    ])
    c, h, _ = faire(tmp_path, lambda r, n: next(reps))
    c.get("/v2/trades")
    assert h.attentes == [1.0]


@pytest.mark.xfail(reason="Retry-After 'nan' : _retry_after renvoie nan, time.sleep(nan) = ValueError", strict=False)
def test_retry_after_nan(tmp_path):
    reps = iter([httpx.Response(429, headers={"Retry-After": "nan"}, json={}), page([1])])
    c, h, _ = faire(tmp_path, lambda r, n: next(reps))
    c.get("/v2/trades")
    assert all(a == a for a in h.attentes)  # jamais de nan transmis à l'attente


def test_429_puis_503_compteurs_independants(tmp_path):
    reps = iter([
        httpx.Response(429, headers={"Retry-After": "1"}, json={}),
        httpx.Response(503, headers={"Retry-After": "1"}, json={}),
        page([1]),
    ])
    c, h, rq = faire(tmp_path, lambda r, n: next(reps))
    assert c.get("/v2/trades")["elements"] == [1]
    assert c.stats["attentes_429"] == 1 and c.stats["nouvelles_tentatives"] == 1


def test_connect_timeout_persistant_acces_bloque_borne(tmp_path):
    def f(r, n):
        raise httpx.ConnectTimeout("t")

    c, _, rq = faire(tmp_path, f)
    with pytest.raises(AccesBloque):
        c.get("/v2/trades")
    assert len(rq) == api.MAX_5XX + 1


def test_reponse_json_sans_data(tmp_path):
    c, _, _ = faire(tmp_path, lambda r, n: httpx.Response(200, json={"x": 1}))
    with pytest.raises(ErreurAPI):
        c.get("/v2/trades")
    assert fichiers(tmp_path) == []


def test_reponse_json_liste_nue(tmp_path):
    c, _, _ = faire(tmp_path, lambda r, n: httpx.Response(200, json=[1, 2]))
    with pytest.raises(ErreurAPI):
        c.get("/v2/trades")


@pytest.mark.xfail(reason="ReadError / RemoteProtocolError transitoires : AccesBloque sans nouvelle tentative", strict=False)
def test_coupure_transitoire_reessayee(tmp_path):
    def f(r, n):
        if n == 1:
            raise httpx.RemoteProtocolError("coupé")
        return page([1])

    c, _, _ = faire(tmp_path, f)
    assert c.get("/v2/trades")["elements"] == [1]


# --- pagination -------------------------------------------------------------------------------


def test_boucle_de_curseur_a_b_a(tmp_path):
    cycle = {1: "A", 2: "B", 3: "A"}
    c, _, rq = faire(tmp_path, lambda r, n: page([n], cycle.get(n, "A")))
    with pytest.raises(ErreurAPI, match="curseur"):
        c.get("/v2/trades")
    assert len(rq) <= 4 and fichiers(tmp_path) == []


def test_curseur_transmis_tel_quel_et_filtres_conserves(tmp_path):
    def f(r, n):
        return page([n], "a+b/c=d&e" if n == 1 else None)

    c, _, rq = faire(tmp_path, f)
    c.get("/v2/trades", {"user": "0x1", "limit": 1, "taker_only": False})
    assert rq[1].url.params["cursor"] == "a+b/c=d&e"
    assert rq[1].url.params["user"] == "0x1" and rq[1].url.params["taker_only"] == "false"


def test_max_pages_un_borne_le_nombre_de_requetes(tmp_path):
    c, _, rq = faire(tmp_path, lambda r, n: page([n], f"c{n}"))
    r = c.get("/v2/trades", max_pages=2)
    assert r["pages"] == 2 and len(rq) == 2


def test_max_pages_zero_ne_boucle_pas(tmp_path):
    c, _, rq = faire(tmp_path, lambda r, n: page([n], f"c{n}"))
    c.get("/v2/trades", max_pages=0)
    assert len(rq) == 1


def test_page_vide_avec_curseur_null(tmp_path):
    c, _, _ = faire(tmp_path, lambda r, n: page([]))
    r = c.get("/v2/trades")
    assert r["elements"] == [] and r["pages"] == 1


@pytest.mark.xfail(reason="has_more vrai mais next_cursor null : troncature silencieuse mise en cache", strict=False)
def test_has_more_vrai_sans_curseur_est_une_erreur(tmp_path):
    c, _, _ = faire(tmp_path, lambda r, n: page([1], None, has_more=True))
    with pytest.raises(ErreurAPI):
        c.get("/v2/trades")


@pytest.mark.xfail(reason="data null sur une route paginée : elements vaut None (le contrat dit liste vide)", strict=False)
def test_data_null_donne_liste_vide(tmp_path):
    c, _, _ = faire(tmp_path, lambda r, n: httpx.Response(200, json={"data": None, "pagination": {"has_more": False, "next_cursor": None}}))
    assert c.get("/v2/trades")["elements"] == []


# --- limiteur ---------------------------------------------------------------------------------


def test_limiteur_saut_d_horloge_en_arriere_ne_bloque_pas_indefiniment():
    h = Horloge()
    lim = Limiteur(2, 10.0, horloge=h, dormir=h.dormir)
    lim.attendre()
    lim.attendre()
    h.t -= 5.0  # horloge murale reculée (time.time)
    lim.attendre()  # doit se terminer
    assert sum(h.attentes) < 100


def test_limiteur_fenetre_glissante_pas_fixe():
    """Rafale de N à t0 puis N à t0+fenêtre-epsilon : la 2e rafale doit attendre."""
    h = Horloge()
    lim = Limiteur(2, 10.0, horloge=h, dormir=h.dormir)
    lim.attendre()
    lim.attendre()
    h.t += 9.0
    lim.attendre()
    assert sum(h.attentes) == pytest.approx(1.0, abs=0.01)


def test_limiteur_trades_separe_du_general(tmp_path, monkeypatch):
    monkeypatch.setattr(api, "LIMITE_TRADES", (1, 10.0))
    monkeypatch.setattr(api, "LIMITE_GENERALE", (100, 10.0))
    c, h, _ = faire(tmp_path, lambda r, n: page([n]))
    c.get("/v2/biggest-winners", {"i": 1})
    c.get("/v2/biggest-winners", {"i": 2})
    assert h.attentes == []
    c.get("/v2/trades", {"i": 1})
    c.get("/v2/trades", {"i": 2})
    assert sum(h.attentes) >= 10.0 - 1e-9
