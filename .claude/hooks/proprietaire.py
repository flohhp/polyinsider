"""Hook PreToolUse : refuse les écritures hors de la zone d'un agent.

Usage : uv run --no-project python .claude/hooks/proprietaire.py --role <nom>
        (ou --zone "<motif>" [--zone ...] pour les tests ; les deux se cumulent)
Zones d'un rôle : `commun` + `roles.<nom>.zones` de `.claude/zones.toml`.
Entrée : JSON de Claude Code sur stdin (UTF-8). Sortie 0 = autorisé ; 2 = bloqué (message sur stderr).
Limite : ne couvre pas les écritures faites par Bash (rattrapées par fin_de_session.py).
"""
import argparse
import json
import os
import re
import sys
import tomllib
from pathlib import Path, PureWindowsPath

OUTILS_ECRITURE = {"Write", "Edit", "MultiEdit", "NotebookEdit"}
RACINE = Path(__file__).resolve().parents[2]
FICHIER_ZONES = RACINE / ".claude" / "zones.toml"


def motif_vers_regex(motif: str) -> re.Pattern:
    """Style glob : `**` traverse les dossiers, `*` et `?` restent dans un dossier."""
    motif = motif.replace("\\", "/")
    sortie, i = "", 0
    while i < len(motif):
        if motif.startswith("**/", i):
            sortie += "(?:.*/)?"
            i += 3
        elif motif.startswith("**", i):
            sortie += ".*"
            i += 2
        elif motif[i] == "*":
            sortie += "[^/]*"
            i += 1
        elif motif[i] == "?":
            sortie += "[^/]"
            i += 1
        else:
            sortie += re.escape(motif[i])
            i += 1
    return re.compile(sortie + r"\Z", re.IGNORECASE)  # Windows : casse ignorée


def chemin_relatif(chemin: str, racine: Path = RACINE) -> str | None:
    """Chemin relatif à la racine, en `/`, ou None s'il sort de la racine."""
    brut = chemin.replace("\\", "/")
    p = Path(chemin) if PureWindowsPath(chemin).is_absolute() or brut.startswith("/") else racine / brut
    # normpath résout les `..` sans toucher au disque
    p = Path(os.path.normpath(p))
    try:
        # realpath suit les liens symboliques et jonctions NTFS (un lien vers l'extérieur sort de la racine)
        return Path(os.path.realpath(p)).relative_to(os.path.realpath(racine)).as_posix()
    except ValueError:
        return None


def est_autorise(chemin: str, zones: list[str], racine: Path = RACINE) -> bool:
    rel = chemin_relatif(chemin, racine)
    if rel is None:
        return False
    return any(motif_vers_regex(z).match(rel) for z in zones)


def charger_zones(role: str, fichier: Path = FICHIER_ZONES) -> list[str]:
    """Zones d'un rôle (commun + propres). ValueError si le rôle n'existe pas."""
    with open(fichier, "rb") as f:
        config = tomllib.load(f)
    roles = config.get("roles", {})
    if role not in roles:
        raise ValueError(f"rôle inconnu : {role} (rôles connus : {', '.join(sorted(roles))})")
    return list(config.get("commun", [])) + list(roles[role].get("zones", []))


def role_peut_commiter(role: str, fichier: Path = FICHIER_ZONES) -> bool:
    """False si `commit = false` pour ce rôle dans zones.toml (rôle sans Bash : le coordinateur commite)."""
    with open(fichier, "rb") as f:
        config = tomllib.load(f)
    valeur = config.get("roles", {}).get(role, {}).get("commit", True)
    if not isinstance(valeur, bool):
        raise ValueError(f"zones.toml : commit doit être true ou false pour le rôle {role} (reçu : {valeur!r})")
    return valeur


def chemin_de_l_entree(donnees: dict) -> str | None:
    """Chemin visé par l'outil d'écriture, None si l'outil n'écrit pas.
    Lève ValueError si un outil d'écriture n'a aucune clé de chemin connue (refus par prudence)."""
    if donnees.get("tool_name") not in OUTILS_ECRITURE:
        return None
    entree = donnees.get("tool_input") or {}
    # Write/Edit/MultiEdit : file_path ; NotebookEdit : notebook_path (clés non documentées pour ces deux derniers)
    chemin = entree.get("file_path") or entree.get("notebook_path") or entree.get("path")
    if not chemin:
        raise ValueError(f"chemin introuvable dans tool_input ({', '.join(entree) or 'vide'})")
    return chemin


def lire_entree(stdin) -> str:
    """Lit l'entrée en UTF-8 (sous Windows, sys.stdin est en cp1252 par défaut)."""
    tampon = getattr(stdin, "buffer", None)
    return tampon.read().decode("utf-8") if tampon else stdin.read()


def main(argv=None, stdin=None, fichier_zones: Path = FICHIER_ZONES) -> int:
    """Toute erreur inattendue refuse l'écriture (code 2) : un code 1 laisserait passer l'écriture."""
    try:
        return _main(argv, stdin, fichier_zones)
    except SystemExit as e:  # argparse
        return 2 if e.code else 0
    except Exception as e:  # noqa: BLE001
        print(f"Hook de zone : erreur inattendue ({type(e).__name__}: {e}). Écriture refusée par prudence.",
              file=sys.stderr)
        return 2


def _main(argv, stdin, fichier_zones: Path) -> int:
    parseur = argparse.ArgumentParser()
    parseur.add_argument("--role")
    parseur.add_argument("--zone", action="append", default=[])
    args = parseur.parse_args(argv)
    zones = list(args.zone)
    if args.role:
        try:
            zones += charger_zones(args.role, fichier_zones)
        except (ValueError, OSError, tomllib.TOMLDecodeError) as e:
            print(f"Hook de zone : {e}. Voir .claude/zones.toml", file=sys.stderr)
            return 2
    if not zones:
        print("Hook de zone : ni --role ni --zone donné.", file=sys.stderr)
        return 2
    donnees = json.loads(lire_entree(stdin or sys.stdin))
    try:
        chemin = chemin_de_l_entree(donnees)
    except ValueError as e:
        print(f"Écriture refusée : {e}.", file=sys.stderr)
        return 2
    if chemin is None:  # outil non concerné (Read, Bash...)
        return 0
    if est_autorise(chemin, zones):
        return 0
    print(f"Écriture refusée : {chemin} est hors de ta zone ({', '.join(zones)}). "
          "Voir .claude/zones.toml et docs/proprietaires.md", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.stderr.reconfigure(encoding="utf-8")  # Windows : stderr en cp1252 par défaut
    sys.exit(main())
