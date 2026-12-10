"""Hook Stop (devenu SubagentStop dans une fiche d'agent) : contrôle Git avant la fin d'une session.

Usage : uv run --no-project python .claude/hooks/fin_de_session.py --role <nom>
Entrée : JSON de Claude Code sur stdin (UTF-8), dont `stop_hook_active`.
Sortie 0 = l'agent peut finir ; 2 = il continue, avec le message de stderr comme consigne.
Logique (fonctions pures, testées avec une sortie de `git status --porcelain` passée en argument) :
1. stop_hook_active -> 0 (évite la boucle infinie) ;
1bis. rôle `commit = false` (sans Bash) : jamais de blocage ; ligne « fichiers à commiter pour <rôle> » dans la boîte
      pour sa zone, et ligne de l'étape 4 pour le reste ;
2. sur main avec des fichiers modifiés dans la zone -> 2 ;
3. fichiers modifiés ou nouveaux dans la zone, non commités -> 2 ;
4. fichiers hors zone -> pas de blocage ;
   aux cas 2 à 4, lignes [OUVERT] dans boites/coordinateur.md (« fichiers non commités de <rôle> », « hors de ma zone ») ;
5. sinon 0.
`boites/*.md` est ignoré par les cas 2 à 4 : ces fichiers sont en ajout seul, écrits par tous, commités par le coordinateur.
"""
import argparse
import importlib.util
import json
import subprocess
import sys
from datetime import date
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
BOITE = RACINE / "boites" / "coordinateur.md"

_spec = importlib.util.spec_from_file_location("proprietaire", Path(__file__).with_name("proprietaire.py"))
proprietaire = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(proprietaire)


def fichiers_modifies(porcelain: str) -> list[str]:
    """Chemins listés par `git status --porcelain=v1 -z -uall` (champs séparés par \0, sans guillemets).
    Un renommage ou une copie (R, C) donne deux chemins : le nouveau, puis l'ancien ; on garde les deux."""
    champs = porcelain.split(chr(0))
    chemins, i = [], 0
    while i < len(champs):
        champ = champs[i]
        i += 1
        if len(champ) < 4:
            continue
        chemins.append(champ[3:])
        if champ[0] in "RC" or champ[1] in "RC":
            if i < len(champs) and champs[i]:
                chemins.append(champs[i])
            i += 1
    return chemins


def est_boite(chemin: str) -> bool:
    return proprietaire.motif_vers_regex("boites/*.md").match(chemin) is not None


def separer(fichiers: list[str], zones: list[str]) -> tuple[list[str], list[str]]:
    """(dans la zone, hors zone), sans les fichiers de `boites/`."""
    dans, hors = [], []
    for f in fichiers:
        if est_boite(f):
            continue
        (dans if proprietaire.est_autorise(f, zones) else hors).append(f)
    return dans, hors


def ligne_ouverte(role: str, hors: list[str], jour: str) -> str:
    return (f"{jour} — de {role} — fichiers modifiés hors de ma zone (non commités, "
            f"peut-être écrits par Bash ou par un autre agent) : {', '.join(hors)} — [OUVERT]")


def ligne_a_commiter(role: str, dans: list[str], jour: str, branche: str = "") -> str:
    note = " (branche main !)" if branche == "main" else ""
    return (f"{jour} — de {role} — fichiers à commiter pour {role}{note} (peut inclure des fichiers d'un autre agent) : "
            f"{', '.join(dans)} — [OUVERT]")


def ligne_non_commites(role: str, dans: list[str], jour: str, branche: str = "") -> str:
    note = " (branche main !)" if branche == "main" else ""
    return (f"{jour} — de {role} — fichiers non commités de {role}{note} (peut inclure des fichiers d'un autre agent) : "
            f"{', '.join(dans)} — [OUVERT]")


