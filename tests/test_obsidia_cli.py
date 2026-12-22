"""Le terminal `obsidia` tourne seul : registre, capacités appelables, refus des fonctions inconnues."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import obsidia  # noqa: E402


def test_registre_et_fiche(capsys):
    assert obsidia.main(["capacite", "CAP-OBS-03"]) == 0
    assert "compile_preview" in capsys.readouterr().out
    assert obsidia.main(["capacite", "CAP-INCONNUE"]) == 1


def test_lancer_refuse_fonction_inconnue(capsys):
    assert obsidia.main(["lancer", "CAP-ORCH-01", "nimporte"]) == 1
    assert "absente" in capsys.readouterr().out


def test_intention_action_demande_confirmation(capsys):
    assert obsidia.main(["intention", "supprime tout"]) == 0
    assert "needs_human_confirmation : True" in capsys.readouterr().out


def test_compiler_apercu_sans_ecriture(capsys, tmp_path):
    assert obsidia.main(["compiler", "Client", "nom:str"]) == 0
    assert "applied : False" in capsys.readouterr().out


def test_jarjar_action_decrite_jamais_executee(capsys):
    assert obsidia.main(["jarjar", "monte le volume"]) == 0
    out = capsys.readouterr().out
    assert "NON exécutée" in out and "HOLD" in out


def test_demo_liste_et_groupe_inconnu(capsys):
    assert obsidia.main(["demo", "liste"]) == 0
    assert "p1" in capsys.readouterr().out
    assert obsidia.main(["demo", "inconnu"]) == 1
