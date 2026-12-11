"""Production du contrat `marches` depuis `data/raw/markets.parquet`.

Lancer : `uv run python -m polyinsider.data.marches`. Le schéma vient de `docs/contrats.toml`.
"""

from __future__ import annotations

import time
from pathlib import Path

import duckdb

from polyinsider import contrats

BRUT = "data/raw/markets.parquet"


def relation_marches(con, brut: Path):
    """Relation DuckDB du contrat `marches` (types exacts du contrat, paiements lus seulement si fermé)."""
    chemin = "'" + brut.as_posix().replace("'", "''") + "'"
    return con.sql(f"""
        WITH p AS (
            SELECT *,
                   string_split(regexp_replace(outcome_prices, '[\\[\\]'' ]', '', 'g'), ',') AS px
            FROM read_parquet({chemin})
        ),
        q AS (
            SELECT *,
                   (closed = 1) IS TRUE AS est_ferme,
                   CASE WHEN closed = 1 THEN TRY_CAST(px[1] AS DOUBLE) END AS p1,
                   CASE WHEN closed = 1 THEN TRY_CAST(px[2] AS DOUBLE) END AS p2
            FROM p
        )
        SELECT condition_id,
               question,
               event_id,
               event_title,
               CAST(neg_risk AS BOOLEAN) AS neg_risk,
               CAST(floor(epoch(created_at)) AS BIGINT) AS ts_creation,
               CAST(floor(epoch(end_date)) AS BIGINT) AS ts_fin_prevue,
               est_ferme AS ferme,
               p1 AS paiement_token1,
               p2 AS paiement_token2,
               (est_ferme AND coalesce(p1 IN (0, 1) AND p2 IN (0, 1) AND p1 + p2 = 1, false)) AS resolu,
               CAST(NULL AS BIGINT) AS ts_information_publique
        FROM q
    """)


def produire(racine=None, brut: str = BRUT) -> tuple[Path, bool]:
    """Produit le fichier `marches` s'il n'existe pas déjà ; renvoie (chemin, retrouvé sans recalcul)."""
    racine = Path(racine) if racine is not None else contrats.RACINE_DEFAUT
    contrats.empreinte_brute(brut, ecrire_cache=True, racine=racine)
    entrees = [{"chemin": brut, "type": "brut"}]
    existant = contrats.trouver("marches", {}, entrees, racine=racine)
    if existant is not None:
        return existant, True
    con = duckdb.connect()
    rel = relation_marches(con, racine / brut)
    chemin = contrats.ecrire(
        rel, "marches", {}, entrees, "M0.3", "ingenieur-donnees", racine=racine
    )
    return chemin, False


def main() -> None:
    """Produit (ou retrouve) le contrat `marches`, le vérifie en mode complet et l'affiche."""
    debut = time.time()
    chemin, retrouve = produire()
    print(("retrouvé sans recalcul : " if retrouve else "produit : ") + str(chemin))
    problemes = contrats.verifier(chemin, complet=True)
    print(f"vérification complète : {len(problemes)} problème(s)")
    for p in problemes:
        print(" -", p)
    print(f"durée : {time.time() - debut:.1f} s")


if __name__ == "__main__":
    main()
