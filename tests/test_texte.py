"""Sichtbare Texte: Reihensatz mit allen Geschwistern, Live- und GitHub-Link, keine absoluten Pfade."""
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
GESCHWISTER = ("verdeckter-zustand-demo", "belief-demo", "belief-wertfunktion-demo", "punktbasiert-demo", "gedaechtnis-fenster-demo", "pomdp-verfahrenswahl-demo")
VERBOTEN = [r"\bStück \d", r"C:\\", r"C:/", r"/c/Users",
            r"[Ss]aatwert"]
# Die gemeinsamen Kern-Dateien (rw_*) bleiben unverändert; teile/ sind Zwischendateien der Vorrechnung
DATEIEN = [p for p in ROOT.rglob("*") if p.suffix in {".py", ".md", ".json", ".txt", ".yml", ".toml"} and "__pycache__" not in p.parts
           and ".pytest_cache" not in p.parts and "teile" not in p.parts and p.name != "test_texte.py" and not p.name.startswith("rw_")]
SICHTBAR = ["app.py", "README.md", "pml_evaluation.py", "pml_constants.py", "pml_charts.py", "pml_presets.py", "pml_texte.py"]


def lies(name):
    return (ROOT / name).read_text(encoding="utf-8")


def test_es_gibt_dateien_zum_pruefen():
    assert len(DATEIEN) > 10


@pytest.mark.parametrize("muster", VERBOTEN)
def test_keine_absoluten_pfade(muster):
    treffer = [p.name for p in DATEIEN if re.search(muster, p.read_text(encoding="utf-8"))]
    assert not treffer, f"{muster}: {treffer}"


def test_readme_kopf_und_reihensatz():
    text = lies("README.md")
    assert "Teil der Reihe „Teilbeobachtbare Entscheidungen“" in text
    for repo in GESCHWISTER:
        assert f"https://github.com/sebastianhanisch-net/{repo}" in text, repo
    assert "https://github.com/sebastianhanisch-net/pomdp-lernen-demo" in text
    assert "https://sebastianhanisch-pomdp-lernen-demo.streamlit.app/" in text


def test_app_verlinkt_alle_geschwister():
    text = lies("pml_texte.py")
    assert "Teil der Reihe „Teilbeobachtbare Entscheidungen“" in text
    for repo in GESCHWISTER:
        assert f"/{repo}" in text, repo
    assert "st.caption(T.REIHE)" in lies("app.py")


def test_kein_server_port_in_der_streamlit_konfiguration():
    assert "port" not in lies(".streamlit/config.toml")


@pytest.mark.parametrize("name", SICHTBAR)
def test_echte_umlaute_in_app_und_readme(name):
    text = re.sub(r"https?://\S+|[\w./-]+-demo|gedaechtnis\S*", "", lies(name))
    assert not re.search(r"\b(fuer|ueber|Ueber|koennen|waere|Guete|Zustaende|Oeffnen|oeffnen|hoeren|Gehoer|wuerfeln|zufaellig|Schaetzung|Eintraege|naechste|Gedaechtnis|Laeufe)\b", text), name


def test_keine_zahlen_mit_dezimalpunkt_in_den_texten():
    """Deutsche Schreibweise: im sichtbaren Text kein 0.95."""
    for name in ("pml_texte.py",):
        ohne_formeln = re.sub(r"r\"[^\"]*\"|https?://\S+", "", lies(name))
        assert not re.search(r"(?<![\w.])\d\.\d", ohne_formeln), name
