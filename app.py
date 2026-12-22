# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)
"""Lernen, ohne alles zu sehen: Q-Learning auf einem Gedächtnisfenster. Interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Ein Lerner kennt weder den Zustand noch die Regeln der Welt, er hat eine verrauschte Meldung, ein kurzes Gedächtnis und eine Belohnung. Verglichen werden vier
Tabellen-Lerner mit der besten Regel ihres Gedächtnisses und mit dem berechneten Ziel bei zufälligem Probieren.

Lauffähig mit: streamlit run app.py
"""
import os

os.environ.setdefault("OMP_NUM_THREADS", "1")

import modul_frisch

modul_frisch.aktualisieren(__file__)      # vor den Hilfsimporten: nach einem Update neu laden, bevor einzelne Namen importiert werden

import streamlit as st

import pml_constants as C
import pml_evaluation as ev
import pml_lerner as ln
import pml_modell as md
import pml_texte as T
from pml_bewertung import entkodiere, wert_tabellen
from pml_charts import build_anteil, build_lerner, build_live, kleinster_abgeschnitten
from pml_layout import dunkles_design, kopf_css
from pml_presets import (ANTEIL_KEY, SCHRITTE_KEY, ZELLE1_KEY, ZELLE2_KEY, init_session_state_defaults, load_permalink_settings, sidebar_presets,
                         sync_query_params)

modul_frisch.aktualisieren(__file__)      # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title="Lernen ohne alles zu sehen – Sebastian Hanisch", layout="wide")


@st.cache_data(show_spinner=False)
def _daten():
    return ev.lade()


@st.cache_data(show_spinner="Der Lerner probiert 30 000 Schritte ...", max_entries=50)
def _lauf(zelle, lerner, nr, seed):
    P, inhalt, k = md.zelle(zelle)
    tabelle = ln.ein_lauf(P, k, inhalt, lerner, nr, seed)
    return tabelle, float(wert_tabellen(P, k, inhalt, tabelle[None])[0])


daten = _daten()
zellen = daten["zellen"]

st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title(T.TITEL)

st.markdown(T.EINLEITUNG)
st.caption(T.REIHE)

with st.expander("So funktioniert die Frage", expanded=True):
    st.markdown(T.SO_FUNKTIONIERT)

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()
    st.header("⚙️ Einstellungen")
    st.markdown("**Reiter 1: Was lernt der Lerner?**")
    zelle1 = st.selectbox("Welt und Gedächtnis", C.ZELLEN, format_func=C.zellen_name, key=ZELLE1_KEY)
    schritte = st.radio("Lernschritte", C.SCHRITTE_MARKEN, format_func=lambda n: f"{n:,}".replace(",", " "), key=SCHRITTE_KEY, horizontal=True)
    st.markdown("**Reiter 2: Wie man probiert**")
    zelle2 = st.selectbox("Welt und Gedächtnis (Reiter 2)", C.ZELLEN, format_func=C.zellen_name, key=ZELLE2_KEY)
    erste = C.ERSTE_AKTION[C.teile_zelle(zelle2)[0]]
    anteil = st.select_slider(f"Anteil von „{erste}“ beim Probieren", options=list(C.ANTEILE), format_func=lambda p: f"{p} %", key=ANTEIL_KEY,
                              disabled=not ev.regler_wirkt(zellen[zelle2]),
                              help="Wie oft der Lerner beim zufälligen Probieren die erste Aktion wählt. Ausgegraut: bei dieser Welt und diesem Gedächtnis ändert er nichts.")

sync_query_params()

reiter1, reiter2 = st.tabs(["Was lernt der Lerner?", "Wie man probiert"])

