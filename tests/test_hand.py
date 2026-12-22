"""Handrechnung: Tiger, Gedächtnis "letzte Meldung und eigene Aktion", gleich oft probiert.

Aus Symmetrie gibt es nur zwei Lagen: N (gerade geöffnet, die Meldung sagt nichts) und H (gerade gehört, eine Tür passt zum Gehörten):
    V_N = max(-1 + g V_H, -45 + g V_N)          hören oder blind öffnen (0,5 * 10 + 0,5 * (-100) = -45)
    V_H = max(-1 + g V_H, (110 q - 100) + g V_N, (10 - 110 q) + g V_N)
Die Erwartungswerte stehen als Brüche da und werden hier nachgerechnet.
"""
from fractions import Fraction as Fr

import numpy as np
import pytest

import pml_bewertung as bw
import rw_pomdp as M

G = Fr(19, 20)


def hand(q):
    vh = (110 * q - 100 - G) / (1 - G ** 2)
    vn = -1 + G * vh
    if vh < -20:                      # Öffnen lohnt nicht: nur hören
        vh = vn = Fr(-20)
    return vn, vh


@pytest.mark.parametrize("q", [Fr(85, 100), Fr(95, 100), Fr(99, 100)])
def test_die_bellman_gleichungen_der_hand_sind_erfuellt(q):
    vn, vh = hand(q)
    assert vn == max(-1 + G * vh, -45 + G * vn)
    assert vh == max(-1 + G * vh, 110 * q - 100 + G * vn, 10 - 110 * q + G * vn)


def test_die_zahlen_der_hand():
    vn, vh = hand(Fr(95, 100))
    assert float(vh) == pytest.approx(36.41, abs=0.005) and float(vn) == pytest.approx(33.59, abs=0.005)
    assert hand(Fr(85, 100)) == (-20, -20)
    assert (110 * Fr(9, 10) - 100 - G) / (1 - G ** 2) >= -20 > (110 * Fr(89, 100) - 100 - G) / (1 - G ** 2)


@pytest.mark.parametrize("q", [0.85, 0.95, 0.99])
def test_grenzpolitik_ergibt_die_handwerte(q):
    P = M.tiger(q)
    Q = bw.grenzpolitik(P, 1, "AO", neustart=0.0)[0]
    V = Q.max(1)
    vn, vh = hand(Fr(int(round(q * 100)), 100))
    assert np.abs(V[:2] - float(vh)).max() < 1e-8          # nach hören (links oder rechts gehört)
    assert np.abs(V[2:] - float(vn)).max() < 1e-8          # nach links bzw. rechts geöffnet


def test_grenzpolitik_ab_dem_start_ist_die_beste_regel_des_gedaechtnisses():
    P = M.tiger(0.95)
    tabelle = bw.grenzpolitik(P, 1, "AO", neustart=0.0)[0].argmax(1)
    assert bw.wert_start(P, 1, "AO", tabelle[None], "eigen")[0] == pytest.approx(M.beste_fenster(P, 1, inhalt="AO").wert, abs=1e-8)


def test_nur_hoeren_ist_minus_zwanzig():
    # -1 + 0,95 * (-20) = -20
    assert -1 + G * -20 == -20


def test_bei_gehoer_0_9_ist_oeffnen_genau_gleichauf():
    q = Fr(9, 10)
    assert 110 * q - 100 == -1                                  # Öffnen nach einem Hinweis bringt dann so viel wie Hören
    assert hand(q) == (-20, -20)
    assert hand(Fr(91, 100))[1] > -20
