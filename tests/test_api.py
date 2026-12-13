"""Tests de polyinsider.api : aucun accès réseau (httpx.MockTransport, horloge et attente simulées)."""

import gzip
import json

import httpx
import pytest

from polyinsider import api
from polyinsider.api import AccesBloque, ClientAPI, ErreurAPI, Limiteur, cle_cache


class Faux:
    """Transport simulé : file de réponses (ou fonction), journal des requêtes."""

    def __init__(self, reponses=None, fonction=None):
        self.reponses = list(reponses or [])
        self.fonction = fonction
        self.requetes = []

    def __call__(self, requete: httpx.Request) -> httpx.Response:
        self.requetes.append(requete)
        if self.fonction:
            return self.fonction(requete, len(self.requetes))
        rep = self.reponses.pop(0)
        if isinstance(rep, Exception):
            raise rep
        return rep


def ok(data, suivant=None, **pagination):
    corps = {"data": data}
    if suivant is not None or pagination:
        corps["pagination"] = {"limit": 2, "offset": 0, "has_more": suivant is not None, "next_cursor": suivant}
    return httpx.Response(200, json=corps)


class Horloge:
    def __init__(self):
        self.t = 1_800_000_000.0
        self.attentes = []

    def __call__(self):
        return self.t

    def dormir(self, s):
        self.attentes.append(s)
        self.t += s


@pytest.fixture
def h():
    return Horloge()


def client(tmp_path, h, faux):
    return ClientAPI(
        base="https://exemple.test",
        dossier_cache=tmp_path / "cache é",
        transport=httpx.MockTransport(faux),
        horloge=h,
        dormir=h.dormir,
    )


def fichiers(tmp_path):
    return sorted(p for p in (tmp_path / "cache é").rglob("*") if p.is_file())


# --- clé de cache -----------------------------------------------------------------------------


def test_cle_ordre_des_parametres_sans_effet():
    assert cle_cache("b", "/v2/x", {"a": 1, "b": 2}) == cle_cache("b", "/v2/x", {"b": 2, "a": 1})


def test_cle_parametre_different():
    assert cle_cache("b", "/v2/x", {"a": 1}) != cle_cache("b", "/v2/x", {"a": 2})
    assert cle_cache("b", "/v2/x", {"a": 1}) != cle_cache("b", "/v2/y", {"a": 1})


def test_cle_types_stables():
    assert cle_cache("b", "/v2/x", {"a": 1}) == cle_cache("b", "/v2/x", {"a": "1"})
    assert cle_cache("b", "/v2/x", {"a": True}) == cle_cache("b", "/v2/x", {"a": "true"})
    assert cle_cache("b", "/v2/x", {"a": ["1", "2"]}) == cle_cache("b", "/v2/x", {"a": "1,2"})
    assert cle_cache("b", "/v2/x", {"a": None}) == cle_cache("b", "/v2/x", {})
    assert cle_cache("b", "/v2/x", None) == cle_cache("b", "/v2/x", {})


def test_cle_max_pages_dans_la_cle():
    assert cle_cache("b", "/v2/x", {}, max_pages=1) != cle_cache("b", "/v2/x", {})


def test_curseur_et_offset_interdits():
    with pytest.raises(ValueError):
        cle_cache("b", "/v2/x", {"cursor": "abc"})
    with pytest.raises(ValueError):
        cle_cache("b", "/v2/x", {"offset": 0})


# --- cache ------------------------------------------------------------------------------------


def test_meme_requete_deux_fois_un_seul_appel(tmp_path, h):
    f = Faux([ok([{"a": 1}])])
    c = client(tmp_path, h, f)
    r1 = c.get("/v2/trades", {"user": "0x1"})
    r2 = c.get("/v2/trades", {"user": "0x1"})
    assert len(f.requetes) == 1
    assert r1 == r2
    assert r1["elements"] == [{"a": 1}] and r1["pages"] == 1
    assert c.stats["reseau"] == 1 and c.stats["cache"] == 1
    assert r1["recu_le"].endswith("+00:00")
    assert r1["requete"]["route"] == "/v2/trades"


