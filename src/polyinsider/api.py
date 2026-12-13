"""Client minimal de la Data API v2 de Polymarket, avec cache disque.

- Une requête (toutes ses pages réunies) = un fichier `data/cache/api/<route>/<cle>.json.gz`.
- Pagination par curseur serveur (`pagination.next_cursor`) ; `offset` est refusé par l'API.
- Limiteur local à 80 % des limites de `docs/ressources.md` (800 requêtes / 10 s, 160 / 10 s pour
  /v2/trades). ATTENTION : ces chiffres ne sont pas vérifiés, la spécification officielle n'en donne
  aucun (seulement 429 / 503 avec `Retry-After`) ; le comportement fiable est le respect de `Retry-After`.
- Aucun accès réseau à l'import ; le transport, l'horloge et l'attente sont injectables pour les tests.
- Seules des requêtes GET vers la Data API sont émises.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import math
import os
import time
import warnings
import zlib
from collections import deque
from datetime import datetime, timezone
from pathlib import Path

import httpx

RACINE_DEFAUT = Path(__file__).resolve().parents[2]
BASE_DEFAUT = "https://data-api.polymarket.com"
DOSSIER_CACHE_DEFAUT = RACINE_DEFAUT / "data" / "cache" / "api"

# Routes dont la réponse change à chaque instant : jamais mises en cache (D3).
ROUTES_VIVANTES = ("/v2/status",)

LIMITE_GENERALE = (800, 10.0)  # 80 % de 1000 requêtes / 10 s (non vérifié)
LIMITE_TRADES = (160, 10.0)  # 80 % de 200 requetes / 10 s (non vérifié)

DELAI_MAX_S = 30.0
MAX_429 = 5
MAX_5XX = 3
ATTENTE_MAX_S = 120.0  # plafond appliqué à un Retry-After (protège contre une valeur absurde)
MSG_BLOQUE = "Accès bloqué : le VPN US est-il actif ? (piège Q22)"


class ErreurAPI(Exception):
    """Erreur renvoyée par l'API ou par le client (code HTTP, URL, extrait du corps, trace_id)."""

    def __init__(self, message, code=None, url=None, extrait=None, trace_id=None):
        self.code = code
        self.url = url
        self.extrait = extrait
        self.trace_id = trace_id
        details = [str(message)]
        if code is not None:
            details.append(f"code {code}")
        if url:
            details.append(f"url {url}")
        if trace_id:
            details.append(f"trace_id {trace_id}")
        if extrait:
            details.append(f"corps : {extrait}")
        super().__init__(" | ".join(details))


class AccesBloque(ErreurAPI):
    """Connexion impossible, erreur TLS ou page HTML au lieu de JSON : probablement le blocage depuis la France."""


# 1. Clé de cache ---------------------------------------------------------------------------


def _texte(valeur) -> str:
    """Valeur de paramètre en texte stable (bool en true/false, liste en valeurs séparées par des virgules)."""
    if isinstance(valeur, bool):
        return "true" if valeur else "false"
    if isinstance(valeur, (list, tuple)):
        return ",".join(_texte(v) for v in valeur)
    return str(valeur)


def _params_texte(params) -> dict[str, str]:
    """Paramètres convertis en texte ; les valeurs None sont ignorées."""
    sortie = {}
    for k, v in (params or {}).items():
        if k in ("cursor", "offset"):
            raise ValueError(f"paramètre {k!r} interdit (le curseur est géré par le client, offset est refusé par l'API)")
        if v is not None:
            sortie[str(k)] = _texte(v)
    return sortie


def _nom_route(route: str) -> str:
    """Route sans `/v2/` (ex. `biggest-winners`), utilisable comme nom de dossier."""
    nom = route.strip("/")
    if nom.startswith("v2/"):
        nom = nom[3:]
    nom = nom.replace("/", "_")
    if not nom or nom.startswith(".") or "\\" in nom or ":" in nom:
        raise ValueError(f"route invalide : {route!r}")
    return nom