def decider(stop_hook_active: bool, branche: str, porcelain: str, zones: list[str], role: str,
            jour: str = "", peut_commiter: bool = True) -> tuple[int, str, str | None]:
    """Renvoie (code de sortie, message pour stderr, lignes à ajouter dans la boîte du coordinateur,
    séparées par un saut de ligne). Rôle sans Bash (peut_commiter=False) : jamais de blocage, le coordinateur commite."""
    if stop_hook_active:
        return 0, "", None
    dans, hors = separer(fichiers_modifies(porcelain), zones)
    if not peut_commiter:
        lignes = ([ligne_a_commiter(role, dans, jour, branche)] if dans else []) + ([ligne_ouverte(role, hors, jour)] if hors else [])
        return 0, "", chr(10).join(lignes) or None
    lignes = ([ligne_non_commites(role, dans, jour, branche)] if dans else []) + ([ligne_ouverte(role, hors, jour)] if hors else [])
    signalement = chr(10).join(lignes) or None  # la boîte reçoit aussi les blocages : l'agent peut ne pas obéir
    if dans and branche == "main":
        return 2, ("Tu as travaillé sur main : arrête-toi et rends compte au coordinateur. "
                   f"Fichiers de ta zone modifiés : {', '.join(dans)}"), signalement
    if dans:
        return 2, ("Fichiers de ta zone modifiés ou nouveaux et non commités : "
                   f"{', '.join(dans)}. Suis la skill fin-de-session. Si certains fichiers ne sont pas à toi "
                   "(autre agent, coordinateur), ne les commite pas."), signalement
    return 0, "", signalement


def ajouter_a_la_boite(ligne: str, boite: Path | None = None) -> bool:
    """Ajout seul ; ne répète pas une ligne identique déjà [OUVERT] (hors date). Renvoie True si ajoutée."""
    boite = boite or BOITE
    corps = ligne.split(" — ", 1)[1]
    if boite.exists():
        existant = boite.read_text(encoding="utf-8")
        if any(l.split(" — ", 1)[-1] == corps for l in existant.splitlines()):
            return False
        prefixe = "" if existant.endswith("\n") or not existant else "\n"
    else:
        boite.write_text("# Boîte du coordinateur\n> Règles et format : `boites/README.md`.\n", encoding="utf-8")
        prefixe = ""
    with open(boite, "a", encoding="utf-8", newline="\n") as f:
        f.write(prefixe + ligne + "\n")
    return True


def git(*args: str) -> str:
    sortie = subprocess.run(["git", "-c", "core.quotepath=false", *args], cwd=RACINE,
                            capture_output=True, text=True, encoding="utf-8", check=True)
    return sortie.stdout


def main(argv=None, stdin=None) -> int:
    parseur = argparse.ArgumentParser()
    parseur.add_argument("--role", required=True)
    args = parseur.parse_args(argv)
    flux = stdin or sys.stdin
    tampon = getattr(flux, "buffer", None)
    brut = tampon.read().decode("utf-8") if tampon else flux.read()
    try:
        actif = bool(json.loads(brut).get("stop_hook_active"))
    except (json.JSONDecodeError, AttributeError):
        actif = False
    try:
        zones = proprietaire.charger_zones(args.role)
        peut_commiter = proprietaire.role_peut_commiter(args.role)
        branche = git("branch", "--show-current").strip()
        porcelain = git("status", "--porcelain=v1", "-z", "-uall")
    except (ValueError, OSError, subprocess.CalledProcessError) as e:
        print(f"Hook de fin de session : {e}", file=sys.stderr)
        return 0  # ne pas piéger l'agent si le contrôle lui-même échoue
    code, message, lignes = decider(actif, branche, porcelain, zones, args.role, date.today().isoformat(),
                                    peut_commiter)
    try:
        for ligne in (lignes or "").splitlines():
            ajouter_a_la_boite(ligne)
    except OSError as e:
        print(f"Hook de fin de session : boîte illisible ({e})", file=sys.stderr)
    if message:
        print(message, file=sys.stderr)
    return code


if __name__ == "__main__":
    sys.stderr.reconfigure(encoding="utf-8")  # Windows : stderr en cp1252 par défaut
    sys.exit(main())
