"""Eigenschaften der vorgerechneten Tabelle: Schranken, Nachrechnen aus den gespeicherten Tabellen, Grenzpolitik."""
import numpy as np
import pytest

import pml_bewertung as bw
import pml_constants as C
import pml_evaluation as ev
import pml_modell as md
import rw_pomdp as M


def test_alle_elf_zellen_sind_da(daten):
    assert tuple(daten["zellen"]) == C.ZELLEN
    assert daten["seed_abstimmen"] == C.SEED_ABSTIMMEN and daten["seed_messen"] == C.SEED_MESSEN
    for z in daten["zellen"].values():
        assert set(z["laeufe"]) == {str(n) for n in C.SCHRITTE_MARKEN}
        for marke in z["laeufe"].values():
            assert set(marke) == set(C.LERNER)
            assert all(len(v["ertrag"]) == 30 and len(v["tabellen"]) == 30 for v in marke.values())
        assert set(z["grenz"]["anteile"]) == {str(p) for p in C.ANTEILE}


@pytest.mark.slow
@pytest.mark.parametrize("zelle", C.ZELLEN)
def test_jede_gespeicherte_tabelle_ergibt_ihren_ertrag(daten, zelle):
    z = daten["zellen"][zelle]
    P, inhalt, k = md.zelle(zelle)
    W = md.fensterzahl(P, k, inhalt)
    for marke, lerner in z["laeufe"].items():
        for name, eintrag in lerner.items():
            tabellen = np.array([bw.entkodiere(t) for t in eintrag["tabellen"]])
            assert tabellen.shape == (30, W) and tabellen.max() < P.A
            assert bw.wert_tabellen(P, k, inhalt, tabellen) == pytest.approx(eintrag["ertrag"], abs=1e-4), (marke, name)
    for name, texte in z["eigen"]["tabellen"].items():
        tabellen = np.array([bw.entkodiere(t) for t in texte])
        assert tabellen.shape == (30, md.basis(P, inhalt) ** k) and tabellen.max() < P.A
        for start in ("eigen", "null"):
            assert bw.wert_start(P, k, inhalt, tabellen, start) == pytest.approx(z["eigen"]["ertrag_" + start][name], abs=1e-4), (start, name)


@pytest.mark.parametrize("zelle", C.ZELLEN)
def test_schranken(daten, zelle):
    z = daten["zellen"][zelle]
    v_stern, v_blind = z["v_stern"], z["v_blind"]
    assert v_stern > v_blind + 1
    assert v_blind - 1e-6 <= v_stern
    werte = [e for m in z["laeufe"].values() for v in m.values() for e in v["ertrag"]]
    assert max(werte) <= v_stern + 1e-3
    assert z["beste"]["wert"] <= v_stern + 1e-3 and z["grenz"]["selbst"] <= v_stern + 1e-3
    if z["beste"]["exakt"]:
        assert max(werte) <= z["beste"]["wert"] + 1e-4
        assert z["grenz"]["selbst"] <= z["beste"]["wert"] + 1e-4


@pytest.mark.parametrize("zelle", C.ZELLEN)
def test_beste_regel_aus_der_gespeicherten_belegung(daten, zelle):
    z = daten["zellen"][zelle]
    P, inhalt, k = md.zelle(zelle)
    voll = bw.entkodiere(z["beste"]["voll"])
    assert bw.wert_start(P, k, inhalt, voll[None], "eigen")[0] == pytest.approx(z["beste"]["wert"], abs=1e-4)


@pytest.mark.parametrize("zelle", ["tiger85_O3", "tiger95_AO2", "gang90_AO2", "gang90_O3"])
def test_grenzpolitik_erfuellt_die_bellman_gleichung_und_nu_summiert_zu_eins(zelle):
    P, inhalt, k = md.zelle(zelle)
    Q, nu, pbar, rbar = bw.grenzpolitik(P, k, inhalt)
    assert nu.sum() == pytest.approx(1.0, abs=1e-8) and nu.min() >= -1e-12
    weiter = md.weiter_tabelle(P, k, inhalt)
    assert np.abs(Q - (rbar + C.GAMMA * (pbar * Q.max(1)[weiter]).sum(2))).max() < 1e-9
    erreicht = nu > 1e-12
    assert pbar[erreicht].sum(2) == pytest.approx(1.0, abs=1e-8)


@pytest.mark.parametrize("zelle", C.ZELLEN)
def test_grenzwerte_der_tabelle_passen(daten, zelle):
    z = daten["zellen"][zelle]
    P, inhalt, k = md.zelle(zelle)
    wert, gleich = bw.grenz_wert(P, k, inhalt)
    assert wert == pytest.approx(z["grenz"]["selbst"], abs=1e-3)
    assert gleich >= 0
    for p in (20, 80):
        w, _ = bw.grenz_wert(P, k, inhalt, bw.sigma_anteil(P, p / 100))
        assert w == pytest.approx(z["grenz"]["anteile"][str(p)], abs=1e-3)


def test_zufaelliger_lerner_waehlt_in_der_kleinen_welt_die_aktionen_der_grenzpolitik(daten):
    """Tiger 0,95 mit "Meldung und Aktion": alle 30 Läufe wählen in jedem erreichbaren Fenster eine Aktion der Grenzpolitik (nicht: dieselben Q-Werte)."""
    z = daten["zellen"]["tiger95_AO1"]
    P, inhalt, k = md.zelle("tiger95_AO1")
    Q = bw.grenzpolitik(P, k, inhalt)[0]
    erlaubt = Q >= Q.max(1, keepdims=True) - 1e-8
    eintrag = z["laeufe"]["200000"]["zufällig"]
    for text in eintrag["tabellen"]:
        tabelle = bw.entkodiere(text)
        fenster = list(ev.erreichte_fenster(P, k, inhalt, tabelle))
        assert len(fenster) > 1 and all(erlaubt[w, tabelle[w]] for w in fenster)
    assert np.allclose(eintrag["ertrag"], z["grenz"]["selbst"], rtol=0, atol=1e-3)


def test_eigen_vergleich_ist_nie_unter_dem_praefix_ausser_beim_lernen(daten):
    """Die Spalte "Ziel zufällig" mit geschenktem Anfang ist ein Ertrag derselben Politikklasse, also höchstens die beste exakte Regel."""
    for zelle, z in daten["zellen"].items():
        if z["beste"]["exakt"]:
            assert z["grenz"]["eigen"] <= z["beste"]["wert"] + 1e-4, zelle
            assert z["praefix_allein"]["wert"] <= z["beste"]["wert"] + 1e-4, zelle
            for e in z["eigen"]["ertrag_eigen"].values():
                assert max(e) <= z["beste"]["wert"] + 1e-4, zelle


def test_werte_der_welten(daten):
    for zelle, z in daten["zellen"].items():
        P, _, _ = md.zelle(zelle)
        welt = C.teile_zelle(zelle)[0]
        erwartet = {"tiger85": 19.371, "tiger95": 43.151, "gang90": 34.064}[welt]
        assert z["v_stern"] == pytest.approx(erwartet, abs=2e-3)
        assert z["v_blind"] == pytest.approx(17.731 if welt == "gang90" else -20.0, abs=2e-3)
    assert M.wert_blind(md.welt("tiger85")) == pytest.approx(-20.0, abs=2e-3)
