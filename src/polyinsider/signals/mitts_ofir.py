"""
Reproduction du screening statistique de Mitts & Ofir (2026),
« From Iran to Taylor Swift: Informed Trading in Prediction Markets », Partie IV.

Source : papiers scientifiques/From Iran to Taylor Swift Informed Trading in Prediction Markets.pdf
Les numéros de page cités sont ceux imprimés en bas de page (page PDF = page imprimée + 1).

    p.60       univers : marchés à >= 10 000 $ de volume depuis le 1er février 2024
    p.61       aggregate fill filter (notes 350-352)
    p.62-63    z_bet_cross (poids 25), z_bet_within (poids 20)
    p.63       z_profit_cross (poids 30), late_buy_fraction (poids 15),
               directional concentration (poids 10), note 354 (z_bet_within = 0 si 1 seul marché)
    p.64       filtre z_bet_cross > 2 ou z_bet_within > 2, note 355 (formule du score composite)
    p.65-66    ordre du pipeline : aggregate fills -> volume marché >= 10 000 $
               -> >= 3 wallets acheteurs -> achat >= 500 $ par wallet -> filtre z > 2

Données : users.parquet du dépôt HuggingFace wilsonwangwang/Polymarket_data_fixed (51,5 Go)
          + data/raw/markets.parquet (pour savoir quel côté a gagné).

Lancement (depuis la racine du projet) :
    uv run python -m polyinsider.signals.mitts_ofir                  # users.parquet local si présent, sinon URL
    uv run python -m polyinsider.signals.mitts_ofir --users <chemin|URL> --sortie <dossier>
Tests : uv run pytest tests/test_mitts_ofir.py
"""

from __future__ import annotations

import argparse
import time
from pathlib import Path

import duckdb

# ###########################################################################
#
#   >>> CHOIX DU MODÈLE : C'EST ICI QU'ON PASSE D'UN MODÈLE À L'AUTRE <<<
#
#   MODELE = "notre_choix"  (par défaut, modèle de travail du projet)
#       - une paire = (wallet, marché) : les achats OUI et NON d'un même wallet
#         dans un même marché sont additionnés ;
#       - les z-scores négatifs sont gardés tels quels dans le score.
#
#   MODELE = "article"  (UNIQUEMENT pour vérifier que notre code reproduit l'article)
#       - une paire = (wallet, marché, token d'issue) : OUI et NON comptent comme
#         deux « marchés » distincts. Non écrit dans l'article, mais déduit de sa
#         Table 2 (p.67) : ses n°2, 3, 4 et 6 correspondent au dollar près à nos
#         chiffres séparés par token ;
#       - les z-scores négatifs sont ramenés à 0 dans le score. Non écrit non plus,
#         mais le score minimum publié vaut exactement 40,0 (p.66) = 20 x 2.
#
#   Pourquoi revenir ensuite à "notre_choix" : un wallet qui achète OUI et NON
#   (teneur de marché, arbitragiste) apparaît dans le modèle "article" comme deux
#   paris très directionnels, dont un « gagnant suspect » ; et ramener un z de profit
#   négatif à 0 remonte les gros perdants dans le classement.
#
#   On peut aussi choisir sans modifier ce fichier :
#       uv run python -m polyinsider.signals.mitts_ofir --modele article
#
# ###########################################################################

MODELE = "notre_choix"

MODELES = {
    "notre_choix": {"unite_par_token": False, "ecreter_z_negatifs": False},
    "article":     {"unite_par_token": True,  "ecreter_z_negatifs": True},
}


def option(nom: str) -> bool:
    """Valeur d'une option du modèle choisi (lue au moment de l'appel)."""
    return MODELES[MODELE][nom]


# ---------------------------------------------------------------------------
# 1. Paramètres (tous issus de l'article, sauf mention contraire)
# ---------------------------------------------------------------------------

