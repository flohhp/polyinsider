import importlib.util
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("fin_de_session", RACINE / ".claude/hooks/fin_de_session.py")
hook = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hook)

ZONES = hook.proprietaire.charger_zones("ingenieur-donnees")
JOUR = "2026-12-10"


def decide(porcelain, branche="mission/M0.2", actif=False):
    return hook.decider(actif, branche, porcelain, ZONES, "ingenieur-donnees", JOUR)


def test_cas1_stop_hook_active():
    code, msg, ligne = decide(" M src/polyinsider/api.py\n", actif=True)
    assert (code, msg, ligne) == (0, "", None)


def test_cas2_travail_sur_main():
    code, msg, ligne = decide(" M src/polyinsider/api.py\n", branche="main")
    assert code == 2 and "travaillé sur main" in msg and "api.py" in msg and ligne is None


def test_cas3_zone_non_commitee():
    code, msg, ligne = decide(" M src/polyinsider/api.py\n?? src/polyinsider/data/x.py\n")
    assert code == 2 and "fin-de-session" in msg
    assert "src/polyinsider/api.py" in msg and "src/polyinsider/data/x.py" in msg


def test_cas4_hors_zone_ne_bloque_pas():
    code, msg, ligne = decide("?? docs/essai-bash.md\n M ROADMAP.md\n")
    assert code == 0 and msg == ""
    assert "[OUVERT]" in ligne and "ingenieur-donnees" in ligne
    assert "docs/essai-bash.md" in ligne and "ROADMAP.md" in ligne and ligne.startswith(JOUR)


def test_cas4_sur_main_hors_zone_seulement_ne_bloque_pas():
    code, _, ligne = decide(" M ROADMAP.md\n", branche="main")
    assert code == 0 and ligne


def test_cas5_rien_a_signaler():
    assert decide("") == (0, "", None)
    assert decide(" M boites/coordinateur.md\n") == (0, "", None)  # boîtes ignorées


def test_zone_et_hors_zone_melanges_bloque_sur_la_zone_seulement():
    code, msg, ligne = decide(" M src/polyinsider/api.py\n M ROADMAP.md\n")
    assert code == 2 and "ROADMAP.md" not in msg and ligne is None


def test_lecture_de_git_status():
    porcelain = ' M a.py\n?? "dossier/été.md"\nR  ancien.py -> nouveau.py\nA  b.py\n'
    assert hook.fichiers_modifies(porcelain) == ["a.py", "dossier/été.md", "nouveau.py", "b.py"]


def test_ajout_a_la_boite_sans_doublon(tmp_path):
    boite = tmp_path / "coordinateur.md"
    ligne = hook.ligne_ouverte("relecteur", ["x.md"], JOUR)
    assert hook.ajouter_a_la_boite(ligne, boite) is True
    assert hook.ajouter_a_la_boite(hook.ligne_ouverte("relecteur", ["x.md"], "2026-12-11"), boite) is False
    assert hook.ajouter_a_la_boite(hook.ligne_ouverte("relecteur", ["y.md"], JOUR), boite) is True
    lignes = boite.read_text(encoding="utf-8").splitlines()
    assert lignes[-2].startswith(JOUR) and lignes[-1].endswith("[OUVERT]") and len(lignes) == 4
