"""Tabellen-Q-Learning auf dem Gedächtnisfenster, vektorisiert über viele Zeilen (Einstellung x Lauf), ohne Kenntnis des Modells.

Der Lerner sieht nur seine eigenen Aktionen, die Meldungen und die Belohnung. Er führt eine Tabelle Q[Fenster, Aktion] und wählt meist die beste bekannte
Aktion (ε-gierig; "zufällig": ε = 1). Mit Neustarts wird nach jedem Schritt mit Wahrscheinlichkeit 1 - γ zurück auf den Start-Belief und ein leeres Fenster
gesetzt; die kurzen Vorgeschichten ("noch nicht belegt") lernt er damit selbst.

Zufall nur SplitMix64 (rw_rng): jede Zahl hängt von (Zufalls-Seed, Strom, Lauf, Schritt) ab. Derselbe Lauf-Index bekommt in jeder Einstellung dieselben
Zahlen (gepaarter Vergleich). Unter den Aktionen mit höchstem Q (Rand 1e-12) zieht ein eigener Strom.
"""
import numpy as np

import pml_constants as C
import pml_modell as md
import rw_rng as rng

STROM_START = 61
STROM_NEUSTART = 62
STROM_NEUZUSTAND = 63
BLOCK = 4096
GLEICH = 1e-12


def einstellung(lerner, nr=0, optimum_schranke=200.0):
    """Einstellung Nummer nr eines Lerners (Gitter mit 6 Einstellungen; "zufällig" hat eine). optimum_schranke: Startwert des optimistischen Lerners."""
    if lerner == "konstant":
        return [dict(alpha=a, omega=0.0, eps=e, q0=0.0) for a in C.ALPHAS for e in C.EPS_WAHL][nr]
    if lerner == "abnehmend":
        return [dict(alpha=0.0, omega=om, eps=e, q0=0.0) for om in C.OMEGAS for e in C.EPS_WAHL][nr]
    if lerner == "optimistisch":
        return [dict(alpha=a, omega=0.0, eps=e, q0=optimum_schranke) for a in C.ALPHAS for e in C.EPS_WAHL][nr]
    if lerner == "zufällig":
        assert nr == 0
        return dict(alpha=0.0, omega=1.0, eps=1.0, q0=0.0)
    raise KeyError(lerner)


def anzahl_einstellungen(lerner):
    return 1 if lerner == "zufällig" else 6


def optimum_schranke(P):
    """Startwert des optimistischen Lerners: größte Belohnung / (1 - γ)."""
    return float(P.R.max() / (1 - C.GAMMA))


def einstellung_text(c):
    regel = f"Exponent {c['omega']}" if c["omega"] else f"Lernrate {c['alpha']}"
    return f"{regel}, ε {c['eps']}, Q0 {c['q0']:.0f}".replace(".", ",")


