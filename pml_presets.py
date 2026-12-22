"""Regler, Permalink und Presets."""
import streamlit as st

import pml_constants as C

ZELLE1_KEY = "zelle1_select"
SCHRITTE_KEY = "schritte_radio"
ZELLE2_KEY = "zelle2_select"
ANTEIL_KEY = "anteil_slider"
# Preset-Feld -> (Schlüssel im Session State, Standardwert, erlaubte Werte, Name in der Adresszeile)
SETTING_SPECS = {
    "zelle1": (ZELLE1_KEY, C.PRESETS["Drei kommen nahe"]["zelle1"], C.ZELLEN, "z1"),
    "schritte": (SCHRITTE_KEY, C.PRESETS["Drei kommen nahe"]["schritte"], C.SCHRITTE_MARKEN, "n"),
    "zelle2": (ZELLE2_KEY, C.PRESETS["Drei kommen nahe"]["zelle2"], C.ZELLEN, "z2"),
    "anteil": (ANTEIL_KEY, C.PRESETS["Drei kommen nahe"]["anteil"], C.ANTEILE, "p"),
}


def init_session_state_defaults():
    for _, (schluessel, standard, _, _) in SETTING_SPECS.items():
        if schluessel not in st.session_state:
            st.session_state[schluessel] = standard


def lies_wert(text, erlaubt):
    """Text aus der Adresszeile auf einen erlaubten Wert abbilden; ungültig -> None. Zahlen rasten auf den nächsten erlaubten ein."""
    if text is None:
        return None
    if isinstance(erlaubt[0], str):
        return text if text in erlaubt else None
    try:
        x = float(str(text).replace(",", "."))
    except (TypeError, ValueError):
        return None
    if x != x or abs(x) > 1e9:
        return None
    return min(erlaubt, key=lambda s: (abs(s - x), s))


def load_permalink_settings():
    """Einmal je Sitzung: Werte aus der Adresszeile übernehmen."""
    if "permalink_loaded" in st.session_state:
        return
    qp = st.query_params
    init_session_state_defaults()
    for _, (schluessel, _, erlaubt, name) in SETTING_SPECS.items():
        wert = lies_wert(qp.get(name), erlaubt)
        if wert is not None:
            st.session_state[schluessel] = wert
    st.session_state["permalink_loaded"] = True


def sync_query_params():
    try:
        for _, (schluessel, _, _, name) in SETTING_SPECS.items():
            st.query_params[name] = str(st.session_state[schluessel])
    except Exception:
        pass


def apply_preset(name):
    for feld, (schluessel, standard, _, _) in SETTING_SPECS.items():
        st.session_state[schluessel] = C.PRESETS[name].get(feld, standard)


def aktives_preset():
    """Name des Presets, dessen Werte genau den Reglern entsprechen, sonst None."""
    for name, p in C.PRESETS.items():
        if all(st.session_state.get(s, standard) == p.get(feld, standard) for feld, (s, standard, _, _) in SETTING_SPECS.items()):
            return name
    return None


def sidebar_presets():
    st.header("🎯 Schnellstart")
    st.caption("Ein Beispielszenario laden:")
    aktiv = aktives_preset()
    for name in C.PRESETS:
        st.button(name, width="stretch", on_click=apply_preset, args=(name,), help=C.PRESET_HELP.get(name, ""), key=f"preset_{name}",
                  type="primary" if aktiv == name else "secondary")
