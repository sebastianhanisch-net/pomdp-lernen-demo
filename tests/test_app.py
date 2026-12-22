"""Rauchtest mit AppTest: Start, jede Zelle in beiden Reitern, jedes Preset, Permalink, Live-Lauf."""
import os

import pytest
from streamlit.testing.v1 import AppTest

import pml_constants as C
import pml_evaluation as ev

APP = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))


def app(params=None) -> AppTest:
    at = AppTest.from_file(APP, default_timeout=TIMEOUT)
    for k, v in (params or {}).items():
        at.query_params[k] = v
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def texte(at):
    return [m.value for m in list(at.warning) + list(at.info) + list(at.success)]


def test_start_ist_die_voreinstellung():
    at = app()
    assert at.sidebar.selectbox(key="zelle1_select").value == "tiger95_O3"
    assert at.sidebar.radio(key="schritte_radio").value == 200_000
    assert at.sidebar.selectbox(key="zelle2_select").value == "gang90_AO1"
    assert at.sidebar.select_slider(key="anteil_slider").value == 20
    assert [t.label for t in at.tabs] == ["Was lernt der Lerner?", "Wie man probiert"]
    assert len(texte(at)) == 3 and not any("nan" in t for t in texte(at))


@pytest.mark.parametrize("zelle", C.ZELLEN)
def test_jede_zelle_in_reiter_1_mit_beiden_schrittzahlen(zelle):
    for schritte in C.SCHRITTE_MARKEN:
        at = app({"z1": zelle, "n": str(schritte)})
        assert at.sidebar.selectbox(key="zelle1_select").value == zelle
        assert at.sidebar.radio(key="schritte_radio").value == schritte
        assert not any("nan" in t for t in texte(at))


@pytest.mark.parametrize("zelle", C.ZELLEN)
def test_jede_zelle_in_reiter_2(zelle, daten):
    at = app({"z2": zelle, "p": "80"})
    wirkt = ev.regler_wirkt(daten["zellen"][zelle])
    assert at.sidebar.select_slider(key="anteil_slider").disabled == (not wirkt)
    if not wirkt:
        assert any("Hier ändert sich nichts" in t for t in texte(at))


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_jedes_preset(name):
    at = app()
    at.sidebar.button(key=f"preset_{name}").click().run()
    assert not at.exception
    p = C.PRESETS[name]
    assert at.sidebar.selectbox(key="zelle1_select").value == p["zelle1"]
    assert at.sidebar.radio(key="schritte_radio").value == p["schritte"]
    assert at.sidebar.selectbox(key="zelle2_select").value == p["zelle2"]
    assert at.sidebar.select_slider(key="anteil_slider").value == p["anteil"]


def test_permalink_wird_begrenzt_und_eingerastet():
    at = app({"z1": "mond", "n": "50000", "z2": "gang90_AO2", "p": "66"})
    assert at.sidebar.selectbox(key="zelle1_select").value == "tiger95_O3"
    assert at.sidebar.radio(key="schritte_radio").value == 30_000
    assert at.sidebar.selectbox(key="zelle2_select").value == "gang90_AO2"
    assert at.sidebar.select_slider(key="anteil_slider").value == 70
    at = app({"p": "abc", "n": "1e99"})
    assert at.sidebar.select_slider(key="anteil_slider").value == 20
    assert at.sidebar.radio(key="schritte_radio").value == 200_000


def test_adresszeile_spiegelt_die_einstellung():
    at = app()
    at.sidebar.selectbox(key="zelle1_select").set_value("gang90_O5").run()
    at.sidebar.radio(key="schritte_radio").set_value(30_000).run()
    spiegel = {k: (v if isinstance(v, str) else v[0]) for k, v in at.query_params.items()}
    assert spiegel == {"z1": "gang90_O5", "n": "30000", "z2": "gang90_AO1", "p": "20"}


def test_leitzahl_steht_auf_der_seite(daten):
    at = app()
    zs = ev.zaehlung(daten)
    assert any(f"in **{len(zs['bester'])} von 11** Kombinationen (ganz erreicht er sie in {len(zs['bester_ganz'])})" in t
               and f"in **{len(zs['zufall'])} von 11** (ganz in {len(zs['zufall_ganz'])})" in t and "0,1·D" in t for t in texte(at))


def test_bei_30000_steht_die_abstimmung_dabei():
    hinweis = "auf 200 000 Schritte abgestimmt"
    assert any(hinweis in c.value for c in app({"n": "30000"}).caption)
    assert not any("Bei 30 000 Schritten rechnen" in c.value for c in app({"n": "200000"}).caption)


def test_live_lauf():
    at = app({"z1": "tiger95_AO1"})
    assert not any("Ihres Laufs" in m.value for m in at.markdown)
    at.button(key="live_knopf").click().run()
    assert not at.exception
    assert any("Ertrag Ihres Laufs" in m.value for m in at.markdown)
    # nach Wechsel der Einstellung ist das alte Ergebnis weg
    at.sidebar.selectbox(key="zelle1_select").set_value("tiger95_O3").run()
    assert not any("Ihres Laufs" in m.value for m in at.markdown)


def test_expander_und_fussnote():
    at = app()
    titel = [e.label for e in at.expander]
    for erwartet in ("So funktioniert die Frage", "Die gezeigte Regel als Tabelle", "Selbst einen Lauf lernen lassen",
                     "Fachteil: Startfenster, Lerner, Handrechnung", "📐 Mathematische Formulierung"):
        assert erwartet in titel
    assert any("gedaechtnis-fenster-demo" in m.value for m in at.markdown)