with reiter1:
    z = zellen[zelle1]
    P, inhalt, k = md.zelle(zelle1)
    welt = C.teile_zelle(zelle1)[0]
    art, text = ev.verdict_zelle(z, schritte)
    getattr(st, art)(text)
    st.plotly_chart(build_lerner(z, schritte), width="stretch", key=f"lerner_{zelle1}_{schritte}")
    st.caption(T.BALKEN_ERLAEUTERUNG)
    if schritte != C.SCHRITTE_ABSTIMMEN:
        st.caption(T.ABSTIMMUNG_KURZ_LAUF)
    tief = kleinster_abgeschnitten(z, schritte)
    if tief is not None:
        st.caption(f"Der Strich nach unten ist abgeschnitten, damit die Linien lesbar bleiben: kleinster Lauf {ev.zahl(tief)}.")
    bester = ev.bester_lerner(z, schritte)
    lauf_nr = ev.median_lauf(z, schritte, bester)
    tabelle = entkodiere(z["laeufe"][str(schritte)][bester]["tabellen"][lauf_nr])
    st.markdown(f"**Was wurde gelernt?** {ev.regel_satz(P, k, inhalt, tabelle, welt)} ({ev.vorn_satz(z, schritte)})")
    st.dataframe(
        [{"Lerner": C.LERNER_NAMEN[v], "Median": ev.zahl(kz["median"]), "kleinster": ev.zahl(kz["min"]), "größter": ev.zahl(kz["max"]),
          "nahe der besten Regel": f"{kz['nahe']} von {kz['n']}", "g (Median)": ev.zahl(ev.verfehlt(z, kz["median"]), 2)}
         for v in C.LERNER for kz in [ev.kennzahlen(z, schritte, v)]],
        hide_index=True, width="stretch")
    st.caption(f"„Nahe“ heißt höchstens {ev.zahl(C.NAHE * ev.d_wert(z), 1)} unter der besten Regel (ein Zehntel dessen, was die Meldungen überhaupt wert sind). "
               "g: 0 = so gut wie Belief-optimal, 1 = so gut wie blind, über 1 = schlechter als blind.")
    st.markdown(T.LERNER_HINWEIS)
    with st.expander("Die gezeigte Regel als Tabelle"):
        st.dataframe(ev.regel_zeilen(P, k, inhalt, tabelle, welt), hide_index=True, width="stretch")
        st.caption("Nur die Gedächtnisinhalte, die beim Spielen dieser Regel vorkommen können. „Schritte“ = frühestens nach so vielen Schritten.")
    with st.expander("Selbst einen Lauf lernen lassen"):
        st.caption("Ein Lerner probiert live 30 000 Schritte (einige Sekunden), mit der für diese Welt und dieses Gedächtnis auf 200 000 Schritte "
                   "abgestimmten Einstellung (für 30 000 wurde nicht neu abgestimmt). Ein anderer Zufalls-Seed gibt einen anderen Lauf.")
        spalte1, spalte2 = st.columns(2)
        live_lerner = spalte1.selectbox("Lerner", C.LERNER, format_func=lambda v: C.LERNER_NAMEN[v], key="live_lerner")
        seed = int(spalte2.number_input("Zufalls-Seed", min_value=1, max_value=C.LIVE_SEED_MAX, value=1, step=1, key="live_seed"))
        if st.button("Lauf rechnen", key="live_knopf"):
            st.session_state["live_auftrag"] = (zelle1, live_lerner, seed)
        if st.session_state.get("live_auftrag") == (zelle1, live_lerner, seed):
            tab_live, wert_live = _lauf(zelle1, live_lerner, z["wahl"][live_lerner], seed)
            st.plotly_chart(build_live(z, z["laeufe"]["30000"][live_lerner]["ertrag"], wert_live, C.LERNER_NAMEN[live_lerner]), width="stretch", key="live_bild")
            st.markdown(f"Ertrag Ihres Laufs: **{ev.zahl(wert_live)}**. {ev.regel_satz(P, k, inhalt, tab_live, welt)}")

