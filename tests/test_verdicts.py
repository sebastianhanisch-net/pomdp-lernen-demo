"""Urteile und Sätze an handgesetzten Zeilen und Tabellen."""
import numpy as np
import pytest

import pml_constants as C
import pml_evaluation as ev
import pml_modell as md


def zeile(mediane, beste=10.0, ziel=-20.0, blind=-20.0, stern=20.0, anteile=None):
    """Handgesetzte Zelle: je Lerner 30 gleiche Läufe mit dem genannten Ertrag."""
    laeufe = {v: {"ertrag": [m] * 30, "tabellen": ["0"] * 30} for v, m in zip(C.LERNER, mediane)}
    return {"v_stern": stern, "v_blind": blind, "beste": {"wert": beste, "exakt": True}, "laeufe": {"200000": laeufe},
            "grenz": {"selbst": ziel, "anteile": anteile or {str(p): ziel for p in C.ANTEILE}}}


def test_schwelle_ist_ein_zehntel_des_wertes_der_meldungen():
    z = zeile([10, 10, 10, 10])
    assert ev.schwelle(z) == pytest.approx(10 - 0.1 * 40)
    assert ev.nahe(z, [6.0, 5.99, 10.0]) == 2


def test_alle_erreichen():
    art, text = ev.verdict_zelle(zeile([10, 10, 10, 10], ziel=10.0), 200_000)
    assert art == "success" and "Alle vier Lerner kommen im Median nahe" in text and "10,0" in text
    assert "höchstens 4,0 darunter" in text and "Alle vier erreichen sie im Median auch ganz." in text


def test_einige_erreichen():
    art, text = ev.verdict_zelle(zeile([10, 9, -20, -20]), 200_000)
    assert art == "info"
    assert "konstant und abnehmend" in text and "gleich dem Ergebnis ohne jede Meldung" in text and "−20,0" in text


def test_keiner_erreicht_und_keiner_ueber_blind():
    art, text = ev.verdict_zelle(zeile([-20, -20, -20, -20]), 200_000)
    assert art == "warning" and "Kein Lerner kommt im Median nahe" in text and "Keiner kommt im Median über" in text


def test_keiner_erreicht_aber_einige_ueber_blind():
    art, text = ev.verdict_zelle(zeile([-1.0, -20, -20, -20]), 200_000)
    assert art == "warning" and "Über dem Ergebnis ohne jede Meldung (−20,0) liegen im Median konstant." in text


def test_ziel_schlechter_oder_besser_als_blind():
    _, text = ev.verdict_zelle(zeile([10, 10, 10, -20], ziel=-30.0), 200_000)
    assert "schlechter als ohne jede Meldung" in text
    _, text = ev.verdict_zelle(zeile([10, 10, 10, -5], ziel=-5.0), 200_000)
    assert "besser als ohne jede Meldung" in text


def test_urteil_zum_anteil():
    z = zeile([0] * 4, ziel=5.0, anteile={str(p): v for p, v in zip(C.ANTEILE, [9.0, 5.0, 5.0, 5.0, 5.0, 1.0, 1.0])})
    assert ev.verdict_anteil(z, 20, "links")[0] == "success"
    assert ev.verdict_anteil(z, 70, "links")[0] == "warning"
    assert ev.verdict_anteil(z, 30, "links")[0] == "info" and "ändert sich nichts, bei anderen schon" in ev.verdict_anteil(z, 30, "links")[1]
    z = zeile([0] * 4, ziel=5.0)
    art, text = ev.verdict_anteil(z, 20, "hören")
    assert art == "info" and "Hier ändert sich nichts" in text and not ev.regler_wirkt(z)


def test_mittlerer_lauf_und_bester_lerner():
    z = zeile([1, 2, 3, 2.5])
    z["laeufe"]["200000"]["konstant"]["ertrag"] = [0, 1, 1, 5, 9] * 6
    assert z["laeufe"]["200000"]["konstant"]["ertrag"][ev.median_lauf(z, 200_000, "konstant")] == 1
    assert ev.bester_lerner(z, 200_000) == "optimistisch"
    assert ev.bester_lerner(zeile([3, 3, 3, 3]), 200_000) == "konstant"


def test_zahlen_deutsch():
    assert ev.zahl(-20.0) == "−20,0" and ev.zahl(-0.01) == "0,0" and ev.zahl(12.04406, 2) == "12,04"


def test_aufzaehlung():
    assert ev.aufzaehlung([]) == "" and ev.aufzaehlung(["a"]) == "a" and ev.aufzaehlung(["a", "b", "c"]) == "a, b und c"