URL_USERS = (
    "https://huggingface.co/datasets/wilsonwangwang/Polymarket_data_fixed/"
    "resolve/main/users.parquet"
)
USERS_LOCAL = Path("data/raw/users.parquet")
MARKETS_LOCAL = Path("data/raw/markets.parquet")
DOSSIER_SORTIE = Path("data/processed")

# Période d'étude : « February 1, 2024 through February 2026 » (p.60, note 348).
DEBUT_ETUDE = "2024-02-01"
FIN_ETUDE_EXCLUE = "2026-03-01"  # fin février 2026 incluse

VOLUME_MARCHE_MIN = 10_000  # $ de volume acheteur par marché (p.60, p.65)
NB_ACHETEURS_MIN = 3        # wallets acheteurs distincts par marché (p.66, note 356)
ACHAT_WALLET_MIN = 500      # $ achetés par le wallet dans le marché (p.64, p.66)
SEUIL_Z = 2.0               # z_bet_cross > 2 OU z_bet_within > 2 (p.64, note 356)
FENETRE_TARDIVE_H = 48      # dernières 48 h avant le dernier trade du marché (p.63)

# Poids (p.63-64, note 355).
POIDS = {
    "z_bet_cross": 25,
    "z_bet_within": 20,
    "z_profit_cross": 30,
    "late_buy_fraction": 15,
    "directional_score": 10,
}

# Échelle des deux signaux en fraction (voir score_composite() : point incertain).
#   "coherente" : S = 25 z_cross + 20 z_within + 30 z_profit + 15 late + 10 dir
#   "litterale" : S = ... + 15 (late x 100) + 10 (dir x 100)   (formule de la note 355 prise au pied de la lettre)
ECHELLE_FRACTIONS = "coherente"

# Population de référence des z-scores transversaux (point incertain, voir calculer_signaux()).
#   "paires_500"     : uniquement les wallets ayant acheté >= 500 $ dans le marché
#   "tous_acheteurs" : tous les wallets acheteurs du marché
REFERENCE_Z = "paires_500"


# ---------------------------------------------------------------------------
# 2. Connexion DuckDB
# ---------------------------------------------------------------------------

def connecter(dossier_tmp: Path) -> duckdb.DuckDBPyConnection:
    """DuckDB lit le Parquet par morceaux et déborde sur disque si la RAM ne suffit pas."""
    con = duckdb.connect()
    con.sql("INSTALL httpfs; LOAD httpfs;")  # pour lire directement depuis l'URL HuggingFace
    dossier_tmp.mkdir(parents=True, exist_ok=True)
    con.sql(f"SET temp_directory = '{dossier_tmp.as_posix()}'")
    con.sql("SET preserve_insertion_order = false")  # économise de la mémoire
    return con


# ---------------------------------------------------------------------------
# 3. Étape 1 — Aggregate fill filter (p.61, notes 350-352)
# ---------------------------------------------------------------------------

def extraire_fills_agreges(con, source_users: str, cache: Path) -> None:
    """Ne garde que les fills où le contrat d'échange est la contrepartie.

    Dans users.parquet, chaque transaction de matching contient :
      - une ligne role='maker' par ordre maker exécuté (fills entre deux wallets
        utilisateurs = « component fills », exclus par l'article) ;
      - UNE ligne role='taker' : l'événement OrderFilled émis entre le taker et le
        contrat d'échange. Sa quantité est la somme des fills makers et son prix la
        moyenne pondérée : c'est l'ordre CLOB complet = « aggregate fill ».
    Vérifié sur un groupe de lignes (≈1 M lignes) : 1 seule ligne taker par
    transaction, quantité = somme des makers dans 99,9 % des cas.

    Le résultat est mis en cache : l'extraction (lecture de 51 Go) n'est faite qu'une fois.
    """
    if cache.exists():
        print(f"[1] Cache trouvé : {cache}")
        return
    print(f"[1] Extraction des aggregate fills depuis {source_users} (long : 51 Go à lire)…")
    t0 = time.time()
    cache.parent.mkdir(parents=True, exist_ok=True)
    con.sql(f"""
        COPY (
            SELECT
                timestamp::BIGINT        AS ts,
                address                  AS wallet,
                condition_id,
                nonusdc_side             AS cote,       -- 'token1' ou 'token2'
                direction,                              -- 'BUY' ou 'SELL'
                usd_amount,
                token_amount
            FROM read_parquet('{source_users}')
            WHERE role = 'taker'
              AND timestamp >= epoch(TIMESTAMP '{DEBUT_ETUDE}')
              AND timestamp <  epoch(TIMESTAMP '{FIN_ETUDE_EXCLUE}')
        ) TO '{cache.as_posix()}' (FORMAT parquet, COMPRESSION zstd)
    """)
    print(f"    terminé en {time.time() - t0:.0f} s")


