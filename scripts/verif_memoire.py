"""Contrôle automatique de la mémoire du projet (niveaux 1 à 3).

Usage : uv run python scripts/verif_memoire.py   (code de sortie 1 s'il y a des problèmes)
"""
import difflib
import re
import sys
import tomllib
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
            if pos_a.startswith(FICHES_GABARIT) and pos_b.startswith(FICHES_GABARIT):
                continue  # les fiches de rôle partagent volontairement un même gabarit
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


FICHES_GABARIT = (".claude/agents/",)
MODELES = {"haiku", "sonnet", "opus"}
OUTILS_D_ECRITURE = {"Write", "Edit", "Bash"}


def lire_fiche(texte: str) -> dict:
    """Frontmatter d'une fiche : name, model, tools et commandes de hook par événement."""
    corps = texte.split("---")
    en_tete = corps[1] if texte.startswith("---") and len(corps) > 2 else ""
    fiche = {"name": None, "model": None, "tools": [], "hooks": {"PreToolUse": [], "Stop": []}}
    evenement = None
    for ligne in en_tete.splitlines():
        if m := re.match(r"(name|model|tools):\s*(.*)$", ligne):
            valeur = m.group(2).strip()
            fiche[m.group(1)] = [o.strip() for o in valeur.split(",") if o.strip()] if m.group(1) == "tools" else valeur
        elif m := re.match(r"  (PreToolUse|Stop|SubagentStop):", ligne):
            evenement = "Stop" if m.group(1) == "SubagentStop" else m.group(1)
        elif m := re.match(r"\s+command:\s*(.*)$", ligne):
            if evenement:
                fiche["hooks"][evenement].append(m.group(1).strip().strip("'\""))
    return fiche


def verif_fiches(racine: Path = RACINE) -> list[str]:
    """Fiches de rôle : modèle valide ; si elles écrivent, rôle dans zones.toml et deux hooks avec le bon --role ;
    chaque rôle de zones.toml a sa fiche."""
    problemes = []
    zones = tomllib.loads((racine / ".claude" / "zones.toml").read_text(encoding="utf-8"))
    roles = set(zones.get("roles", {}))
    sans_commit = {r for r, c in zones.get("roles", {}).items() if c.get("commit", True) is False}
    for r, c in zones.get("roles", {}).items():
        if not isinstance(c.get("commit", True), bool):
            problemes.append(f"zones.toml : commit du rôle « {r} » doit être true ou false")
    avec_fiche = set()
    for p in sorted((racine / ".claude" / "agents").glob("*.md")):
        fiche = lire_fiche(p.read_text(encoding="utf-8"))
        nom = p.name
        if fiche["model"] not in MODELES:
            problemes.append(f"{nom} : model « {fiche['model']} » hors {sorted(MODELES)}")
        if not OUTILS_D_ECRITURE & set(fiche["tools"]):
            continue
        role = fiche["name"]
        avec_fiche.add(role)
        if role != p.stem:
            problemes.append(f"{nom} : name « {role} » différent du nom du fichier")
        if role not in roles:
            problemes.append(f"{nom} : rôle « {role} » absent de .claude/zones.toml")
        sans_bash = "Bash" not in fiche["tools"]
        if sans_bash and role in roles and role not in sans_commit:
            problemes.append(f"{nom} : écrit sans Bash mais pas de commit = false dans zones.toml")
        if not sans_bash and role in sans_commit:
            problemes.append(f"{nom} : commit = false dans zones.toml mais la fiche a Bash")
        for evenement, script in (("PreToolUse", "proprietaire.py"), ("Stop", "fin_de_session.py")):
            if not any(script in c and c.rstrip().endswith(f"--role {role}") for c in fiche["hooks"][evenement]):
                problemes.append(f"{nom} : hook {evenement} ({script} --role {role}) absent")
    for role in sorted(roles - avec_fiche):
        problemes.append(f"zones.toml : rôle « {role} » sans fiche dans .claude/agents/")
    return problemes


CLES_CONTRAT = ("version", "statut", "producteur", "dossier", "cle", "colonnes")
TYPES_CONTRAT = {"string", "int64", "float64", "bool"}


def _contrats(racine: Path) -> dict:
    return tomllib.loads((racine / "docs" / "contrats.toml").read_text(encoding="utf-8")).get("contrats", {})


def _dans_zone(chemin: str, zones: list[str]) -> bool:
    """Vrai si `chemin` est sous un motif « dossier/** » de la liste."""
    return any(z.endswith("/**") and (chemin + "/").startswith(z[:-2]) for z in zones)


def verif_contrats(racine: Path = RACINE) -> list[str]:
    """docs/contrats.toml : champs, types, clés ; un contrat fixe a pour producteur un rôle dont la zone couvre son dossier."""
    try:
        contrats = _contrats(racine)
    except (OSError, tomllib.TOMLDecodeError) as e:
        return [f"docs/contrats.toml illisible : {e}"]
    roles = tomllib.loads((racine / ".claude" / "zones.toml").read_text(encoding="utf-8")).get("roles", {})
    problemes = []
    for nom, c in contrats.items():
        manque = [k for k in CLES_CONTRAT if k not in c]
        if manque:
            problemes.append(f"contrat {nom} : champs manquants {manque}")
            continue
        for col, spec in c["colonnes"].items():
            if spec.get("type") not in TYPES_CONTRAT:
                problemes.append(f"contrat {nom} : colonne {col} de type « {spec.get('type')} » hors {sorted(TYPES_CONTRAT)}")
        for col in c["cle"]:
            if col not in c["colonnes"]:
                problemes.append(f"contrat {nom} : colonne de clé « {col} » absente des colonnes")
        if c["statut"] not in ("fixe", "esquisse"):
            problemes.append(f"contrat {nom} : statut « {c['statut']} » (attendu fixe ou esquisse)")
        if c["statut"] == "fixe":
            role = c["producteur"]
            if role not in roles:
                problemes.append(f"contrat {nom} : producteur « {role} » absent de .claude/zones.toml")
            elif not _dans_zone(f"data/processed/{c['dossier']}", roles[role].get("zones", [])):
                problemes.append(f"contrat {nom} : data/processed/{c['dossier']}/ hors de la zone de {role}")
    return problemes


def verif_schemas_dupliques(racine: Path = RACINE) -> list[str]:
    """Aucun fichier de src/ (hors contrats.py) ne déclare « "colonne": "type" » pour une colonne d'un contrat."""
    try:
        contrats = _contrats(racine)
    except (OSError, tomllib.TOMLDecodeError):
        return []  # déjà signalé par verif_contrats
    colonnes = {col for c in contrats.values() for col in c.get("colonnes", {})}
    if not colonnes:
        return []
    motif = re.compile(r"""["'](%s)["']\s*:\s*["'](string|int64|float64|bool)["']""" % "|".join(map(re.escape, colonnes)))
    problemes = []
    for p in sorted((racine / "src").rglob("*.py")):
        if p.name == "contrats.py":
            continue
        for n, ligne in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if m := motif.search(ligne):
                problemes.append(f"{rel(p) if p.is_relative_to(RACINE) else p.name}:{n} déclare un schéma de contrat ({m.group(1)}) : lire docs/contrats.toml")
    return problemes


CONTROLES = {
    "Chemins": verif_chemins,
    "Obsolescence": verif_obsolescence,
    "Quasi-copies": verif_quasi_copies,
    "Missions": verif_missions,
    "Fiches de rôle": verif_fiches,
    "Contrats": verif_contrats,
    "Schémas dupliqués": verif_schemas_dupliques,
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
