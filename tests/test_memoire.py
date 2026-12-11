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
ZONES_SANS_CLE = '[roles.r]\nzones = ["x/**"]\n'
ZONES_AVEC_COMMIT_FALSE = '[roles.r]\ncommit = false\nzones = ["x/**"]\n'


def _depot(dossier, fiche, zones=ZONES_AVEC_COMMIT_FALSE):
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


def test_fiches_sans_bash_exigent_commit_false(tmp_path):
    fiche = FICHE.replace("Read, Write", "Read, Write, Edit")  # a Write, pas de Bash
    pb = verif_memoire.verif_fiches(_depot(tmp_path / "a", fiche, zones=ZONES_SANS_CLE))
    assert any("pas de commit = false" in p for p in pb)
    ok = '[roles.r]\ncommit = false\nzones = ["x/**"]\n'
    assert verif_memoire.verif_fiches(_depot(tmp_path / "b", fiche, zones=ok)) == []


def test_fiches_avec_bash_refusent_commit_false(tmp_path):
    avec_bash = FICHE.replace("Read, Write", "Read, Write, Bash")
    ok = '[roles.r]\ncommit = false\nzones = ["x/**"]\n'
    pb = verif_memoire.verif_fiches(_depot(tmp_path / "a", avec_bash, zones=ok))
    assert any("mais la fiche a Bash" in p for p in pb)
    assert verif_memoire.verif_fiches(_depot(tmp_path / "b", avec_bash, zones=ZONES_SANS_CLE)) == []


def test_commit_mal_type_signale(tmp_path):
    zones = '[roles.r]\ncommit = "false"\nzones = ["x/**"]\n'
    pb = verif_memoire.verif_fiches(_depot(tmp_path, FICHE, zones=zones))
    assert any("doit être true ou false" in p for p in pb)


def test_contrats():
    assert verif_memoire.verif_contrats() == []


def test_schemas_dupliques():
    assert verif_memoire.verif_schemas_dupliques() == []


ZONES_CONTRATS = '[roles.r]\nzones = ["data/processed/donnees/**"]\n'
CONTRAT_OK = """[contrats.a]
version = 1
statut = "fixe"
producteur = "r"
dossier = "donnees/a"
cle = ["x"]
colonnes.x = { type = "string" }
"""


def _depot_contrats(dossier, contrats, src=None):
    for d in ("docs", ".claude", "src"):
        (dossier / d).mkdir(parents=True)
    (dossier / "docs" / "contrats.toml").write_text(contrats, encoding="utf-8")
    (dossier / ".claude" / "zones.toml").write_text(ZONES_CONTRATS, encoding="utf-8")
    for nom, texte in (src or {}).items():
        (dossier / "src" / nom).write_text(texte, encoding="utf-8")
    return dossier


def test_contrats_cas_valide(tmp_path):
    assert verif_memoire.verif_contrats(_depot_contrats(tmp_path, CONTRAT_OK)) == []


def test_contrats_champ_manquant(tmp_path):
    pb = verif_memoire.verif_contrats(_depot_contrats(tmp_path, CONTRAT_OK.replace('dossier = "donnees/a"\n', "")))
    assert len(pb) == 1 and "dossier" in pb[0]


def test_contrats_type_inconnu_et_cle_absente(tmp_path):
    texte = CONTRAT_OK.replace('type = "string"', 'type = "int32"').replace('cle = ["x"]', 'cle = ["y"]')
    assert len(verif_memoire.verif_contrats(_depot_contrats(tmp_path, texte))) == 2


def test_contrats_producteur_inconnu_ou_hors_zone(tmp_path):
    pb = verif_memoire.verif_contrats(_depot_contrats(tmp_path / "a", CONTRAT_OK.replace('"r"', '"zz"')))
    assert len(pb) == 1 and "absent" in pb[0]
    pb = verif_memoire.verif_contrats(_depot_contrats(tmp_path / "b", CONTRAT_OK.replace("donnees/a", "signaux/a")))
    assert len(pb) == 1 and "hors de la zone" in pb[0]
    # un dossier qui commence comme la zone sans en être un sous-dossier est refusé
    pb = verif_memoire.verif_contrats(_depot_contrats(tmp_path / "c", CONTRAT_OK.replace("donnees/a", "donneesX/a")))
    assert len(pb) == 1


def test_contrats_esquisse_sans_role_accepte(tmp_path):
    texte = CONTRAT_OK.replace('"fixe"', '"esquisse"').replace('"r"', '"2a / 2d"')
    assert verif_memoire.verif_contrats(_depot_contrats(tmp_path, texte)) == []


def test_contrats_fichier_illisible(tmp_path):
    pb = verif_memoire.verif_contrats(_depot_contrats(tmp_path, "[contrats.a\n"))
    assert len(pb) == 1 and "illisible" in pb[0]


def test_schemas_dupliques_detecte_hors_contrats_py(tmp_path):
    src = {"autre.py": 'TYPES = {"x": "string"}\n', "contrats.py": 'T = {"x": "string"}\n', "ok.py": "y = 1\n"}
    pb = verif_memoire.verif_schemas_dupliques(_depot_contrats(tmp_path, CONTRAT_OK, src))
    assert len(pb) == 1 and "autre.py:1" in pb[0]