# ---------------------------------------------------------------------------
# 4. Étape 2 — Résolution des marchés (markets.parquet)
# ---------------------------------------------------------------------------

def charger_resolutions(con, markets: Path) -> None:
    """Table `resolutions` : paiement final de token1 et token2 pour chaque marché résolu.

    Un marché est considéré résolu s'il est fermé (closed = 1) et que ses prix
    finaux valent exactement 0 et 1. Les marchés fermés à 0.5/0.5 ou 0.0005/0.9995
    sont traités comme non résolus (z_profit_cross manquant).
    """
    con.sql(f"""
        CREATE OR REPLACE TEMP TABLE resolutions AS
        WITH p AS (
            SELECT condition_id,
                   string_split(regexp_replace(outcome_prices, '[\\[\\]'' ]', '', 'g'), ',') AS px
            FROM read_parquet('{markets.as_posix()}')
            WHERE closed = 1
        )
        SELECT condition_id,
               TRY_CAST(px[1] AS DOUBLE) AS paiement_token1,
               TRY_CAST(px[2] AS DOUBLE) AS paiement_token2
        FROM p
        WHERE TRY_CAST(px[1] AS DOUBLE) IN (0, 1)
          AND TRY_CAST(px[2] AS DOUBLE) IN (0, 1)
          AND TRY_CAST(px[1] AS DOUBLE) + TRY_CAST(px[2] AS DOUBLE) = 1
    """)


# ---------------------------------------------------------------------------
# 5. Étape 3 — Agrégation par paire (wallet, marché)
# ---------------------------------------------------------------------------

def agreger_paires(con, fills: Path) -> None:
    """Table `paires` : une ligne par paire avec tout ce qu'il faut pour les signaux.

    La colonne `issue` dépend du MODELE (voir l'encadré en haut du fichier) :
      - "notre_choix" : issue = 'toutes'            -> paire = (wallet, marché)
      - "article"     : issue = 'token1' / 'token2' -> paire = (wallet, marché, token)
    Dans tout le reste du code, un « marché » est identifié par (condition_id, issue).

    - achat_usd   : USDC dépensés en achats = V_wallet (p.62)
    - vente_usd   : USDC reçus en ventes
    - achat_tardif_usd : achats dans les 48 h précédant le DERNIER trade du marché (p.63)
    - cash, net_token1, net_token2 : pour le profit à la résolution
    """
    fenetre_s = FENETRE_TARDIVE_H * 3600
    issue = "cote" if option("unite_par_token") else "'toutes'"
    con.sql(f"""
        CREATE OR REPLACE TEMP TABLE paires AS
        WITH f AS (
            SELECT *, {issue} AS issue
            FROM read_parquet('{fills.as_posix()}')
        ),
        f2 AS (
            SELECT *, max(ts) OVER (PARTITION BY condition_id, issue) AS dernier_trade_marche
            FROM f
        )
        SELECT
            wallet,
            condition_id,
            issue,
            sum(CASE WHEN direction = 'BUY'  THEN usd_amount ELSE 0 END) AS achat_usd,
            sum(CASE WHEN direction = 'SELL' THEN usd_amount ELSE 0 END) AS vente_usd,
            sum(CASE WHEN direction = 'BUY' AND ts >= dernier_trade_marche - {fenetre_s}
                     THEN usd_amount ELSE 0 END)                         AS achat_tardif_usd,
            sum(CASE WHEN direction = 'BUY' THEN -usd_amount ELSE usd_amount END) AS cash,
            sum(CASE WHEN cote = 'token1' THEN (CASE WHEN direction = 'BUY' THEN token_amount ELSE -token_amount END) ELSE 0 END) AS net_token1,
            sum(CASE WHEN cote = 'token2' THEN (CASE WHEN direction = 'BUY' THEN token_amount ELSE -token_amount END) ELSE 0 END) AS net_token2,
            count(*) AS nb_ordres
        FROM f2
        GROUP BY wallet, condition_id, issue
    """)