def test_chemin_avec_accents_et_dossier_route(tmp_path, h):
    c = client(tmp_path, h, Faux([ok([])]))
    c.get("/v2/biggest-winners", {"category": "sports é"})
    (p,) = fichiers(tmp_path)
    assert p.parent.name == "biggest-winners" and p.name.endswith(".json.gz")
    assert "cache é" in str(p)


def test_reponse_non_2xx_jamais_en_cache(tmp_path, h):
    f = Faux([httpx.Response(404, json={"error": "x", "code": "not_found"})])
    c = client(tmp_path, h, f)
    with pytest.raises(ErreurAPI) as e:
        c.get("/v2/trades")
    assert e.value.code == 404
    assert fichiers(tmp_path) == []


def test_404_erreur_immediate_avec_trace(tmp_path, h):
    f = Faux([httpx.Response(404, json={"error": "x"}, headers={"x-trace-id": "T1"})])
    c = client(tmp_path, h, f)
    with pytest.raises(ErreurAPI) as e:
        c.get("/v2/trades")
    assert e.value.trace_id == "T1" and "exemple.test" in e.value.url
    assert len(f.requetes) == 1 and h.attentes == []


def test_route_vivante_jamais_en_cache(tmp_path, h):
    f = Faux([ok({"age_seconds": 1}), ok({"age_seconds": 2})])
    c = client(tmp_path, h, f)
    assert c.statut()["elements"] == {"age_seconds": 1}
    assert c.statut()["elements"] == {"age_seconds": 2}
    assert len(f.requetes) == 2
    assert fichiers(tmp_path) == []


def test_rafraichir_remplace_le_fichier(tmp_path, h):
    f = Faux([ok([1]), ok([2])])
    c = client(tmp_path, h, f)
    c.get("/v2/trades")
    assert c.get("/v2/trades", rafraichir=True)["elements"] == [2]
    assert c.get("/v2/trades")["elements"] == [2]
    assert len(f.requetes) == 2 and len(fichiers(tmp_path)) == 1


def test_duree_max(tmp_path, h):
    f = Faux([ok([1]), ok([2])])
    c = client(tmp_path, h, f)
    c.get("/v2/trades")
    h.t += 100
    assert c.get("/v2/trades", duree_max_s=200)["elements"] == [1]
    assert c.get("/v2/trades", duree_max_s=50)["elements"] == [2]
    assert len(f.requetes) == 2


def test_cache_corrompu_avertissement_et_retelechargement(tmp_path, h):
    f = Faux([ok([1]), ok([2])])
    c = client(tmp_path, h, f)
    c.get("/v2/trades")
    (p,) = fichiers(tmp_path)
    p.write_bytes(b"pas du gzip")
    with pytest.warns(UserWarning, match="cache illisible"):
        r = c.get("/v2/trades")
    assert r["elements"] == [2]
    assert c.get("/v2/trades")["elements"] == [2]


def test_cache_json_invalide_dans_gzip(tmp_path, h):
    f = Faux([ok([1]), ok([2])])
    c = client(tmp_path, h, f)
    c.get("/v2/trades")
    (p,) = fichiers(tmp_path)
    with gzip.open(p, "wt") as g:
        g.write('{"autre": 1}')
    with pytest.warns(UserWarning):
        assert c.get("/v2/trades")["elements"] == [2]


def test_aucun_fichier_temporaire(tmp_path, h):
    c = client(tmp_path, h, Faux([ok([1])]))
    c.get("/v2/trades")
    assert all(not p.name.endswith(".tmp") for p in fichiers(tmp_path))


def test_ecriture_echouee_ne_laisse_pas_de_temporaire(tmp_path, h, monkeypatch):
    c = client(tmp_path, h, Faux([ok([1])]))

    def casse(src, dst):
        raise OSError("disque")

    monkeypatch.setattr(api.os, "replace", casse)
    with pytest.raises(OSError):
        c.get("/v2/trades")
    assert fichiers(tmp_path) == []


# --- erreurs et nouvelles tentatives ----------------------------------------------------------


