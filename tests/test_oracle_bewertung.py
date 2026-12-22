"""Orakel für die Bewertung: eigene Rechnung über (Zustand, Fenster) ohne die Regler-Rechnung des Kerns, eigene Grenzpolitik (Potenzmethode),
Vollaufzählung der Regeln mit geschenktem Anfang."""
import itertools

import numpy as np
import pytest

import pml_bewertung as bw
import pml_constants as C
import pml_modell as md


def fenster_folge(P, k, inhalt, neustarts):
    """weiter[w][a][o] ohne die Tabelle aus pml_modell: über Zeichenlisten."""
    B = (P.O if inhalt == "O" else P.A * P.O) + (1 if neustarts else 0)
    woerter = list(itertools.product(range(B), repeat=k))
    nummer = {w: i for i, w in enumerate(woerter)}
    return [[[nummer[w[1:] + ((o if inhalt == "O" else a * P.O + o),)] for o in range(P.O)] for a in range(P.A)] for w in woerter]


def wert_eigene_rechnung(P, pi, weiter, start, iterationen=600):
    """Wert per Iteration V(s, w) = r(s, w) + gamma * Summe über Zustand und Meldung (kein Gleichungssystem)."""
    W, S = len(weiter), P.S
    V = np.zeros((S, W))
    w_idx = np.array(weiter)                      # (W, A, O)
    for _ in range(iterationen):
        Vn = pi.T * 0.0
        Vn = np.zeros((S, W))
        for a in range(P.A):
            r = P.R[:, a][:, None] * pi[:, a][None, :]
            Vn += r
            for o in range(P.O):
                nach = P.T[a] * P.Z[a][:, o][None, :]                   # (s, s')
                Vn += C.GAMMA * (nach @ V[:, w_idx[:, a, o]]) * pi[:, a][None, :]
        V = Vn
    return float(P.b0 @ V[:, start])


@pytest.mark.parametrize("zelle", ["tiger85_O3", "tiger95_AO1", "gang90_AO1", "gang90_O3"])
def test_ertrag_einer_tabelle_gegen_eigene_iteration(zelle):
    P, inhalt, k = md.zelle(zelle)
    weiter = fenster_folge(P, k, inhalt, True)
    W = len(weiter)
    for nr in range(3):
        tabelle = (np.arange(W) * 7 + nr * 3) % P.A
        pi = np.eye(P.A)[tabelle]
        assert wert_eigene_rechnung(P, pi, weiter, W - 1) == pytest.approx(float(bw.wert_tabellen(P, k, inhalt, tabelle[None])[0]), abs=1e-6)


def grenze_eigene(P, k, inhalt, sigma, neustart):
    """Grenzpolitik mit Potenzmethode statt lstsq und eigener Wertiteration."""
    weiter = fenster_folge(P, k, inhalt, neustart > 0)
    W, S = len(weiter), P.S
    Mk = np.zeros((W * S, W * S))
    for w in range(W):
        for s in range(S):
            for a in range(P.A):
                for s2 in range(S):
                    for o in range(P.O):
                        p = sigma[a] * P.T[a, s, s2] * P.Z[a, s2, o] * (1 - neustart)
                        Mk[w * S + s, weiter[w][a][o] * S + s2] += p
            if neustart > 0:
                for s2 in range(S):
                    Mk[w * S + s, (W - 1) * S + s2] += neustart * P.b0[s2]
    rho = np.full(W * S, 1.0 / (W * S))
    for _ in range(3000):
        rho = 0.5 * rho + 0.5 * (rho @ Mk)            # gedämpft, damit keine Periode stört
    rho = rho.reshape(W, S)
    Q = np.zeros((W, P.A))
    for _ in range(600):
        Qn = np.zeros((W, P.A))
        for w in range(W):
            if rho[w].sum() <= 1e-14:
                continue
            bed = rho[w] / rho[w].sum()
            for a in range(P.A):
                wert = float(bed @ P.R[:, a])
                for o in range(P.O):
                    po = float((bed @ P.T[a]) @ P.Z[a][:, o])
                    wert += C.GAMMA * po * Q[weiter[w][a][o]].max()
                Qn[w, a] = wert
        Q = Qn
    return Q, rho.sum(1)


@pytest.mark.parametrize("zelle,anteil", [("tiger95_AO1", None), ("gang90_AO1", None), ("gang90_AO1", 50), ("tiger85_O3", None), ("gang90_AO2", 20)])
def test_grenzpolitik_gegen_eigene_rechnung(zelle, anteil):
    P, inhalt, k = md.zelle(zelle)
    sigma = np.full(P.A, 1 / P.A) if anteil is None else bw.sigma_anteil(P, anteil / 100)
    Q, nu = grenze_eigene(P, k, inhalt, sigma, C.NEUSTART)
    weiter = fenster_folge(P, k, inhalt, True)
    m = Q >= Q.max(1, keepdims=True) - 1e-8
    pi = m / m.sum(1, keepdims=True)
    mein = wert_eigene_rechnung(P, pi, weiter, len(weiter) - 1)
    wert, _ = bw.grenz_wert(P, k, inhalt, None if anteil is None else sigma)
    assert mein == pytest.approx(wert, abs=1e-4)


def test_beste_regel_mit_geschenktem_anfang_gegen_vollaufzaehlung():
    """Tiger 0,95 und Gang, Gedächtnis "Meldung und Aktion": alle Belegungen von erster Aktion und Fenstern (3^7)."""
    for zelle in ("tiger95_AO1", "gang90_AO1"):
        P, inhalt, k = md.zelle(zelle)
        weiter = fenster_folge(P, k, inhalt, False)          # 6 volle Fenster
        B = P.A * P.O
        knoten = [[[1 + weiter[0][a][o] for o in range(P.O)] for a in range(P.A)]]          # Anfangsknoten ohne Meldung
        knoten += [[[1 + weiter[w][a][o] for o in range(P.O)] for a in range(P.A)] for w in range(B)]
        w_idx = np.array(knoten)
        belegungen = np.array(list(itertools.product(range(P.A), repeat=1 + B)))
        n, W, S = len(belegungen), 1 + B, P.S
        V = np.zeros((n, S, W))
        for _ in range(400):
            Vn = np.zeros((n, S, W))
            for a in range(P.A):
                pi = (belegungen == a)[:, None, :]
                Vn += pi * P.R[:, a][None, :, None]
                for o in range(P.O):
                    nach = P.T[a] * P.Z[a][:, o][None, :]
                    Vn += C.GAMMA * pi * np.einsum("st,ntw->nsw", nach, V[:, :, w_idx[:, a, o]])
            V = Vn
        bester = float((P.b0 @ V[:, :, 0].T).max())
        import rw_pomdp as M
        klasse = bw.beste_klasse(P, k, inhalt, M.loese(P))
        assert klasse.exakt
        assert klasse.wert == pytest.approx(bester, abs=1e-6)


def test_praefix_allein_ist_hoechstens_die_beste_regel():
    for zelle in ("tiger85_O3", "tiger95_O3", "gang90_O3"):
        P, inhalt, k = md.zelle(zelle)
        wert, aktion = bw.praefix_allein(P, k, inhalt)
        assert 0 <= aktion < P.A
        assert wert >= bw.wert_start(P, k, inhalt, np.full((1, md.basis(P, inhalt) ** k), aktion), "eigen")[0] - 1e-9
