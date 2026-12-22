"""Die Welten der Demo (Modelle aus dem gemeinsamen Kern) und das Gedächtnis als endliches Fenster.

Ein Fenster ist eine Zahl zur Basis `basis(P, inhalt)`: "O" = letzte k Meldungen, "AO" = letzte k Paare (eigene Aktion, Meldung); ältestes Zeichen zuerst.
Mit Neustarts kommt das Leerzeichen "noch nicht belegt" als zusätzliche Ziffer hinzu (Basis + 1); das leere Fenster besteht nur aus Leerzeichen.
"""
import numpy as np

import pml_constants as C
import rw_pomdp as M


def welt(name):
    if name == "tiger85":
        return M.tiger()
    if name == "tiger95":
        return M.tiger(0.95)
    if name == "gang90":
        return M.gang()
    raise KeyError(name)


def zelle(name):
    """(P, inhalt, k) einer Zelle."""
    w, inhalt, k = C.teile_zelle(name)
    return welt(w), inhalt, k


def basis(P, inhalt):
    """Zahl der verschiedenen Zeichen (ohne Leerzeichen)."""
    if inhalt == "O":
        return P.O
    assert inhalt == "AO"
    return P.A * P.O


def zeichen(P, inhalt, a, o):
    return o if inhalt == "O" else a * P.O + o


def fensterzahl(P, k, inhalt, neustarts=True):
    return (basis(P, inhalt) + (1 if neustarts else 0)) ** k


def weiter_tabelle(P, k, inhalt, neustarts=True):
    """weiter[w, a, o]: Fenster nach Aktion a und Meldung o. Mit Neustarts enthält die Basis das Leerzeichen; das leere Fenster ist W - 1."""
    B = basis(P, inhalt) + (1 if neustarts else 0)
    W = B ** k
    w = np.arange(W)[:, None, None]
    a = np.arange(P.A)[None, :, None]
    o = np.arange(P.O)[None, None, :]
    z = np.broadcast_to(o, (W, P.A, P.O)) if inhalt == "O" else a * P.O + o
    return (w * B + z) % W


def fenster_zeichen(P, k, inhalt, nr, neustarts=True):
    """Zeichen eines Fensters, ältestes zuerst; None = Leerzeichen. Jedes Zeichen ist (a, o) bei "AO" und o bei "O"."""
    B = basis(P, inhalt) + (1 if neustarts else 0)
    leer = basis(P, inhalt)
    ziffern = []
    for t in range(k - 1, -1, -1):
        z = (nr // B ** t) % B
        if neustarts and z == leer:
            ziffern.append(None)
        else:
            ziffern.append(int(z) if inhalt == "O" else divmod(int(z), P.O))
    return ziffern