def test_429_retry_after_puis_succes(tmp_path, h):
    f = Faux([httpx.Response(429, headers={"Retry-After": "7"}, json={"error": "x"}), ok([1])])
    c = client(tmp_path, h, f)
    assert c.get("/v2/trades")["elements"] == [1]
    assert h.attentes == [7.0]
    assert c.stats["attentes_429"] == 1 and c.stats["reseau"] == 2


def test_429_sans_retry_after_attente_exponentielle(tmp_path, h):
    f = Faux([httpx.Response(429, json={}), httpx.Response(429, json={}), ok([1])])
    c = client(tmp_path, h, f)
    c.get("/v2/trades")
    assert h.attentes == [1.0, 2.0]


def test_429_repete_au_dela_de_5(tmp_path, h):
    f = Faux(fonction=lambda r, n: httpx.Response(429, headers={"Retry-After": "1"}, json={}))
    c = client(tmp_path, h, f)
    with pytest.raises(ErreurAPI) as e:
        c.get("/v2/trades")
    assert e.value.code == 429
    assert c.stats["attentes_429"] == 5 and len(f.requetes) == 6
    assert fichiers(tmp_path) == []


def test_5xx_puis_succes(tmp_path, h):
    f = Faux([httpx.Response(503, headers={"Retry-After": "3"}, json={}), httpx.Response(500, json={}), ok([1])])
    c = client(tmp_path, h, f)
    assert c.get("/v2/trades")["elements"] == [1]
    assert h.attentes == [3.0, 2.0]
    assert c.stats["nouvelles_tentatives"] == 2


def test_5xx_persistant_erreur_apres_3_tentatives(tmp_path, h):
    f = Faux(fonction=lambda r, n: httpx.Response(500, json={}))
    c = client(tmp_path, h, f)
    with pytest.raises(ErreurAPI) as e:
        c.get("/v2/trades")
    assert e.value.code == 500 and len(f.requetes) == 4
    assert c.stats["nouvelles_tentatives"] == 3
    assert fichiers(tmp_path) == []


def test_delai_depasse_puis_succes(tmp_path, h):
    f = Faux([httpx.ReadTimeout("lent"), ok([1])])
    c = client(tmp_path, h, f)
    assert c.get("/v2/trades")["elements"] == [1]
    assert c.stats["nouvelles_tentatives"] == 1


def test_delai_depasse_persistant(tmp_path, h):
    f = Faux(fonction=lambda r, n: (_ for _ in ()).throw(httpx.ReadTimeout("lent")))
    c = client(tmp_path, h, f)
    with pytest.raises(ErreurAPI) as e:
        c.get("/v2/trades")
    assert not isinstance(e.value, AccesBloque)
    assert len(f.requetes) == 4


def test_html_acces_bloque(tmp_path, h):
    f = Faux([httpx.Response(200, text="<html>bloqué</html>", headers={"content-type": "text/html"})])
    c = client(tmp_path, h, f)
    with pytest.raises(AccesBloque, match="VPN US"):
        c.get("/v2/trades")
    assert fichiers(tmp_path) == []


def test_html_sur_403_acces_bloque(tmp_path, h):
    f = Faux([httpx.Response(403, text="<!DOCTYPE html><p>x</p>")])
    with pytest.raises(AccesBloque):
        client(tmp_path, h, f).get("/v2/trades")


def test_erreur_de_connexion_acces_bloque(tmp_path, h):
    f = Faux([httpx.ConnectError("refusé")])
    with pytest.raises(AccesBloque, match="Q22"):
        client(tmp_path, h, f).get("/v2/trades")


def test_json_invalide_erreur_api(tmp_path, h):
    f = Faux([httpx.Response(200, text="pas du json", headers={"content-type": "application/json"})])
    with pytest.raises(ErreurAPI) as e:
        client(tmp_path, h, f).get("/v2/trades")
    assert not isinstance(e.value, AccesBloque)


def test_acces_bloque_est_une_erreur_api():
    assert issubclass(AccesBloque, ErreurAPI)


# --- pagination -------------------------------------------------------------------------------