# ---------------------------------------------------------------- Sätze aus Tabellen


def test_nur_hoeren_oeffnet_nie():
    P, inhalt, k = md.zelle("tiger85_O3")
    tabelle = np.zeros(md.fensterzahl(P, k, inhalt), int)
    assert ev.regel_satz(P, k, inhalt, tabelle, "tiger85") == "Die gezeigte Regel öffnet nie: sie hört immer weiter."


def test_oeffnen_nach_zwei_meldungen():
    """Tiger mit O 3: hören bis zwei Meldungen da sind, dann eine Tür."""
    P, inhalt, k = md.zelle("tiger85_O3")
    W = md.fensterzahl(P, k, inhalt)
    tabelle = np.zeros(W, int)
    for w in range(W):
        z = md.fenster_zeichen(P, k, inhalt, w)
        if len([x for x in z if x is not None]) >= 2:
            tabelle[w] = 2
    assert ev.regel_satz(P, k, inhalt, tabelle, "tiger85") == "Die gezeigte Regel öffnet frühestens nach 2 Meldungen."


def test_sofort_oeffnen_und_gang():
    P, inhalt, k = md.zelle("tiger85_O3")
    W = md.fensterzahl(P, k, inhalt)
    assert "bevor sie etwas gehört hat" in ev.regel_satz(P, k, inhalt, np.ones(W, int), "tiger85")
    P, inhalt, k = md.zelle("gang90_O3")
    W = md.fensterzahl(P, k, inhalt)
    assert ev.regel_satz(P, k, inhalt, np.ones(W, int), "gang90") == "Die gezeigte Regel liefert nie ab."
    assert ev.regel_satz(P, k, inhalt, np.full(W, 2), "gang90") == "Die gezeigte Regel liefert schon beim ersten Schritt ab."


def test_fenstertexte():
    P, inhalt, k = md.zelle("tiger85_O3")
    leer = md.fensterzahl(P, k, inhalt) - 1
    assert ev.fenster_text(P, k, inhalt, leer, "tiger85") == "– · – · –"
    P, inhalt, k = md.zelle("tiger85_AO2")
    erstes = md.weiter_tabelle(P, k, inhalt)[md.fensterzahl(P, k, inhalt) - 1, 0, 1]
    assert ev.fenster_text(P, k, inhalt, int(erstes), "tiger85") == "– · hören → rechts gehört"


def test_erreichte_fenster_beginnen_leer():
    P, inhalt, k = md.zelle("tiger85_O3")
    tabelle = np.zeros(md.fensterzahl(P, k, inhalt), int)
    s = ev.erreichte_fenster(P, k, inhalt, tabelle)
    assert min(s.values()) == 0 and max(s.values()) == 3 and len(s) == 1 + 2 + 4 + 8
    zeilen = ev.regel_zeilen(P, k, inhalt, tabelle, "tiger85")
    assert len(zeilen) == 15 and zeilen[0]["Schritte"] == 0 and {z["Aktion"] for z in zeilen} == {"hören"}


def test_nahe_und_ganz_werden_getrennt_genannt():
    _, text = ev.verdict_zelle(zeile([10, 9, -20, -20]), 200_000)
    assert "konstant und abnehmend" in text and "Ganz erreicht sie im Median nur: konstant." in text
    _, text = ev.verdict_zelle(zeile([9, 9, 9, 9], ziel=9.0), 200_000)
    assert "Ganz erreicht sie im Median keiner." in text


def test_gleichstand_an_der_spitze_wird_genannt():
    z = zeile([3, 3, 3, 3])
    assert ev.vorn(z, 200_000) == list(C.LERNER) and ev.vorn_text(z, 200_000) == "gleichauf: alle vier, 3,0"
    assert ev.vorn_satz(z, 200_000) == "mittlerer Lauf des Lerners „konstant“; im Median gleichauf mit abnehmend, optimistisch und zufällig"
    z = zeile([1, 3, 2.96, 0])
    assert ev.vorn_text(z, 200_000) == "gleichauf: abnehmend und optimistisch, 3,0"
    z = zeile([1, 3, 2.9, 0])
    assert ev.vorn_text(z, 200_000) == "abnehmend, 3,0"
    assert ev.vorn_satz(z, 200_000) == "mittlerer Lauf des Lerners „abnehmend“, der hier im Median vorn liegt"


def test_beste_regel_traegt_die_marke_gefunden():
    z = zeile([0] * 4)
    assert ev.beste_text(z) == "10,0"
    z["beste"]["exakt"] = False
    assert ev.beste_text(z) == "10,0 (gefunden)"