with reiter2:
    z2 = zellen[zelle2]
    st.markdown(T.ERKLAERUNG_ANTEIL)
    art, text = ev.verdict_anteil(z2, anteil, erste)
    getattr(st, art)(text)
    if ev.regler_wirkt(z2):
        st.plotly_chart(build_anteil(z2, anteil, erste), width="stretch", key=f"anteil_{zelle2}_{anteil}")
    else:
        st.markdown(f"Beste Regel dieses Gedächtnisses: {ev.zahl(z2['beste']['wert'])}. Ohne jede Meldung: {ev.zahl(z2['v_blind'])}.")
    st.dataframe([{"Anteil": f"{p} %", "Ziel des Lerners": ev.zahl(z2["grenz"]["anteile"][str(p)])} for p in C.ANTEILE], hide_index=True, width="content")
    st.caption("Das Ziel ist aus dem Modell berechnet (nicht gelernt), für 20 % bis 80 % vorgerechnet. Gleichmäßiges Probieren entspricht bei drei Aktionen je ein Drittel.")

st.subheader("🔬 Alle elf Kombinationen auf einen Blick")
zs = ev.zaehlung(daten)
st.info(f"Nach 200 000 Schritten liegt der jeweils beste der vier Lerner im Median höchstens 0,1·D unter der besten gefundenen Regel in "
        f"**{len(zs['bester'])} von {zs['gesamt']}** Kombinationen (ganz erreicht er sie in {len(zs['bester_ganz'])}), der zufällig probierende in "
        f"**{len(zs['zufall'])} von {zs['gesamt']}** (ganz in {len(zs['zufall_ganz'])}). D = Belief-optimaler Ertrag minus Ertrag ohne jede Meldung. "
        "Das beste Verfahren wird je Kombination nachträglich gewählt; die Einstellungen sind auf 200 000 Schritte abgestimmt.")
st.dataframe(
    [{"Welt und Gedächtnis": C.zellen_name(n), "beste Regel": ev.beste_text(zz), "Ziel bei zufälligem Probieren": ev.zahl(zz["grenz"]["selbst"]),
      "blind": ev.zahl(zz["v_blind"]), "bester im Median": ev.vorn_text(zz, 200_000),
      "im Median nahe (bis 0,1·D darunter)": ev.aufzaehlung([C.LERNER_NAMEN[v] for v in ev.lerner_die_erreichen(zz, 200_000)]) or "keiner",
      "davon ganz erreicht": ev.aufzaehlung([C.LERNER_NAMEN[v] for v in ev.lerner_die_ganz_erreichen(zz, 200_000)]) or "keiner"}
     for n, zz in zellen.items()],
    hide_index=True, width="stretch")

st.subheader("🚧 Wo die Annahmen enden")
st.markdown(T.GRENZEN)

with st.expander("Fachteil: Startfenster, Lerner, Handrechnung"):
    st.markdown(T.FACHTEIL_STARTFENSTER.format(github=T.GITHUB))
    st.markdown(T.FACHTEIL_GESCHENKT)
    st.dataframe(
        [{"Welt und Gedächtnis": C.zellen_name(n), "beste Regel": ev.beste_text(zz), "Präfix allein": ev.zahl(zz["praefix_allein"]["wert"]),
          "Ziel bei zufälligem Probieren (ohne Neustarts)": ev.zahl(zz["grenz"]["eigen"]),
          **{C.LERNER_NAMEN[v]: ev.zahl(ev.median(zz["eigen"]["ertrag_eigen"][v])) for v in C.LERNER}}
         for n, zz in zellen.items()],
        hide_index=True, width="stretch")
    st.markdown(T.FACHTEIL_LERNER)
    st.markdown(T.FACHTEIL_HAND)

with st.expander("📐 Mathematische Formulierung"):
    st.markdown(T.FORMELN_LESEHILFE)
    for formel in T.FORMELN:
        st.latex(formel)
    st.markdown(T.FORMELN_UNTERSCHRIFT)

st.markdown("---")
st.caption(T.FOOTER)
