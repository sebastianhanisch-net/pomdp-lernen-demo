import os
import sys
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest


def pytest_configure(config):
    config.addinivalue_line("markers", "slow: trainiert Lerner neu (laufen in der CI mit)")


@pytest.fixture(scope="session")
def daten():
    import pml_evaluation as ev
    return ev.lade()