# ---------------------------------------------------------------------------
# 6. Étape 4 — Filtres de l'article (p.65-66)
# ---------------------------------------------------------------------------

def appliquer_filtres(con) -> None:
    """Table `paires_filtrees` : volume marché >= 10 000 $, >= 3 acheteurs, achat wallet >= 500 $."""
    con.sql(f"""
        CREATE OR REPLACE TEMP TABLE marches_retenus AS
        SELECT condition_id, issue,
               sum(achat_usd)                              AS volume_achat_marche,
               count(*) FILTER (WHERE achat_usd > 0)       AS nb_acheteurs
        FROM paires
        GROUP BY condition_id, issue
        HAVING sum(achat_usd) >= {VOLUME_MARCHE_MIN}
           AND count(*) FILTER (WHERE achat_usd > 0) >= {NB_ACHETEURS_MIN}
    """)
    con.sql(f"""
        CREATE OR REPLACE TEMP TABLE paires_filtrees AS
        SELECT p.*, m.volume_achat_marche, m.nb_acheteurs,
               p.cash + p.net_token1 * r.paiement_token1 + p.net_token2 * r.paiement_token2 AS profit,
               r.condition_id IS NOT NULL AS marche_resolu
        FROM paires p
        JOIN marches_retenus m USING (condition_id, issue)
        LEFT JOIN resolutions r USING (condition_id)
        WHERE p.achat_usd >= {ACHAT_WALLET_MIN}
    """)


# ---------------------------------------------------------------------------
# 7. Étape 5 — Les cinq signaux (p.62-63)
# ---------------------------------------------------------------------------

def calculer_signaux(con) -> None:
    """Table `signaux`.

    z_bet_cross    = (V_wallet - moyenne_marché) / écart-type_marché             (p.62)
    z_bet_within   = (V_wallet - moyenne_wallet) / écart-type_wallet, sur tous les
                     marchés du wallet ; 0 si le wallet n'a qu'un marché          (p.62-63, note 354)
    z_profit_cross = (profit - moyenne_marché) / écart-type_marché, marchés résolus (p.63)
    late_buy_fraction = achats des 48 dernières heures / achats totaux           (p.63)
    directional_score = achat / (achat + vente) : 1 = achat pur sans vente       (p.63)
    """
    if REFERENCE_Z == "paires_500":
        ref_cross = "paires_filtrees"
    else:  # tous les wallets acheteurs des marchés retenus
        ref_cross = """(SELECT p.*, p.cash + p.net_token1 * r.paiement_token1
                                       + p.net_token2 * r.paiement_token2 AS profit
                        FROM paires p JOIN marches_retenus USING (condition_id, issue)
                        LEFT JOIN resolutions r USING (condition_id)
                        WHERE p.achat_usd > 0)"""

    con.sql(f"""
        CREATE OR REPLACE TEMP TABLE signaux AS
        WITH stats_marche AS (
            SELECT condition_id, issue,
                   avg(achat_usd)         AS mu_bet,  stddev_samp(achat_usd) AS sd_bet,
                   avg(profit)            AS mu_profit, stddev_samp(profit)  AS sd_profit
            FROM {ref_cross}
            GROUP BY condition_id, issue
        ),
        stats_wallet AS (
            SELECT wallet, count(*) AS nb_marches_wallet,
                   avg(achat_usd) AS mu_w, stddev_samp(achat_usd) AS sd_w
            FROM paires_filtrees
            GROUP BY wallet
        )
        SELECT
            p.wallet, p.condition_id, p.issue,
            p.achat_usd, p.vente_usd, p.profit, p.marche_resolu, p.nb_ordres,
            p.volume_achat_marche, p.nb_acheteurs, w.nb_marches_wallet,
            (p.achat_usd - s.mu_bet) / nullif(s.sd_bet, 0)                AS z_bet_cross,
            CASE WHEN w.nb_marches_wallet < 2 THEN 0.0
                 ELSE coalesce((p.achat_usd - w.mu_w) / nullif(w.sd_w, 0), 0.0)
            END                                                           AS z_bet_within,
            (p.profit - s.mu_profit) / nullif(s.sd_profit, 0)             AS z_profit_cross,
            p.achat_tardif_usd / p.achat_usd                              AS late_buy_fraction,
            p.achat_usd / (p.achat_usd + p.vente_usd)                     AS directional_score
        FROM paires_filtrees p
        JOIN stats_marche s USING (condition_id, issue)
        JOIN stats_wallet w USING (wallet)
    """)


