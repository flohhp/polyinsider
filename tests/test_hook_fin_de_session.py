import importlib.util
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("fin_de_session", RACINE / ".claude/hooks/fin_de_session.py")
hook = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hook)

ZONES = hook.proprietaire.charger_zones("ingenieur-donnees")
JOUR = "2026-12-10"


def decide(porcelain, branche="mission/M0.2", actif=False):
    porcelain = porcelain.replace(chr(10), chr(0))
    return hook.decider(actif, branche, porcelain, ZONES, "ingenieur-donnees", JOUR)


def test_cas1_stop_hook_active():
    code, msg, ligne = decide(" M src/polyinsider/api.py\n", actif=True)
    assert (code, msg, ligne) == (0, "", None)


def test_cas2_travail_sur_main():
    code, msg, ligne = decide(" M src/polyinsider/api.py\n", branche="main")
    assert code == 2 and "travaillé sur main" in msg and "api.py" in msg and "fichiers non commités de ingenieur-donnees" in ligne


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
    assert code == 2 and "ROADMAP.md" not in msg and "fichiers non commités" in ligne and "hors de ma zone" in ligne and len(ligne.splitlines()) == 2


def test_lecture_de_git_status():
    z = chr(0)
    porcelain = z.join([" M a.py", "?? dossier/été -> x.md", "R  nouveau.py", "ancien.py", "A  b c.py", ""])
    assert hook.fichiers_modifies(porcelain) == ["a.py", "dossier/été -> x.md", "nouveau.py", "ancien.py", "b c.py"]


def test_renommage_hors_zone_vers_zone_est_vu():
    z = chr(0)
    code, msg, _ = decide(z.join(["R  src/polyinsider/x.py", "ROADMAP.md", ""]))
    assert code == 2  # le nouveau nom est dans la zone
    code, msg, ligne = decide(z.join(["R  ROADMAP2.md", "ROADMAP.md", ""]))
    assert code == 0 and "ROADMAP.md" in ligne  # l'ancien nom (supprimé) est signalé


def test_ajout_a_la_boite_sans_doublon(tmp_path):
    boite = tmp_path / "coordinateur.md"
    ligne = hook.ligne_ouverte("relecteur", ["x.md"], JOUR)
    assert hook.ajouter_a_la_boite(ligne, boite) is True
    assert hook.ajouter_a_la_boite(hook.ligne_ouverte("relecteur", ["x.md"], "2026-12-11"), boite) is False
    assert hook.ajouter_a_la_boite(hook.ligne_ouverte("relecteur", ["y.md"], JOUR), boite) is True
    lignes = boite.read_text(encoding="utf-8").splitlines()
    assert lignes[-2].startswith(JOUR) and lignes[-1].endswith("[OUVERT]") and len(lignes) == 4


def decide_sans_bash(porcelain, branche="mission/M0.2", actif=False):
    return hook.decider(actif, branche, porcelain.replace(chr(10), chr(0)), ZONES, "bibliographe-signaux", JOUR,
                        peut_commiter=False)


def test_role_sans_bash_ne_bloque_pas_et_signale_a_commiter():
    code, msg, lignes = decide_sans_bash(" M src/polyinsider/api.py\n")
    assert code == 0 and msg == ""
    assert "fichiers à commiter pour bibliographe-signaux" in lignes and ": src/polyinsider/api.py" in lignes
    assert lignes.endswith("[OUVERT]") and lignes.startswith(JOUR)


def test_role_sans_bash_sur_main_ne_bloque_pas_non_plus():
    code, _, lignes = decide_sans_bash(" M src/polyinsider/api.py\n", branche="main")
    assert code == 0 and "à commiter" in lignes


def test_role_sans_bash_zone_et_hors_zone_deux_lignes():
    code, _, lignes = decide_sans_bash(" M src/polyinsider/api.py\n M ROADMAP.md\n")
    assert code == 0 and len(lignes.splitlines()) == 2
    assert "à commiter" in lignes.splitlines()[0] and "hors de ma zone" in lignes.splitlines()[1]


