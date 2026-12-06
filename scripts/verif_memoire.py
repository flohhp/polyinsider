"""Contrôle automatique de la mémoire du projet (niveaux 1 à 3).

Usage : uv run python scripts/verif_memoire.py   (code de sortie 1 s'il y a des problèmes)
"""
import difflib
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
EXCEPTIONS = Path(__file__).resolve().parent / "verif_memoire_exceptions.txt"

PERIMETRE = [
    "CLAUDE.md",
    ".claude/rules/*.md",
    ".claude/skills/*/SKILL.md",
    ".claude/agents/*.md",
    "ROADMAP.md",
    "docs/*.md",
    "boites/*.md",
    "missions/*/suivi.md",
]
PREFIXES_IGNORES = ("/", "mission/", "http", "data/", "reports/")
MOTS_OBSOLETES = ("~~", "obsolète", "ancienne version")
SEUIL_LONGUEUR = 60
SEUIL_RATIO = 0.85


def fichiers() -> list[Path]:
    trouves: set[Path] = set()
    for motif in PERIMETRE:
        trouves.update(p for p in RACINE.glob(motif) if p.is_file())
    return sorted(trouves)


def rel(p: Path) -> str:
    return p.relative_to(RACINE).as_posix()


def lignes(p: Path) -> list[str]:
    return p.read_text(encoding="utf-8").splitlines()


def _chemin_a_verifier(c: str) -> bool:
    """Vrai si le texte entre accents graves est un chemin du dépôt à contrôler."""
    if "<" in c or "*" in c or c.startswith(PREFIXES_IGNORES):
        return False
    if "/" in c:
        return (RACINE / c.split("/")[0]).exists()
    return (RACINE / c).is_file()


def verif_chemins() -> list[str]:
    problemes = []
    for p in fichiers():
        for n, ligne in enumerate(lignes(p), 1):
            for extrait in re.findall(r"`([^`]+)`", ligne):
                c = extrait.strip()
                if not _chemin_a_verifier(c):
                    continue
                if re.search(re.escape(extrait) + r"`[^`]*\(à créer\)", ligne):
                    continue
                cible = c.split("#")[0].rstrip("/")
                if cible and not (RACINE / cible).exists():
                    problemes.append(f"{rel(p)}:{n} chemin introuvable : {c}")
    return problemes


def _exceptions_obsolescence() -> set[str]:
    if not EXCEPTIONS.exists():
        return set()
    sortie = set()
    for ligne in EXCEPTIONS.read_text(encoding="utf-8").splitlines():
        utile = ligne.split("#")[0].strip()
        if utile and "|" not in utile:
            sortie.add(utile)
    return sortie


def verif_obsolescence() -> list[str]:
    exceptions = _exceptions_obsolescence()
    problemes = []
    for p in fichiers():
        for n, ligne in enumerate(lignes(p), 1):
            if f"{rel(p)}:{n}" in exceptions:
                continue
            bas = ligne.lower()
            for mot in MOTS_OBSOLETES:
                if mot in bas:
                    problemes.append(f"{rel(p)}:{n} contient « {mot} »")
                    break
    return problemes


def _exceptions() -> set[frozenset[str]]:
    paires = set()
    if not EXCEPTIONS.exists():
        return paires
    for ligne in EXCEPTIONS.read_text(encoding="utf-8").splitlines():
        ligne = ligne.split("#")[0].strip()
        if "|" in ligne:
            a, b = (s.strip() for s in ligne.split("|", 1))
            paires.add(frozenset((a, b)))
    return paires


def _unites() -> list[tuple[str, str]]:
    """Lignes et phrases (>= 60 caractères) avec leur position `fichier:ligne`."""
    unites = []
    for p in fichiers():
        for n, ligne in enumerate(lignes(p), 1):
            texte = ligne.strip()
            morceaux = [texte] + re.split(r"(?<=[.;!?])\s+", texte)
            vus = set()
            for m in morceaux:
                m = m.strip()
                if len(m) >= SEUIL_LONGUEUR and m not in vus:
                    vus.add(m)
                    unites.append((f"{rel(p)}:{n}", m))
    return unites


def verif_quasi_copies() -> list[str]:
    exceptions = _exceptions()
    unites = _unites()
    vues, problemes = set(), []
    for i, (pos_a, a) in enumerate(unites):
        for pos_b, b in unites[i + 1:]:
            if pos_a.rsplit(":", 1)[0] == pos_b.rsplit(":", 1)[0]:
                continue
            paire = frozenset((pos_a, pos_b))
            if paire in vues or paire in exceptions:
                continue
            sm = difflib.SequenceMatcher(None, a, b)
            if sm.real_quick_ratio() < SEUIL_RATIO or sm.quick_ratio() < SEUIL_RATIO:
                continue
            ratio = sm.ratio()
            if ratio >= SEUIL_RATIO:
                vues.add(paire)
                problemes.append(f"{pos_a} ~ {pos_b} (ratio {ratio:.2f}) : {a[:70]}")
    return problemes


def verif_missions() -> list[str]:
    statuts = {}
    en_section = False
    for ligne in lignes(RACINE / "ROADMAP.md"):
        if ligne.startswith("## "):
            en_section = ligne.startswith("## 2.")
        elif en_section and ligne.startswith("|"):
            cases = [c.strip() for c in ligne.strip().strip("|").split("|")]
            if len(cases) >= 3:
                statuts[cases[0]] = cases[2]
    problemes = []
    dossier = RACINE / "missions"
    for d in sorted(p for p in dossier.iterdir() if p.is_dir()):
        statut = statuts.get(d.name)
        if statut is None:
            problemes.append(f"missions/{d.name} : absente du tableau de ROADMAP.md (section 2)")
        elif statut in ("Fait", "Fait ✔"):
            problemes.append(f"missions/{d.name} : statut « {statut} », à archiver dans journal/missions/")
    return problemes


CONTROLES = {
    "Chemins": verif_chemins,
    "Obsolescence": verif_obsolescence,
    "Quasi-copies": verif_quasi_copies,
    "Missions": verif_missions,
}


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    total = 0
    for nom, fonction in CONTROLES.items():
        problemes = fonction()
        total += len(problemes)
        print(f"## {nom} : {len(problemes)} problème(s)")
        for pb in problemes:
            print(f"- {pb}")
    print(f"\nTotal : {total} problème(s)")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