# ---------------------------------------------------------------------------
# 8. Étape 6 — Filtre z > 2 et score composite (p.63-64, notes 355-356)
# ---------------------------------------------------------------------------

def score_composite(con):
    """S = 25 z_bet_cross + 20 z_bet_within + 30 z_profit_cross + 15 late + 10 dir.

    La note 355 écrit « w4 x (late_buy_fraction x 100) + w5 x (directional_score x 100) »
    avec w4 = 15 et w5 = 10. Prise au pied de la lettre, une paire avec dir = 1
    gagnerait 1 000 points, incompatible avec la distribution publiée (médiane 105,3,
    99e centile 368,5, min 40,0 ; p.66). La lecture cohérente est que les poids de
    ces deux termes s'appliquent en pourcentage (0,15 x late x 100 = 15 x late).
    z_profit_cross manquant (marché non résolu) compte pour 0 dans le score.
    En MODELE "article", les trois z-scores négatifs sont ramenés à 0 (voir l'encadré).
    """
    k = 1 if ECHELLE_FRACTIONS == "coherente" else 100
    w = POIDS
    z = (lambda c: f"greatest({c}, 0)") if option("ecreter_z_negatifs") else (lambda c: c)
    return con.sql(f"""
        SELECT *,
              {w['z_bet_cross']}       * {z('z_bet_cross')}
            + {w['z_bet_within']}      * {z('z_bet_within')}
            + {w['z_profit_cross']}    * {z('coalesce(z_profit_cross, 0)')}
            + {w['late_buy_fraction']} * late_buy_fraction * {k}
            + {w['directional_score']} * directional_score * {k}  AS score
        FROM signaux
        WHERE z_bet_cross > {SEUIL_Z} OR z_bet_within > {SEUIL_Z}
        ORDER BY score DESC
    """)


# ---------------------------------------------------------------------------
# 9. Résumé comparable à l'article (p.62-67)
# ---------------------------------------------------------------------------