def test_role_sans_bash_rien_a_signaler():
    assert decide_sans_bash("") == (0, "", None)
    assert decide_sans_bash(" M src/polyinsider/api.py\n", actif=True) == (0, "", None)


def test_zones_toml_reel_bibliographe_sans_commit():
    p = hook.proprietaire
    assert p.role_peut_commiter("bibliographe-signaux") is False
    assert p.role_peut_commiter("ingenieur-donnees") is True


def test_role_peut_commiter_avec_un_toml_temporaire(tmp_path):
    p = hook.proprietaire
    f = tmp_path / "zones.toml"
    f.write_text('[roles.a]\ncommit = false\n[roles.b]\n[roles.c]\ncommit = "false"\n', encoding="utf-8")
    assert p.role_peut_commiter("a", f) is False
    assert p.role_peut_commiter("b", f) is True
    try:
        p.role_peut_commiter("c", f)
        assert False, "ValueError attendue"
    except ValueError as e:
        assert "true ou false" in str(e)


def test_ligne_a_commiter_dedoublonnee_et_branche(tmp_path):
    boite = tmp_path / "coordinateur.md"
    assert hook.ajouter_a_la_boite(hook.ligne_a_commiter("r", ["a.md"], JOUR), boite) is True
    assert hook.ajouter_a_la_boite(hook.ligne_a_commiter("r", ["a.md"], "2026-12-11"), boite) is False
    assert hook.ajouter_a_la_boite(hook.ligne_a_commiter("r", ["a.md", "b.md"], JOUR), boite) is True
    assert "branche main" in hook.ligne_a_commiter("r", ["a.md"], JOUR, "main")
    assert "branche main" not in hook.ligne_a_commiter("r", ["a.md"], JOUR, "mission/M0.2")


def test_cas3_ecrit_aussi_dans_la_boite():
    code, msg, lignes = decide(" M src/polyinsider/api.py\n")
    assert code == 2 and lignes.endswith("[OUVERT]")
    assert "fichiers non commités de ingenieur-donnees" in lignes and "api.py" in lignes


def test_stop_hook_active_n_ecrit_rien_dans_la_boite():
    assert decide(" M src/polyinsider/api.py\n", actif=True) == (0, "", None)


def test_cas2_la_boite_mentionne_la_branche_main():
    _, _, lignes = decide(" M src/polyinsider/api.py\n", branche="main")
    assert "branche main" in lignes


def test_role_sans_bash_jamais_de_ligne_non_commites():
    _, _, lignes = decide_sans_bash(" M src/polyinsider/api.py\n M ROADMAP.md\n")
    assert "fichiers non commités de" not in lignes


def test_rôle_avec_bash_seulement_hors_zone():
    code, msg, lignes = decide(" M ROADMAP.md\n")
    assert code == 0 and msg == "" and lignes.count("[OUVERT]") == 1 and "hors de ma zone" in lignes


def test_main_ecrit_dans_la_boite_et_sans_doublon(tmp_path, monkeypatch):
    import io
    boite = tmp_path / "coordinateur.md"
    monkeypatch.setattr(hook, "BOITE", boite)
    monkeypatch.setattr(hook, "git", lambda *args: "mission/M0.2\n" if args[0] == "branch"
                        else " M src/polyinsider/api.py" + chr(0))
    assert hook.main(["--role", "ingenieur-donnees"], io.StringIO("{}")) == 2
    assert hook.main(["--role", "ingenieur-donnees"], io.StringIO("{}")) == 2
    lignes = boite.read_text(encoding="utf-8").splitlines()
    assert sum("fichiers non commités de ingenieur-donnees" in l for l in lignes) == 1
    assert hook.main(["--role", "ingenieur-donnees"], io.StringIO('{"stop_hook_active": true}')) == 0
    assert len(boite.read_text(encoding="utf-8").splitlines()) == len(lignes)
