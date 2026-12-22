"""Orakel für den vektorisierten Lerner: eine schlichte Schleife mit reinen Python-Zahlen und eigenem SplitMix64 rechnet einen Lauf nach (bitgleich)."""
import numpy as np
import pytest

import pml_constants as C
import pml_lerner as ln
import pml_modell as md

MASKE = (1 << 64) - 1


def splitmix(seed, index):
    z = (seed + (index + 1) * 0x9E3779B97F4A7C15) & MASKE
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASKE
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASKE
    return z ^ (z >> 31)


def roh(seed, strom, lauf, zaehler):
    return splitmix(seed, (strom << 48) | (lauf << 32) | zaehler)


def uniform(seed, strom, lauf, zaehler):
    return (roh(seed, strom, lauf, zaehler) >> 11) / 2 ** 53


def ganzzahl(seed, strom, lauf, zaehler, n):
    return ((roh(seed, strom, lauf, zaehler) >> 32) * n) >> 32


def wahl(u, gewichte):
    summe, kum = sum(gewichte), 0.0
    for i, w in enumerate(gewichte):
        kum += w
        if u * summe < kum:
            return i
    return len(gewichte) - 1


def kumuliert(p):
    s, out = 0.0, []
    for x in p:
        s += float(x)
        out.append(s)
    return [x / out[-1] for x in out]


def wuerfle(u, cp):
    return sum(1 for c in cp if u >= c)


def schleife(P, k, inhalt, c, lauf, seed, schritte, neustarts):
    A, O = P.A, P.O
    B = (O if inhalt == "O" else A * O) + (1 if neustarts else 0)
    W = B ** k
    Q = [[c["q0"]] * A for _ in range(W)]
    N = [[0] * A for _ in range(W)]
    cT = [[kumuliert(P.T[a, s]) for s in range(P.S)] for a in range(A)]
    cZ = [[kumuliert(P.Z[a, s]) for s in range(P.S)] for a in range(A)]
    cb = kumuliert(P.b0)
    s = wahl(uniform(seed, ln.STROM_START, lauf, 0), [float(x) for x in P.b0])
    leer = W - 1 if neustarts else 0
    w = leer
    for t in range(schritte):
        hoechstwert = max(Q[w])
        kandidaten = [a for a in range(A) if Q[w][a] >= hoechstwert - 1e-12]
        pick = min(int(uniform(seed, 13, lauf, t) * len(kandidaten)), len(kandidaten) - 1)
        a = kandidaten[pick]
        if uniform(seed, 10, lauf, t) < c["eps"]:
            a = ganzzahl(seed, 11, lauf, t, A)
        ns = wuerfle(uniform(seed, 12, lauf, 2 * t), cT[a][s])
        o = wuerfle(uniform(seed, 12, lauf, 2 * t + 1), cZ[a][ns])
        z = o if inhalt == "O" else a * O + o
        wn = (w * B + z) % W
        ziel = float(P.R[s, a]) + C.GAMMA * max(Q[wn])
        N[w][a] += 1
        alpha = (1.0 + N[w][a]) ** (-c["omega"]) if c["omega"] > 0 else c["alpha"]
        Q[w][a] += alpha * (ziel - Q[w][a])
        s, w = ns, wn
        if neustarts and uniform(seed, ln.STROM_NEUSTART, lauf, t) < C.NEUSTART:
            u = uniform(seed, ln.STROM_NEUZUSTAND, lauf, t)
            s = min(sum(1 for x in cb if x <= u), P.S - 1)
            w = leer
    tabelle = []
    for v in range(W):
        hoechstwert = max(Q[v])
        kandidaten = [a for a in range(A) if Q[v][a] >= hoechstwert - 1e-12]
        u = uniform(seed, 14, lauf, schritte * 1000 + v)
        tabelle.append(kandidaten[min(int(u * len(kandidaten)), len(kandidaten) - 1)])
    return np.array(tabelle), np.array(N)


FAELLE = [("tiger85", 3, "O", "konstant", 0, True), ("tiger95", 1, "AO", "zufällig", 0, True), ("gang90", 2, "AO", "optimistisch", 1, True),
          ("gang90", 3, "O", "abnehmend", 2, True), ("tiger95", 3, "O", "konstant", 3, False)]


@pytest.mark.parametrize("welt,k,inhalt,lerner,nr,neustarts", FAELLE)
def test_vektorisierter_lerner_ist_bitgleich_mit_der_schleife(welt, k, inhalt, lerner, nr, neustarts):
    P = md.welt(welt)
    c = ln.einstellung(lerner, nr, ln.optimum_schranke(P))
    T = 2000
    # zwei Zeilen mit verschiedenem Lauf-Index, damit die Zeilen sich nicht gegenseitig beeinflussen
    tab, N = ln.qlernen(P, k, inhalt, [c, c], [2, 7], C.SEED_MESSEN, T, {T}, neustarts=neustarts)
    for zeile, lauf in enumerate((2, 7)):
        ref_tab, ref_N = schleife(P, k, inhalt, c, lauf, C.SEED_MESSEN, T, neustarts)
        assert np.array_equal(tab[T][zeile], ref_tab)
        assert np.array_equal(N[zeile], ref_N)


def test_gleicher_lauf_bekommt_in_jeder_einstellung_dieselben_zufallszahlen():
    """Gepaart: zwei identische Zeilen mit demselben Lauf-Index liefern dieselbe Tabelle."""
    P = md.welt("tiger85")
    c = ln.einstellung("konstant", 0)
    tab, _ = ln.qlernen(P, 3, "O", [c, c], [3, 3], 1234, 500, {500})
    assert np.array_equal(tab[500][0], tab[500][1])


def test_einstellungsgitter():
    assert [ln.anzahl_einstellungen(v) for v in C.LERNER] == [6, 6, 6, 1]
    assert ln.einstellung("konstant", 0) == {"alpha": 0.02, "omega": 0.0, "eps": 0.05, "q0": 0.0}
    assert ln.einstellung("abnehmend", 5) == {"alpha": 0.0, "omega": 1.0, "eps": 0.2, "q0": 0.0}
    assert ln.einstellung("optimistisch", 2, 200.0) == {"alpha": 0.1, "omega": 0.0, "eps": 0.05, "q0": 200.0}
    assert ln.optimum_schranke(md.welt("tiger85")) == pytest.approx(200.0)
