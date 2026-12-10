"""Un test par contrôle de scripts/verif_memoire.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import verif_memoire  # noqa: E402


def test_chemins():
    assert verif_memoire.verif_chemins() == []


def test_obsolescence():
    assert verif_memoire.verif_obsolescence() == []


def test_quasi_copies():
    assert verif_memoire.verif_quasi_copies() == []


def test_missions():
    assert verif_memoire.verif_missions() == []


def test_chemin_a_verifier():
    assert verif_memoire._chemin_a_verifier("docs/decisions.md")
    assert verif_memoire._chemin_a_verifier("CLAUDE.md")
    for ignore in ("/v2/status", "mission/M0.1b", "https://x.y", "data/raw/", "docs/*.md",
                   "missions/<ID>/", "suivi.md", "inconnu/fichier.py"):
        assert not verif_memoire._chemin_a_verifier(ignore)


def test_fiches():
    assert verif_memoire.verif_fiches() == []


FICHE = """---
name: r
model: sonnet
tools: Read, Write
hooks:
  PreToolUse:
    - matcher: "Write"
      hooks:
        - type: command
          command: 'uv run python "${CLAUDE_PROJECT_DIR}/.claude/hooks/proprietaire.py" --role r'
  Stop:
    - hooks:
        - type: command
          command: 'uv run python "${CLAUDE_PROJECT_DIR}/.claude/hooks/fin_de_session.py" --role r'
---
corps
"""
ZONES_R = '[roles.r]\nzones = ["x/**"]\n'


def _depot(dossier, fiche, zones=ZONES_R):
    (dossier / ".claude" / "agents").mkdir(parents=True)
    (dossier / ".claude" / "zones.toml").write_text(zones, encoding="utf-8")
    (dossier / ".claude" / "agents" / "r.md").write_text(fiche, encoding="utf-8")
    return dossier


def test_fiches_cas_valide(tmp_path):
    assert verif_memoire.verif_fiches(_depot(tmp_path, FICHE)) == []


def test_fiches_modele_invalide(tmp_path):
    pb = verif_memoire.verif_fiches(_depot(tmp_path, FICHE.replace("sonnet", "gpt")))
    assert any("model" in p for p in pb)


def test_fiches_hook_stop_avec_mauvais_role(tmp_path):
    fiche = FICHE.replace("fin_de_session.py\" --role r'", "fin_de_session.py\" --role autre'")
    pb = verif_memoire.verif_fiches(_depot(tmp_path, fiche))
    assert any("Stop" in p for p in pb)


def test_fiches_role_absent_de_zones(tmp_path):
    pb = verif_memoire.verif_fiches(_depot(tmp_path, FICHE, zones="[roles.autre]\nzones = []\n"))
    assert any("absent de .claude/zones.toml" in p for p in pb)
    assert any("sans fiche" in p for p in pb)


def test_fiches_sans_outil_d_ecriture_pas_de_role_requis(tmp_path):
    pb = verif_memoire.verif_fiches(_depot(tmp_path, FICHE.replace("Read, Write", "Read"), zones="[roles.autre]\n"))
    assert pb == ["zones.toml : rôle « autre » sans fiche dans .claude/agents/"]
