import importlib.util
import io
import json
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("proprietaire", RACINE / ".claude/hooks/proprietaire.py")
hook = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hook)

ZONE = ["missions/M0.1/test-zone/**"]


def lance(outil, chemin, zones=ZONE, cle="file_path", role=None):
    entree = json.dumps({"tool_name": outil, "tool_input": {cle: chemin}})
    argv = [a for z in zones for a in ("--zone", z)]
    if role:
        argv += ["--role", role]
    return hook.main(argv, io.StringIO(entree))


def test_dans_la_zone():
    assert lance("Write", "missions/M0.1/test-zone/a.md") == 0
    assert lance("Edit", "missions/M0.1/test-zone/sous/dossier/b.md") == 0


def test_hors_zone(capsys):
    assert lance("Write", "ROADMAP.md") == 2
    err = capsys.readouterr().err
    assert "hors de ta zone" in err and "docs/proprietaires.md" in err


def test_chemin_absolu_windows():
    assert lance("Write", str(RACINE / "missions" / "M0.1" / "test-zone" / "a.md")) == 0
    assert lance("Write", str(RACINE / "CLAUDE.md")) == 2
    assert lance("Write", r"C:\Windows\hors-projet.txt") == 2
    assert lance("Write", r"C:\autre\missions\M0.1\test-zone\a.md") == 2
    assert lance("Write", str(RACINE / "src" / "polyinsider" / "api.py"), zones=[], role="ingenieur-donnees") == 0


def test_point_point_dans_le_chemin():
    assert lance("Write", "missions/M0.1/test-zone/../../../ROADMAP.md") == 2
    assert lance("Write", "missions/M0.1/test-zone/../test-zone/a.md") == 0


def test_outil_non_concerne():
    assert lance("Read", "ROADMAP.md") == 0
    assert lance("Bash", "x") == 0


def test_notebook_multiedit_et_plusieurs_zones():
    assert lance("NotebookEdit", "notebooks/x.ipynb", cle="notebook_path") == 2
    assert lance("NotebookEdit", "notebooks/x.ipynb", zones=["notebooks/**"], cle="notebook_path") == 0
    assert lance("MultiEdit", "src/x.py", zones=["src/**"]) == 0
    assert lance("MultiEdit", "ROADMAP.md", zones=["src/**"]) == 2
    assert lance("Write", "docs/proprietaires.md", zones=["docs/proprietaires.md", "boites/*.md"]) == 0
    assert lance("Write", "boites/x.md", zones=["docs/proprietaires.md", "boites/*.md"]) == 0
    assert lance("Write", "boites/a/x.md", zones=["boites/*.md"]) == 2


def test_outil_d_ecriture_sans_chemin_est_refuse(capsys):
    entree = json.dumps({"tool_name": "Write", "tool_input": {"autre": "x"}})
    assert hook.main(["--zone", "**"], io.StringIO(entree)) == 2
    assert "chemin introuvable" in capsys.readouterr().err


def test_role_connu():
    assert lance("Write", "tests/relecteur/test_x.py", zones=[], role="relecteur") == 0
    assert lance("Write", "missions/M0.2/relecture.md", zones=[], role="relecteur") == 0
    assert lance("Write", "src/polyinsider/signals/x.py", zones=[], role="relecteur") == 2
    assert lance("Write", "src/polyinsider/signals/x.py", zones=[], role="ingenieur-signaux") == 0
    assert lance("Write", "ROADMAP.md", zones=[], role="ingenieur-signaux") == 2


def test_role_inconnu(capsys):
    assert lance("Write", "boites/x.md", zones=[], role="inconnu") == 2
    err = capsys.readouterr().err
    assert "rôle inconnu" in err and "relecteur" in err


def test_ni_role_ni_zone(capsys):
    assert hook.main([], io.StringIO("{}")) == 2


def test_zone_commune_a_tous_les_roles():
    for role in hook.tomllib.loads((RACINE / ".claude/zones.toml").read_text(encoding="utf-8"))["roles"]:
        assert lance("Write", "missions/M9.9/rapport-x.md", zones=[], role=role) == 0
        assert lance("Write", "missions/M9.9/sous-agents/brief.md", zones=[], role=role) == 0
        assert lance("Write", "missions/M9.9/suivi.md", zones=[], role=role) == 0
        assert lance("Write", "boites/coordinateur.md", zones=[], role=role) == 0
        assert lance("Write", "missions/M9.9/brief.md", zones=[], role=role) == 2


def test_chemin_avec_accents_lu_en_utf8():
    """Sous Windows stdin est en cp1252 : le hook doit relire les octets en UTF-8."""
    entree = json.dumps({"tool_name": "Write", "tool_input": {"file_path": "reports/été/modifié.md"}},
                        ensure_ascii=False).encode("utf-8")
    flux = io.TextIOWrapper(io.BytesIO(entree), encoding="cp1252")
    assert hook.main(["--zone", "reports/été/**"], flux) == 0
    flux = io.TextIOWrapper(io.BytesIO(entree), encoding="cp1252")
    assert hook.main(["--zone", "reports/ete/**"], flux) == 2


def test_fichier_zones_invalide(tmp_path, capsys):
    mauvais = tmp_path / "zones.toml"
    mauvais.write_text("pas du toml [[[", encoding="utf-8")
    entree = json.dumps({"tool_name": "Write", "tool_input": {"file_path": "x"}})
    assert hook.main(["--role", "relecteur"], io.StringIO(entree), fichier_zones=mauvais) == 2


def test_erreur_inattendue_refuse(capsys):
    assert hook.main(["--zone", "**"], io.StringIO("")) == 2
    assert hook.main(["--zone", "**"], io.StringIO("[]")) == 2
    assert hook.main(["--bidon"], io.StringIO("{}")) == 2


def test_zones_mal_formees_refuse(tmp_path):
    f = tmp_path / "zones.toml"
    f.write_text('[roles.x]' + chr(10) + 'zones = "abc"' + chr(10), encoding="utf-8")
    entree = json.dumps({"tool_name": "Write", "tool_input": {"file_path": "abc"}})
    assert hook.main(["--role", "x"], io.StringIO(entree), fichier_zones=f) == 2


def test_jonction_vers_l_exterieur(tmp_path):
    import os, subprocess, sys
    racine = tmp_path / "depot"
    (racine / "reports").mkdir(parents=True)
    lien = racine / "reports" / "lien"
    if sys.platform == "win32":
        r = subprocess.run(["cmd", "/c", "mklink", "/J", str(lien), str(racine)], capture_output=True)
        if r.returncode:
            return
    else:
        os.symlink(racine, lien)
    assert hook.chemin_relatif(str(lien / "ROADMAP.md"), racine) == "ROADMAP.md"  # sorti de reports/
    assert hook.est_autorise(str(lien / "ROADMAP.md"), ["reports/**"], racine) is False