def pages(*suites):
    """Transport paginé : page i renvoie suites[i] et le curseur c{i+1} (null pour la dernière)."""

    def fonction(requete, n):
        i = 0 if "cursor" not in requete.url.params else int(requete.url.params["cursor"][1:])
        suivant = f"c{i + 1}" if i + 1 < len(suites) else None
        return ok(suites[i], suivant)

    return Faux(fonction=fonction)


def test_pagination_suit_le_curseur_jusqu_a_null(tmp_path, h):
    f = pages([1, 2], [3, 4], [5])
    c = client(tmp_path, h, f)
    r = c.get("/v2/biggest-winners", {"limit": 2, "category": "sports"})
    assert r["elements"] == [1, 2, 3, 4, 5] and r["pages"] == 3
    assert len(f.requetes) == 3
    assert len(fichiers(tmp_path)) == 1
    # mêmes filtres à chaque page, jamais d'offset
    for rq in f.requetes:
        assert rq.url.params["limit"] == "2" and rq.url.params["category"] == "sports"
        assert "offset" not in rq.url.params
    assert "cursor" not in f.requetes[0].url.params
    assert f.requetes[2].url.params["cursor"] == "c2"
    # 2e passage : relu sans réseau
    assert c.get("/v2/biggest-winners", {"category": "sports", "limit": 2}) == r
    assert len(f.requetes) == 3


def test_max_pages_respecte_et_dans_la_cle(tmp_path, h):
    f = pages([1], [2], [3])
    c = client(tmp_path, h, f)
    r1 = c.get("/v2/biggest-winners", max_pages=1)
    assert r1["elements"] == [1] and r1["pages"] == 1 and len(f.requetes) == 1
    r2 = c.get("/v2/biggest-winners")
    assert r2["elements"] == [1, 2, 3]
    assert len(fichiers(tmp_path)) == 2


def test_boucle_de_curseur_detectee(tmp_path, h):
    f = Faux(fonction=lambda r, n: ok([n], "meme"))
    c = client(tmp_path, h, f)
    with pytest.raises(ErreurAPI, match="curseur"):
        c.get("/v2/biggest-winners")
    assert len(f.requetes) == 2  # le curseur répété est vu dès la 2e réponse
    assert fichiers(tmp_path) == []


def test_has_more_faux_arrete(tmp_path, h):
    rep = httpx.Response(
        200, json={"data": [1], "pagination": {"limit": 1, "offset": 0, "has_more": False, "next_cursor": "x"}}
    )
    f = Faux([rep])
    assert client(tmp_path, h, f).get("/v2/trades")["pages"] == 1


def test_page_en_erreur_au_milieu_aucun_fichier(tmp_path, h):
    f = Faux([ok([1], "c1"), httpx.Response(400, json={"error": "curseur"})])
    c = client(tmp_path, h, f)
    with pytest.raises(ErreurAPI):
        c.get("/v2/trades")
    assert fichiers(tmp_path) == []
    # la fois suivante repart de zéro
    f2 = pages([1], [2])
    c2 = client(tmp_path, h, f2)
    assert c2.get("/v2/trades")["elements"] == [1, 2]
    assert "cursor" not in f2.requetes[0].url.params


def test_plus_gros_gagnants_raccourci(tmp_path, h):
    f = pages([1], [2])
    c = client(tmp_path, h, f)
    r = c.plus_gros_gagnants(max_pages=1, time_period="week")
    assert r["elements"] == [1]
    assert f.requetes[0].url.path == "/v2/biggest-winners"
    assert f.requetes[0].url.params["time_period"] == "week"


# --- limiteur ---------------------------------------------------------------------------------


def test_limiteur_jamais_plus_de_n_par_fenetre():
    h = Horloge()
    lim = Limiteur(3, 10.0, horloge=h, dormir=h.dormir)
    instants = []
    for _ in range(10):
        lim.attendre()
        instants.append(h.t)
    for i, t in enumerate(instants):
        assert sum(1 for u in instants if t - 10.0 < u <= t) <= 3
    assert h.t - instants[0] >= 30.0 - 10.0  # 10 requêtes à 3 par 10 s


