"""Neu trainieren und gegen die gespeicherten Zahlen halten. Der Lerner mit konstanter Lernrate rechnet nur mit den Grundrechenarten, seine Tabellen
sind deshalb auf jeder Plattform bitgleich; die übrigen Lerner potenzieren (Lernrate 1 durch Besuche hoch ω) und werden nur grob geprüft."""
import numpy as np
import pytest

import pml_bewertung as bw
import pml_constants as C
import pml_lerner as ln
import pml_modell as md


@pytest.mark.slow
@pytest.mark.parametrize("zelle", ["tiger95_AO1", "tiger85_O3", "gang90_AO1"])
def test_konstanter_lerner_bei_30000_schritten_ist_bitgleich(daten, zelle):
    z = daten["zellen"][zelle]
    P, inhalt, k = md.zelle(zelle)
    cfg = ln.einstellung("konstant", z["wahl"]["konstant"], ln.optimum_schranke(P))
    tab, _ = ln.qlernen(P, k, inhalt, [cfg] * 5, list(range(5)), C.SEED_MESSEN, 30_000, {30_000})
    for i in range(5):
        assert bw.kodiere(tab[30_000][i]) == z["laeufe"]["30000"]["konstant"]["tabellen"][i]


@pytest.mark.slow
def test_zufaelliger_lerner_liegt_in_der_kleinen_welt_auf_dem_ziel(daten):
    z = daten["zellen"]["tiger95_AO1"]
    P, inhalt, k = md.zelle("tiger95_AO1")
    tabelle = ln.ein_lauf(P, k, inhalt, "zufällig", 0, seed=4711, schritte=30_000)
    assert bw.wert_tabellen(P, k, inhalt, tabelle[None])[0] == pytest.approx(z["grenz"]["selbst"], abs=1e-3)


@pytest.mark.slow
def test_abstimmung_waehlt_die_gespeicherte_einstellung(daten):
    """Die kleinste Zelle wird neu abgestimmt: die gewählten Einstellungen und die Mittel je Einstellung (Toleranz 0,5) stimmen."""
    import pml_vorrechnung as vr
    z = daten["zellen"]["tiger95_AO1"]
    P, inhalt, k = md.zelle("tiger95_AO1")
    wahl, mittel = vr.abstimmen(P, k, inhalt, True, lambda t: bw.wert_tabellen(P, k, inhalt, t))
    assert wahl["konstant"] == z["wahl"]["konstant"]
    assert np.array(mittel["konstant"]) == pytest.approx(np.array(z["abstimmen"]["konstant"]), abs=1e-3)
    for v in ("abnehmend", "optimistisch"):
        assert np.array(mittel[v]).max() == pytest.approx(max(z["abstimmen"][v]), abs=0.5)
