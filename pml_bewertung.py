"""Exakte Bewertung ohne Stichproben: Ertrag gelernter Tabellen, beste Regel eines Gedächtnisses, Grenzpolitik bei zufälligem Probieren.

Alle Erträge sind abgezinste Summen (γ = 0,95) ab dem Start-Belief; eine Tabelle ist ein Regler mit den Fenstern als Knoten.

Startfenster (solange noch keine k Zeichen da sind):
  "selbst gelernt": das leere Fenster mit Leerzeichen; der Lerner hat die kurzen Vorgeschichten selbst gelernt (mit Neustarts).
  "eigen": die kurzen Vorgeschichten bekommen die optimale Aktion, mit Wissen über das Modell (geschenkter Anfang).
  "null": mit dem Zeichen 0 aufgefüllt.
"""
import numpy as np

import pml_constants as C
import pml_modell as md
import rw_pomdp as M

_KLASSE = {}


def wert_tabellen(P, k, inhalt, tabellen):
    """Ertrag je deterministischer Tabelle (n, Fenster mit Leerzeichen), Start im leeren Fenster."""
    weiter = md.weiter_tabelle(P, k, inhalt)
    eins = np.eye(P.A)
    W = len(weiter)
    return np.array([M.wert_regler(P, M.Regler(eins[t], weiter, W - 1)) for t in np.asarray(tabellen, int)])


def wert_anteile(P, k, inhalt, pi):
    """Ertrag einer Politik mit Wahrscheinlichkeiten pi (Fenster mit Leerzeichen, A)."""
    weiter = md.weiter_tabelle(P, k, inhalt)
    return float(M.wert_regler(P, M.Regler(pi, weiter, len(weiter) - 1)))


def wert_start(P, k, inhalt, tabellen, start):
    """Ertrag von Tabellen über die vollen Fenster (ohne Leerzeichen) mit Startfenster "eigen" oder "null" (Rechnung des gemeinsamen Kerns)."""
    tabellen = np.asarray(tabellen, int)
    B = md.basis(P, inhalt)
    block = max(1, min(4_000_000 // (B ** k * P.S) ** 2, 2_000_000 // (P.A * P.O) ** k))
    return np.concatenate([M._fenster_werte(P, k, inhalt, start, tabellen[i:i + block], None, C.GAMMA)[0] for i in range(0, len(tabellen), block)])


def praefix_allein(P, k, inhalt):
    """Nur der geschenkte Anfang: kurze Vorgeschichten optimal, in allen vollen Fenstern dieselbe feste Aktion (die beste). Gibt (Ertrag, Aktion)."""
    W = md.basis(P, inhalt) ** k
    tabs = np.repeat(np.arange(P.A)[:, None], W, axis=1)
    w = wert_start(P, k, inhalt, tabs, "eigen")
    return float(w.max()), int(w.argmax())


def grenzpolitik(P, k, inhalt, sigma=None, neustart=C.NEUSTART, tol=1e-12):
    """Grenzwert des Fenster-Q-Learnings bei fester zufälliger Erkundung (Verteilung sigma, Voreinstellung gleichverteilt) und Lernrate 1/Besuche:
    Q* einer Ersatz-MDP auf den Fenstern, in der je Fenster der Zustand die stationäre Verteilung unter dieser Erkundung hat (eng verwandt mit
    Kara/Yüksel 2023, die Rechnung hier ist eine eigene Übertragung). neustart > 0: mit Leerzeichen und Neustart wie im Lerner.
    Gibt (Q (W, A), nu (W,), pbar (W, A, O), rbar (W, A)); nu ist die stationäre Verteilung der Fenster."""
    mit_leer = neustart > 0
    weiter = md.weiter_tabelle(P, k, inhalt, neustarts=mit_leer)
    W, S = len(weiter), P.S
    sigma = np.full(P.A, 1.0 / P.A) if sigma is None else np.asarray(sigma, float)
    Mk = np.zeros((W, S, W, S))
    for w in range(W):
        for a in range(P.A):
            for o in range(P.O):
                Mk[w, :, weiter[w, a, o], :] += sigma[a] * P.M[a, o] * (1.0 - neustart)
        if mit_leer:
            Mk[w, :, W - 1, :] += neustart * P.b0[None, :]
    Mk = Mk.reshape(W * S, W * S)
    A_ = np.vstack([np.eye(W * S) - Mk.T, np.ones((1, W * S))])
    rhs = np.zeros(W * S + 1)
    rhs[-1] = 1.0
    rho = np.linalg.lstsq(A_, rhs, rcond=None)[0].reshape(W, S)
    rho = np.clip(rho, 0, None)
    nu = rho.sum(1)
    bed = rho / np.where(nu > 1e-14, nu, 1.0)[:, None]
    rbar = bed @ P.R
    pbar = np.einsum("ws,aost->wao", bed, P.M)
    Q = np.zeros((W, P.A))
    for _ in range(100_000):
        V = Q.max(1)
        Qn = rbar + C.GAMMA * (pbar * V[weiter]).sum(2)
        if np.abs(Qn - Q).max() <= tol:
            return Qn, nu, pbar, rbar
        Q = Qn
    raise M.Grenze("Wertiteration der Grenzpolitik nicht fertig")


def grenz_wert(P, k, inhalt, sigma=None):
    """Ertrag der Grenzpolitik (Protokoll "selbst gelernt"), Gleichstände mit gleichen Anteilen. Gibt (Ertrag, erreichte Fenster mit Gleichstand)."""
    Q, nu, _, _ = grenzpolitik(P, k, inhalt, sigma=sigma)
    gleich = int(((Q >= Q.max(1, keepdims=True) - 1e-8).sum(1) > 1)[nu > 1e-12].sum())
    return wert_anteile(P, k, inhalt, M.gleich_anteile(Q, 1e-8)), gleich


def sigma_anteil(P, anteil):
    """Erkundung mit Anteil `anteil` (0 bis 1) für die erste Aktion, der Rest gleich auf die übrigen."""
    sigma = np.full(P.A, (1.0 - anteil) / (P.A - 1))
    sigma[0] = anteil
    return sigma


def grenz_tabelle_voll(P, k, inhalt):
    """Grenzpolitik ohne Neustarts als Tabelle über die vollen Fenster (Gleichstand: erste Aktion), für den Vergleich mit Startfenster eigen."""
    Q = grenzpolitik(P, k, inhalt, neustart=0.0)[0]
    return Q.argmax(1)


def beste_klasse(P, k, inhalt, loesung):
    """Beste gefundene Regel dieses Gedächtnisses mit Startfenster "eigen" (dieselbe Politikklasse, die der Lerner ausfüllt). Die Suche bei Länge k
    startet auch bei der erweiterten besten Regel der Länge k - 1 und bei dem Vorschlag der Belief-Politik. `.exakt`: alle Belegungen geprüft."""
    alt = []
    for j in range(1, k + 1):
        key = (P.name, inhalt, j)
        if key not in _KLASSE:
            _KLASSE[key] = M.beste_fenster(P, j, inhalt=inhalt, start="eigen", vorschlaege=alt + [M.fenster_vorschlag(P, j, loesung.politik, inhalt)],
                                           neustarts=2, paare_bis=40)
        alt = [M.fenster_erweitern(P, _KLASSE[key], inhalt)]
    return _KLASSE[(P.name, inhalt, k)]


def kodiere(tabelle):
    """Tabelle (Aktion je Fenster) als Ziffernfolge."""
    return "".join(str(int(x)) for x in tabelle)


def entkodiere(text):
    return np.array([int(c) for c in text], int)