def test_limiteur_ne_dort_pas_sous_la_limite():
    h = Horloge()
    lim = Limiteur(5, 10.0, horloge=h, dormir=h.dormir)
    for _ in range(5):
        lim.attendre()
    assert h.attentes == []


def test_limiteur_a_la_limite_exacte_de_la_fenetre():
    h = Horloge()
    lim = Limiteur(1, 10.0, horloge=h, dormir=h.dormir)
    lim.attendre()
    h.t += 10.0  # exactement une fenêtre : la place est libre
    lim.attendre()
    assert h.attentes == []


def test_limiteur_parametres_invalides():
    with pytest.raises(ValueError):
        Limiteur(0, 10)
    with pytest.raises(ValueError):
        Limiteur(1, 0)


def test_client_utilise_le_limiteur(tmp_path, h, monkeypatch):
    monkeypatch.setattr(api, "LIMITE_GENERALE", (2, 10.0))
    f = Faux(fonction=lambda r, n: ok([n]))
    c = client(tmp_path, h, f)
    for i in range(3):
        c.get("/v2/biggest-winners", {"i": i})
    assert sum(h.attentes) >= 10.0 - 1e-9


# --- corrections de relecture ------------------------------------------------------------------


def test_cache_gzip_corps_altere_refait_la_requete(tmp_path, h):
    f = Faux([ok([1]), ok([1])])
    c = client(tmp_path, h, f)
    c.get("/v2/trades")
    chemin = fichiers(tmp_path)[0]
    brut = bytearray(chemin.read_bytes())
    for i in range(12, len(brut) - 8):
        brut[i] ^= 0xFF
    chemin.write_bytes(bytes(brut))
    with pytest.warns(UserWarning, match="cache illisible"):
        assert c.get("/v2/trades")["elements"] == [1]
    assert len(f.requetes) == 2


def test_has_more_vrai_sans_curseur_erreur_et_rien_en_cache(tmp_path, h):
    rep = httpx.Response(
        200, json={"data": [1], "pagination": {"limit": 1, "offset": 0, "has_more": True, "next_cursor": None}}
    )
    with pytest.raises(ErreurAPI, match="has_more"):
        client(tmp_path, h, Faux([rep])).get("/v2/trades")
    assert fichiers(tmp_path) == []


def test_data_null_donne_liste_vide(tmp_path, h):
    r = client(tmp_path, h, Faux([httpx.Response(200, json={"data": None})])).get("/v2/trades")
    assert r["elements"] == []


def test_coupure_transitoire_reessayee_puis_succes(tmp_path, h):
    f = Faux([httpx.ReadError("coupé"), httpx.RemoteProtocolError("coupé"), ok([1])])
    assert client(tmp_path, h, f).get("/v2/trades")["elements"] == [1]


def test_coupure_persistante_erreur_api_pas_acces_bloque(tmp_path, h):
    f = Faux(fonction=lambda r, n: (_ for _ in ()).throw(httpx.ReadError("coupé")))
    with pytest.raises(ErreurAPI) as e:
        client(tmp_path, h, f).get("/v2/trades")
    assert not isinstance(e.value, AccesBloque)
    assert len(f.requetes) == 4


@pytest.mark.parametrize("valeur", ["nan", "inf", "-inf"])
def test_retry_after_non_fini_attente_exponentielle(tmp_path, h, valeur):
    f = Faux([httpx.Response(429, headers={"retry-after": valeur}), ok([1])])
    assert client(tmp_path, h, f).get("/v2/trades")["elements"] == [1]
    assert h.attentes[-1] == 1.0


def test_fichier_temporaire_unique_par_processus(tmp_path, h, monkeypatch):
    vus = []
    reel = api.os.replace
    monkeypatch.setattr(api.os, "replace", lambda a, b: (vus.append(str(a)), reel(a, b))[1])
    client(tmp_path, h, Faux([ok([1])])).get("/v2/trades")
    assert f".{api.os.getpid()}.tmp" in vus[0]


@pytest.mark.parametrize("n", [0, -1])
def test_max_pages_invalide(tmp_path, h, n):
    with pytest.raises(ValueError):
        client(tmp_path, h, Faux([])).get("/v2/trades", max_pages=n)
