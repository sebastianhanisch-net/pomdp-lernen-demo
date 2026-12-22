"""Ränder: Permalink-Werte, kleinste und größte Fenster, leere Läufe, Gleichstände."""
import numpy as np
import pytest

import pml_bewertung as bw
import pml_constants as C
import pml_lerner as ln
import pml_modell as md
import pml_presets as P


def test_permalink_werte():
    assert P.lies_wert(None, C.ANTEILE) is None
    assert P.lies_wert("abc", C.ANTEILE) is None
    assert P.lies_wert("nan", C.ANTEILE) is None
    assert P.lies_wert("1e99", C.ANTEILE) is None
    assert P.lies_wert("25", C.ANTEILE) == 20 and P.lies_wert("26", C.ANTEILE) == 30 and P.lies_wert("-5", C.ANTEILE) == 20
    assert P.lies_wert("32,5", C.ANTEILE) == 30
    assert P.lies_wert("gang90_O3", C.ZELLEN) == "gang90_O3"
    assert P.lies_wert("Gang90_O3", C.ZELLEN) is None


def test_zellennamen_und_teile():
    assert C.teile_zelle("tiger85_AO2") == ("tiger85", "AO", 2)
    assert C.teile_zelle("gang90_O5") == ("gang90", "O", 5)
    assert len(C.ZELLEN) == 11 and len(set(C.ZELLEN)) == 11
    assert all(C.zellen_name(z) for z in C.ZELLEN)


@pytest.mark.parametrize("zelle", ["tiger95_AO1", "gang90_O5"])
def test_fenster_groesse_und_leerzeichen(zelle):
    P_, inhalt, k = md.zelle(zelle)
    W = md.fensterzahl(P_, k, inhalt)
    assert W == (md.basis(P_, inhalt) + 1) ** k
    leer = md.fenster_zeichen(P_, k, inhalt, W - 1)
    assert leer == [None] * k
    weiter = md.weiter_tabelle(P_, k, inhalt)
    assert weiter.shape == (W, P_.A, P_.O) and weiter.min() >= 0 and weiter.max() < W


def test_nach_einem_schritt_ist_genau_ein_zeichen_belegt():
    P_, inhalt, k = md.zelle("gang90_AO2")
    weiter = md.weiter_tabelle(P_, k, inhalt)
    w = weiter[md.fensterzahl(P_, k, inhalt) - 1, 2, 1]
    assert md.fenster_zeichen(P_, k, inhalt, int(w)) == [None, (2, 1)]


def test_null_schritte_keine_marke():
    P_ = md.welt("tiger85")
    tab, N = ln.qlernen(P_, 3, "O", [ln.einstellung("konstant")], [0], 1, 0, set())
    assert tab == {} and N.sum() == 0


def test_ein_schritt():
    P_ = md.welt("tiger85")
    tab, N = ln.qlernen(P_, 3, "O", [ln.einstellung("konstant")], [0], 1, 1, {1})
    assert N.sum() == 1 and tab[1].shape == (1, md.fensterzahl(P_, 3, "O"))


def test_besuche_zaehlen_alle_schritte():
    P_ = md.welt("gang90")
    cfg = [ln.einstellung("zufällig"), ln.einstellung("konstant", 1)]
    _, N = ln.qlernen(P_, 2, "AO", cfg, [0, 1], 7, 1234, set())
    assert N.sum(axis=(1, 2)).tolist() == [1234, 1234]


def test_gleichstand_bekommt_in_der_grenzpolitik_gleiche_anteile_und_aendert_den_wert_nicht():
    """Im Gang mit nur Meldungen hat die Grenzpolitik Gleichstände; drei zufällige Auflösungen ändern den Ertrag nicht."""
    P_, inhalt, k = md.zelle("gang90_O3")
    Q = bw.grenzpolitik(P_, k, inhalt)[0]
    m = Q >= Q.max(1, keepdims=True) - 1e-8
    assert (m.sum(1) > 1).any()
    wert, _ = bw.grenz_wert(P_, k, inhalt)
    for seed in (1, 2, 3):
        gen = np.random.default_rng(seed)
        tabelle = np.array([gen.choice(np.flatnonzero(z)) for z in m])
        assert bw.wert_tabellen(P_, k, inhalt, tabelle[None])[0] == pytest.approx(wert, abs=1e-6)


def test_kodierung_ist_umkehrbar():
    t = np.array([0, 2, 1, 1])
    assert bw.kodiere(t) == "0211" and np.array_equal(bw.entkodiere("0211"), t)


def test_anteil_verteilung():
    P_ = md.welt("gang90")
    s = bw.sigma_anteil(P_, 0.2)
    assert s.sum() == pytest.approx(1.0) and s[0] == pytest.approx(0.2) and s[1] == s[2] == pytest.approx(0.4)
