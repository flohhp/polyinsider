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
