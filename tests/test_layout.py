"""Layout: fester Kopf, Schnellstart oben in der Seitenleiste, aktives Preset hervorgehoben."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import pml_constants as C
import pml_presets as P

APP = str(Path(__file__).resolve().parent.parent / "app.py")


def _app() -> AppTest:
    at = AppTest.from_file(APP, default_timeout=300)
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _typen(at) -> dict:
    return {b.label: b.proto.type for b in at.sidebar.button if b.label in C.PRESETS}


def test_presets_stehen_in_der_seitenleiste_oben():
    at = _app()
    assert [b.label for b in at.sidebar.button] == list(C.PRESETS)
    assert not [b for b in at.main.button if b.label in C.PRESETS]


def test_titel_im_festen_kopf():
    at = _app()
    assert "st-key-kopf" in " ".join(h.proto.body for h in at.get("html"))
    assert at.title[0].value.endswith("Lernen, ohne alles zu sehen")


def test_beim_start_ist_das_erste_preset_markiert():
    assert [n for n, t in _typen(_app()).items() if t == "primary"] == [next(iter(C.PRESETS))]


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_angeklicktes_preset_bleibt_markiert(name):
    at = _app()
    at.sidebar.button(key=f"preset_{name}").click().run()
    assert [n for n, t in _typen(at).items() if t == "primary"] == [name]
    at.run()
    assert [n for n, t in _typen(at).items() if t == "primary"] == [name]


@pytest.mark.parametrize("aenderung", [("selectbox", "zelle1_select", "gang90_O5"), ("radio", "schritte_radio", 30_000),
                                       ("selectbox", "zelle2_select", "gang90_AO2"), ("select_slider", "anteil_slider", 50)])
def test_jede_aenderung_hebt_die_markierung_auf(aenderung):
    art, key, wert = aenderung
    at = _app()
    getattr(at.sidebar, art)(key=key).set_value(wert).run()
    assert "primary" not in _typen(at).values()


def test_jeder_regler_der_seitenleiste_gehoert_zu_den_presets():
    at = _app()
    schluessel = [x.key for art in ("selectbox", "radio", "select_slider", "slider", "number_input") for x in getattr(at.sidebar, art)]
    assert sorted(schluessel) == sorted(s for s, _, _, _ in P.SETTING_SPECS.values())
    for name, preset in C.PRESETS.items():
        assert set(preset) == set(P.SETTING_SPECS), name
        for feld, wert in preset.items():
            assert wert in P.SETTING_SPECS[feld][2], (name, feld)
    assert set(C.PRESET_HELP) == set(C.PRESETS)
