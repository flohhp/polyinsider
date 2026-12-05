import importlib.util
import io
import json
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("proprietaire", RACINE / ".claude/hooks/proprietaire.py")
hook = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hook)

ZONE = ["missions/M0.1/test-zone/**"]


def lance(outil, chemin, zones=ZONE, cle="file_path"):
    entree = json.dumps({"tool_name": outil, "tool_input": {cle: chemin}})
    argv = [a for z in zones for a in ("--zone", z)]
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


def test_point_point_dans_le_chemin():
    assert lance("Write", "missions/M0.1/test-zone/../../../ROADMAP.md") == 2
    assert lance("Write", "missions/M0.1/test-zone/../test-zone/a.md") == 0


def test_outil_non_concerne():
    assert lance("Read", "ROADMAP.md") == 0
    assert lance("Bash", "x") == 0


def test_notebook_et_plusieurs_zones():
    assert lance("NotebookEdit", "notebooks/x.ipynb", cle="notebook_path") == 2
    assert lance("Write", "docs/proprietaires.md", zones=["docs/proprietaires.md", "boites/*.md"]) == 0
    assert lance("Write", "boites/x.md", zones=["docs/proprietaires.md", "boites/*.md"]) == 0
    assert lance("Write", "boites/a/x.md", zones=["boites/*.md"]) == 2


def test_option_debug(tmp_path):
    fichier = tmp_path / "debug.json"
    entree = json.dumps({"tool_name": "Write", "tool_input": {"file_path": "ROADMAP.md"}})
    assert hook.main(["--zone", "x/**", "--debug", str(fichier)], io.StringIO(entree)) == 2
    assert json.loads(fichier.read_text(encoding="utf-8")) == json.loads(entree)