def afficher_resume(con, resultat: Path, markets: Path = MARKETS_LOCAL) -> None:
    r = f"read_parquet('{resultat.as_posix()}')"
    print(f"\n=== Résumé, modèle « {MODELE} » (valeurs de l'article entre crochets, p.62-67) ===")
    print(con.sql(f"""
        SELECT count(*)                         AS nb_paires,       -- [210 718]
               count(DISTINCT (condition_id, issue)) AS nb_marches, -- [93 050]
               count(DISTINCT wallet)           AS nb_wallets,      -- [49 775]
               avg(marche_resolu::INT)          AS part_resolus,    -- [0.938]
               round(avg(z_bet_cross), 2)       AS moy_z_cross,     -- [2.29]
               round(stddev(z_bet_cross), 2)    AS sd_z_cross,      -- [2.33]
               round(max(z_bet_cross), 1)       AS max_z_cross,     -- [142.7]
               round(min(score), 1)             AS score_min,       -- [40.0]
               round(median(score), 1)          AS score_median,    -- [105.3]
               round(avg(score), 1)             AS score_moy,       -- [120.3]
               round(quantile_cont(score, 0.99), 1) AS score_p99,   -- [368.5]
               round(max(score), 1)             AS score_max        -- [3987.4]
        FROM {r}
    """).df().T.to_string(header=False))
    print("\nTop 20 :")
    print(con.sql(f"""
        SELECT left(wallet, 12) AS wallet, left(m.question, 45) AS marche,
               CASE issue WHEN 'token1' THEN m.answer1 WHEN 'token2' THEN m.answer2
                          ELSE 'toutes' END AS issue,
               round(achat_usd) AS achat, round(z_bet_cross, 1) AS z_cross,
               round(profit) AS profit, round(score, 1) AS score
        FROM {r} s LEFT JOIN read_parquet('{markets.as_posix()}') m USING (condition_id)
        ORDER BY score DESC LIMIT 20
    """).df().to_string(index=False))


# ---------------------------------------------------------------------------
# 10. Programme principal
# ---------------------------------------------------------------------------

def executer_pipeline(con, users: str, markets: Path, sortie: Path) -> Path:
    """Enchaîne les 6 étapes et écrit les paires suspectes dans `sortie`. Renvoie le chemin du résultat.

    Les tables intermédiaires (paires, paires_filtrees, signaux…) restent disponibles
    dans `con`, ce qui permet de les inspecter (et de les tester).
    """
    cache_fills = sortie / "mo_fills_agreges.parquet"  # commun aux deux modèles
    resultat = sortie / f"mo_paires_suspectes_{MODELE}.parquet"  # un fichier par modèle
    print(f"Modèle : « {MODELE} » {MODELES[MODELE]}")
    source = Path(users).as_posix() if Path(users).exists() else users  # chemin local ou URL
    extraire_fills_agreges(con, source, cache_fills)
    print("[2] Résolutions des marchés"); charger_resolutions(con, markets)
    print("[3] Agrégation par paire (wallet, marché)"); agreger_paires(con, cache_fills)
    print("[4] Filtres volume / acheteurs / 500 $"); appliquer_filtres(con)
    print("[5] Calcul des 5 signaux"); calculer_signaux(con)
    print("[6] Filtre z > 2 et score composite")
    score_composite(con).write_parquet(resultat.as_posix())
    print(f"    -> {resultat}")
    return resultat


def main() -> None:
    global MODELE  # permet à --modele de modifier la variable du haut du fichier
    parser = argparse.ArgumentParser(description="Screening Mitts & Ofir (2026)")
    parser.add_argument("--users", default=str(USERS_LOCAL) if USERS_LOCAL.exists() else URL_USERS,
                        help="chemin local ou URL de users.parquet")
    parser.add_argument("--markets", default=str(MARKETS_LOCAL))
    parser.add_argument("--sortie", default=str(DOSSIER_SORTIE), help="dossier des résultats")
    parser.add_argument("--modele", choices=list(MODELES), default=MODELE,
                        help="modèle à utiliser (par défaut : la valeur de MODELE en haut du fichier)")
    args = parser.parse_args()
    MODELE = args.modele  # remplace la valeur de l'encadré pour cette exécution

    sortie = Path(args.sortie)
    con = connecter(sortie / "duckdb_tmp")
    resultat = executer_pipeline(con, args.users, Path(args.markets), sortie)
    afficher_resume(con, resultat, Path(args.markets))


if __name__ == "__main__":
    main()