def qlernen(P, k, inhalt, cfg, lauf, seed, schritte, marken, neustarts=True):
    """cfg: je Zeile dict(alpha, omega, eps, q0); omega > 0: Lernrate (1 + Besuche)^-omega, sonst konstant alpha. lauf: je Zeile der Lauf-Index.
    Gibt ({Marke: Tabellen (Zeilen, Fenster) der gewählten Aktion}, Besuche (Zeilen, Fenster, A))."""
    O, A = P.O, P.A
    B = md.basis(P, inhalt) + (1 if neustarts else 0)
    W = B ** k
    R = len(cfg)
    lauf = np.asarray(lauf)
    nl = int(lauf.max()) + 1
    L = np.arange(nl)
    alpha = np.array([c["alpha"] for c in cfg], float)
    omega = np.array([c["omega"] for c in cfg], float)
    eps = np.array([c["eps"] for c in cfg], float)
    q0 = np.array([c["q0"] for c in cfg], float)
    Q = np.repeat(q0, W * A).copy()
    N = np.zeros(R * W * A, np.int64)
    werte_omega = np.unique(omega)
    nmax = schritte + 2
    tab_alpha = np.ones((len(werte_omega), nmax))
    for i, x in enumerate(werte_omega):
        if x > 0:
            tab_alpha[i] = (1.0 + np.arange(nmax)) ** (-x)
    ab = np.searchsorted(werte_omega, omega) * nmax
    tab_flach = tab_alpha.reshape(-1)
    faellt = omega > 0
    hat_abfall = bool(faellt.any())
    s0 = rng.auswahl(seed, STROM_START, L, 0, np.tile(P.b0, (nl, 1)))
    s = s0[lauf].copy()
    w_leer = W - 1 if neustarts else 0
    w = np.full(R, w_leer)
    cT = np.cumsum(P.T, axis=2)
    cT /= cT[..., -1:]
    cZ = np.cumsum(P.Z, axis=2)
    cZ /= cZ[..., -1:]
    cb = np.cumsum(P.b0)
    cb /= cb[-1]
    zeilen = np.arange(R)
    basis_zeile = zeilen * W
    spalten = np.arange(A)[None, :]
    tabellen = {}
    for t in range(schritte):
        i = t % BLOCK
        if i == 0:
            ts = np.arange(t, min(t + BLOCK, schritte))
            U1 = rng.uniform(seed, rng.STROM_ERKUNDEN, L[:, None], ts[None, :])[lauf].T
            U2 = rng.uniform(seed, rng.STROM_TIEBREAK, L[:, None], ts[None, :])[lauf].T
            UA = rng.ganzzahl(seed, rng.STROM_ZUFALLSAKTION, L[:, None], ts[None, :], A)[lauf].T
            US = rng.uniform(seed, rng.STROM_RUTSCHEN, L[:, None], 2 * ts[None, :])[lauf].T
            UO = rng.uniform(seed, rng.STROM_RUTSCHEN, L[:, None], 2 * ts[None, :] + 1)[lauf].T
            if neustarts:
                UN = rng.uniform(seed, STROM_NEUSTART, L[:, None], ts[None, :])[lauf].T
                UZ = rng.uniform(seed, STROM_NEUZUSTAND, L[:, None], ts[None, :])[lauf].T
        zw = (basis_zeile + w) * A
        qa = Q.take(zw[:, None] + spalten)
        cs = np.cumsum(qa >= qa.max(1)[:, None] - GLEICH, axis=1)
        pick = np.minimum((U2[i] * cs[:, -1]).astype(int), cs[:, -1] - 1)
        a = np.where(U1[i] < eps, UA[i], (cs <= pick[:, None]).sum(1))
        ns = (US[i][:, None] >= cT[a, s]).sum(1)
        o = (UO[i][:, None] >= cZ[a, ns]).sum(1)
        z = o if inhalt == "O" else a * O + o
        wn = (w * B + z) % W
        zn = (basis_zeile + wn) * A
        ziel = P.R[s, a] + C.GAMMA * Q.take(zn[:, None] + spalten).max(1)
        j = zw + a
        if hat_abfall:
            n = N[j] + 1
            N[j] = n
            al = np.where(faellt, tab_flach.take(ab + n), alpha)
        else:
            N[j] += 1
            al = alpha
        Q[j] += al * (ziel - qa[zeilen, a])
        s, w = ns, wn
        if neustarts:
            neu = UN[i] < C.NEUSTART
            if neu.any():
                s = np.where(neu, np.minimum((cb[None, :] <= UZ[i][:, None]).sum(1), P.S - 1), s)
                w = np.where(neu, w_leer, w)
        if (t + 1) in marken:
            tabellen[t + 1] = gierige_tabelle(Q.reshape(R, W, A), seed, L, lauf, t + 1)
    return tabellen, N.reshape(R, W, A)


def gierige_tabelle(Q, seed, L, lauf, schritt):
    """Aktion je Fenster aus Q (Zeilen, Fenster, A); Gleichstand (Rand 1e-12) zieht ein eigener Strom (je Lauf, Schrittmarke und Fenster)."""
    W = Q.shape[1]
    m = Q >= Q.max(2, keepdims=True) - GLEICH
    cs = np.cumsum(m, axis=2)
    u = rng.uniform(seed, rng.STROM_TIEBREAK + 1, L[:, None], schritt * 1000 + np.arange(W)[None, :])[lauf]
    pick = np.minimum((u * cs[:, :, -1]).astype(int), cs[:, :, -1] - 1)
    return (cs <= pick[:, :, None]).sum(2)


def ein_lauf(P, k, inhalt, lerner, nr, seed, schritte=C.LIVE_SCHRITTE):
    """Ein einzelner Lerner (Lauf-Index 0 des Zufalls-Seeds): Tabelle nach `schritte` Schritten."""
    cfg = einstellung(lerner, nr, optimum_schranke(P))
    tabellen, _ = qlernen(P, k, inhalt, [cfg], [0], seed, schritte, {schritte})
    return tabellen[schritte][0]