def cle_cache(base, route, params, max_pages=None) -> str:
    """SHA-256 d'un JSON canonique (base, route, paramètres triés en texte, max_pages), sans curseur."""
    corps = {
        "base": str(base).rstrip("/"),
        "route": "/" + route.strip("/"),
        "params": _params_texte(params),
        "max_pages": max_pages,
    }
    texte = json.dumps(corps, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(texte.encode("utf-8")).hexdigest()


# 2. Limiteur de débit ----------------------------------------------------------------------


class Limiteur:
    """Fenêtre glissante : au plus `max_requetes` requêtes sur toute période de `fenetre_s` secondes."""

    def __init__(self, max_requetes, fenetre_s, horloge=None, dormir=None):
        if max_requetes < 1 or fenetre_s <= 0:
            raise ValueError("max_requetes >= 1 et fenetre_s > 0 requis")
        self.max_requetes = int(max_requetes)
        self.fenetre_s = float(fenetre_s)
        self._horloge = horloge or time.monotonic
        self._dormir = dormir or time.sleep
        self._instants: deque[float] = deque()

    def attendre(self) -> None:
        """Bloque juste le temps nécessaire, puis enregistre la requête."""
        while True:
            maintenant = self._horloge()
            while self._instants and maintenant - self._instants[0] >= self.fenetre_s:
                self._instants.popleft()
            if len(self._instants) < self.max_requetes:
                self._instants.append(maintenant)
                return
            self._dormir(max(self._instants[0] + self.fenetre_s - maintenant, 0.001))


# 3. Client ---------------------------------------------------------------------------------


def _extrait(reponse: httpx.Response, n=200) -> str:
    """Début du corps d'une réponse (texte, tronqué)."""
    try:
        return reponse.text[:n]
    except Exception:  # corps illisible
        return ""


def _est_html(reponse: httpx.Response) -> bool:
    """Vrai si la réponse est une page HTML (blocage) plutôt que du JSON."""
    if "html" in reponse.headers.get("content-type", "").lower():
        return True
    debut = _extrait(reponse, 100).lstrip().lower()
    return debut.startswith("<!doctype html") or debut.startswith("<html")


def _retry_after(reponse: httpx.Response):
    """Valeur de Retry-After en secondes (nombre), ou None."""
    brut = reponse.headers.get("retry-after")
    try:
        valeur = float(brut)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(valeur):
        return None
    return min(max(valeur, 0.0), ATTENTE_MAX_S)


def _attente_exponentielle(n: int) -> float:
    """1 s, 2 s, 4 s... (n commence à 0), plafonné."""
    return min(2.0**n, DELAI_MAX_S)


class ClientAPI:
    """Client de la Data API v2 avec cache disque, limiteur, nouvelles tentatives et pagination par curseur.

    `transport` : transport httpx (ex. `httpx.MockTransport`) ; `horloge` : secondes Unix (défaut
    `time.time`, sert à `recu_le`, à `duree_max_s` et au limiteur) ; `dormir` : fonction d'attente.
    """

    def __init__(self, base=BASE_DEFAUT, dossier_cache=None, transport=None, horloge=None, dormir=None):
        self.base = str(base).rstrip("/")
        self.dossier_cache = Path(dossier_cache) if dossier_cache is not None else DOSSIER_CACHE_DEFAUT
        self._horloge = horloge or time.time
        self._dormir = dormir or time.sleep
        self._http = httpx.Client(transport=transport, timeout=httpx.Timeout(DELAI_MAX_S))
        self._limiteurs = {}
        self.stats = {"reseau": 0, "cache": 0, "attentes_429": 0, "nouvelles_tentatives": 0}

    def close(self) -> None:
        self._http.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    # -- cache ---------------------------------------------------------------------------

    def chemin_cache(self, route, params=None, max_pages=None) -> Path:
        """Chemin du fichier de cache d'une requête."""
        cle = cle_cache(self.base, route, params, max_pages)
        return self.dossier_cache / _nom_route(route) / f"{cle}.json.gz"

    def _lire_cache(self, chemin: Path):
        """Contenu du fichier de cache, ou None s'il est absent ou illisible (avertissement)."""
        if not chemin.is_file():
            return None
        try:
            with gzip.open(chemin, "rt", encoding="utf-8") as f:
                contenu = json.load(f)
            if not (
                isinstance(contenu, dict)
                and {"requete", "recu_le", "pages", "elements"} <= contenu.keys()
                and isinstance(contenu["recu_le"], str)
            ):
                raise ValueError("structure inattendue")
            datetime.fromisoformat(contenu["recu_le"])
        except (OSError, EOFError, ValueError, zlib.error) as e:
            warnings.warn(f"cache illisible ({chemin.name}) : {e} ; la requête est refaite", stacklevel=3)
            return None
        return contenu

    def _ecrire_cache(self, chemin: Path, contenu: dict) -> None:
        """Écriture atomique : fichier temporaire puis renommage."""
        chemin.parent.mkdir(parents=True, exist_ok=True)
        tmp = chemin.with_name(f"{chemin.name}.{os.getpid()}.tmp")
        try:
            with gzip.open(tmp, "wt", encoding="utf-8") as f:
                json.dump(contenu, f, ensure_ascii=False, allow_nan=False)
            os.replace(tmp, chemin)
        finally:
            tmp.unlink(missing_ok=True)

    def _frais(self, contenu: dict, duree_max_s) -> bool:
        """Vrai si le contenu du cache est assez récent pour `duree_max_s` (None = sans limite)."""
        if duree_max_s is None:
            return True
        recu = datetime.fromisoformat(contenu["recu_le"]).timestamp()
        return self._horloge() - recu <= duree_max_s

    # -- réseau --------------------------------------------------------------------------

    def _limiteur(self, route: str) -> Limiteur:
        genre = "trades" if _nom_route(route) == "trades" else "general"
        if genre not in self._limiteurs:
            max_req, fenetre = LIMITE_TRADES if genre == "trades" else LIMITE_GENERALE
            self._limiteurs[genre] = Limiteur(max_req, fenetre, self._horloge, self._dormir)
        return self._limiteurs[genre]

    def _page(self, route: str, params: dict) -> dict:
        """Une page : limiteur, nouvelles tentatives, 429. Renvoie le JSON décodé (dict)."""
        url = f"{self.base}/{route.strip('/')}"
        limiteur = self._limiteur(route)
        n_429 = n_5xx = 0
        while True:
            limiteur.attendre()
            self.stats["reseau"] += 1
            try:
                rep = self._http.get(url, params=params)
            except httpx.ConnectTimeout as e:
                if n_5xx >= MAX_5XX:
                    raise AccesBloque(MSG_BLOQUE, url=url, extrait=type(e).__name__) from e
                n_5xx += 1
                self.stats["nouvelles_tentatives"] += 1
                self._dormir(_attente_exponentielle(n_5xx - 1))
                continue
            except httpx.TimeoutException as e:
                if n_5xx >= MAX_5XX:
                    raise ErreurAPI("délai dépassé", url=url, extrait=type(e).__name__) from e
                n_5xx += 1
                self.stats["nouvelles_tentatives"] += 1
                self._dormir(_attente_exponentielle(n_5xx - 1))
                continue
            except httpx.TransportError as e:
                detail = f"{type(e).__name__}: {e}"[:200]
                if isinstance(e, (httpx.ConnectError, httpx.ProxyError)) or "ssl" in detail.lower():
                    # connexion refusée ou erreur TLS : blocage probable, inutile de réessayer
                    raise AccesBloque(MSG_BLOQUE, url=url, extrait=detail) from e
                # coupure en cours de route (ReadError, RemoteProtocolError...) : on réessaie
                if n_5xx >= MAX_5XX:
                    raise ErreurAPI("coupure de connexion persistante", url=url, extrait=detail) from e
                n_5xx += 1
                self.stats["nouvelles_tentatives"] += 1
                self._dormir(_attente_exponentielle(n_5xx - 1))
                continue

            trace = rep.headers.get("x-trace-id")
            if _est_html(rep):
                raise AccesBloque(MSG_BLOQUE, code=rep.status_code, url=url, extrait=_extrait(rep), trace_id=trace)
            if rep.status_code == 429:
                if n_429 >= MAX_429:
                    raise ErreurAPI("limite de débit (429) persistante", 429, url, _extrait(rep), trace)
                attente = _retry_after(rep)
                self._dormir(attente if attente is not None else _attente_exponentielle(n_429))
                n_429 += 1
                self.stats["attentes_429"] += 1
                continue
            if rep.status_code >= 500:
                if n_5xx >= MAX_5XX:
                    raise ErreurAPI("erreur serveur persistante", rep.status_code, url, _extrait(rep), trace)
                attente = _retry_after(rep)
                self._dormir(attente if attente is not None else _attente_exponentielle(n_5xx))
                n_5xx += 1
                self.stats["nouvelles_tentatives"] += 1
                continue
            if not 200 <= rep.status_code < 300:
                raise ErreurAPI("erreur HTTP", rep.status_code, url, _extrait(rep), trace)
            try:
                corps = rep.json()
            except ValueError as e:
                raise ErreurAPI("réponse non JSON", rep.status_code, url, _extrait(rep), trace) from e
            if not isinstance(corps, dict) or "data" not in corps:
                raise ErreurAPI("réponse sans champ data", rep.status_code, url, _extrait(rep), trace)
            return corps

    def _telecharger(self, route: str, params: dict, max_pages) -> tuple[object, int]:
        """Toutes les pages (curseur) ; renvoie (éléments, nombre de pages)."""
        elements = None
        pages = 0
        vus: set[str] = set()
        courants = dict(params)
        while True:
            corps = self._page(route, courants)
            pages += 1
            data = corps["data"]
            if data is None:
                data = []
            if isinstance(data, list):
                elements = (elements or []) + data
            else:
                elements = data  # route non paginée (ex. /v2/status)
            pagination = corps.get("pagination")
            if not isinstance(pagination, dict):
                break
            suivant = pagination.get("next_cursor")
            if pagination.get("has_more") is False:
                break
            if suivant is None:
                if pagination.get("has_more") is True:
                    raise ErreurAPI("has_more vrai sans next_cursor (réponse tronquée)", url=f"{self.base}{route}")
                break
            if max_pages is not None and pages >= max_pages:
                break
            if suivant in vus:
                raise ErreurAPI("curseur déjà vu (boucle de pagination)", url=f"{self.base}{route}")
            vus.add(suivant)
            courants = {**params, "cursor": suivant}
        return elements, pages

    # -- interface publique --------------------------------------------------------------

    def get(self, route, params=None, rafraichir=False, duree_max_s=None, max_pages=None) -> dict:
        """Réponse d'une route : {"requete", "recu_le", "pages", "elements"}, depuis le cache si possible."""
        if max_pages is not None and max_pages < 1:
            raise ValueError("max_pages doit être >= 1 (ou None)")
        texte = _params_texte(params)
        vivante = "/" + route.strip("/") in ROUTES_VIVANTES
        chemin = None if vivante else self.chemin_cache(route, texte, max_pages)
        if chemin is not None and not rafraichir:
            contenu = self._lire_cache(chemin)
            if contenu is not None and self._frais(contenu, duree_max_s):
                self.stats["cache"] += 1
                return contenu
        elements, pages = self._telecharger(route, texte, max_pages)
        contenu = {
            "requete": {"base": self.base, "route": "/" + route.strip("/"), "params": texte, "max_pages": max_pages},
            "recu_le": datetime.fromtimestamp(self._horloge(), timezone.utc).isoformat(timespec="seconds"),
            "pages": pages,
            "elements": elements,
        }
        if chemin is not None:
            self._ecrire_cache(chemin, contenu)
        return contenu

    def statut(self) -> dict:
        """/v2/status (jamais en cache)."""
        return self.get("/v2/status")

    def plus_gros_gagnants(self, max_pages=None, rafraichir=False, duree_max_s=None, **params) -> dict:
        """/v2/biggest-winners, toutes les pages (ou `max_pages`)."""
        return self.get(
            "/v2/biggest-winners", params, rafraichir=rafraichir, duree_max_s=duree_max_s, max_pages=max_pages
        )


def main() -> None:
    """Essai : /v2/status puis la première page de /v2/biggest-winners, avec les compteurs."""
    with ClientAPI() as client:
        st = client.statut()["elements"]
        print("status : computed_at", st.get("computed_at"), "| age_seconds", st.get("age_seconds"))
        print("serving.lag_seconds :", (st.get("serving") or {}).get("lag_seconds"))
        gagnants = client.plus_gros_gagnants(max_pages=1)
        lignes = gagnants["elements"]
        print(f"biggest-winners : {len(lignes)} lignes, {gagnants['pages']} page(s), reçu le {gagnants['recu_le']}")
        if lignes:
            print("champs :", ", ".join(lignes[0].keys()))
        print("stats :", client.stats)


if __name__ == "__main__":
    main()
