"""Hook PreToolUse : refuse les écritures hors de la zone d'un agent.

Usage : uv run python .claude/hooks/proprietaire.py --zone "<motif>" [--zone "<motif>" ...] [--debug <fichier>]
Entrée : JSON de Claude Code sur stdin. Sortie 0 = autorisé ; 2 = bloqué (message sur stderr).
Limite : ne couvre pas les écritures faites par Bash.
"""
import argparse
import json
import re
import sys
from pathlib import Path, PureWindowsPath

OUTILS_ECRITURE = {"Write", "Edit", "MultiEdit", "NotebookEdit"}
RACINE = Path(__file__).resolve().parents[2]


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
    import os
    p = Path(os.path.normpath(p))
    try:
        return p.relative_to(racine).as_posix()
    except ValueError:
        return None


def est_autorise(chemin: str, zones: list[str], racine: Path = RACINE) -> bool:
    rel = chemin_relatif(chemin, racine)
    if rel is None:
        return False
    return any(motif_vers_regex(z).match(rel) for z in zones)


def chemin_de_l_entree(donnees: dict) -> str | None:
    if donnees.get("tool_name") not in OUTILS_ECRITURE:
        return None
    entree = donnees.get("tool_input") or {}
    return entree.get("file_path") or entree.get("notebook_path")


def main(argv=None, stdin=None) -> int:
    parseur = argparse.ArgumentParser()
    parseur.add_argument("--zone", action="append", required=True)
    parseur.add_argument("--debug", help="recopie l'entrée JSON brute dans ce fichier")
    args = parseur.parse_args(argv)
    brut = (stdin or sys.stdin).read()
    if args.debug:
        with open(args.debug, "a", encoding="utf-8") as f:
            f.write(brut.strip() + "\n")
    donnees = json.loads(brut)
    chemin = chemin_de_l_entree(donnees)
    if chemin is None:  # outil non concerné (Read, Bash...)
        return 0
    if est_autorise(chemin, args.zone):
        return 0
    print(f"Écriture refusée : {chemin} est hors de ta zone ({', '.join(args.zone)}). "
          "Voir docs/proprietaires.md", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
