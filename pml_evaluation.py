"""Aus der vorgerechneten Tabelle (pml_tabellen.json) wird, was die App zeigt: Zusammenfassungen, Urteile, Sätze zur gelernten Regel.

Die Zählweise ist überall dieselbe: "nahe an der besten Regel" heißt höchstens 0,1 D unter ihrem Ertrag (D = V* - blind), "ganz erreicht" höchstens
GLEICH_ANZEIGE darunter; gezählt wird jeweils der Median der 30 Läufe. Lerner, deren Mediane sich höchstens um GLEICH_ANZEIGE unterscheiden, liegen gleichauf.
"""
import json
import os

import numpy as np

import pml_constants as C
import pml_modell as md

HIER = os.path.dirname(os.path.abspath(__file__))
PFAD = os.path.join(HIER, "pml_tabellen.json")


def lade(pfad=PFAD):
    with open(pfad, encoding="utf-8") as f:
        return json.load(f)


def zahl(x, n=1):
    """Deutsche Darstellung mit n Nachkommastellen und Minuszeichen."""
    s = f"{float(x):.{n}f}".replace(".", ",")
    if s.startswith("-") and float(s.replace(",", ".")) == 0:
        s = s[1:]
    return s.replace("-", "−")


def median(werte):
    return float(np.median(np.asarray(werte, float)))


def d_wert(z):
    return z["v_stern"] - z["v_blind"]


def schwelle(z):
    """Ertrag, ab dem ein Lauf "nahe an der besten Regel" zählt."""
    return z["beste"]["wert"] - C.NAHE * d_wert(z)


def nahe(z, ertraege):
    """Zahl der Läufe höchstens 0,1 D unter der besten Regel."""
    return int((np.asarray(ertraege, float) >= schwelle(z) - 1e-9).sum())


def kennzahlen(z, schritte, lerner):
    """Median, Kleinster, Größter, Zahl naher Läufe eines Lerners bei `schritte` Lernschritten."""
    e = np.array(z["laeufe"][str(schritte)][lerner]["ertrag"], float)
    return {"median": float(np.median(e)), "min": float(e.min()), "max": float(e.max()), "nahe": nahe(z, e), "n": len(e)}


def verfehlt(z, v):
    """g = (V* - v) / D."""
    return (z["v_stern"] - v) / d_wert(z)


def erreicht(z, schritte, lerner):
    return kennzahlen(z, schritte, lerner)["median"] >= schwelle(z) - 1e-9


def lerner_die_erreichen(z, schritte):
    return [v for v in C.LERNER if erreicht(z, schritte, v)]


def erreicht_ganz(z, schritte, lerner):
    """Der Median liegt (auf eine Nachkommastelle) bei der besten Regel oder darüber."""
    return kennzahlen(z, schritte, lerner)["median"] >= z["beste"]["wert"] - C.GLEICH_ANZEIGE


def lerner_die_ganz_erreichen(z, schritte):
    return [v for v in C.LERNER if erreicht_ganz(z, schritte, v)]


def zaehlung(daten, schritte=200_000):
    """Leitzahl: in wie vielen Zellen kommt der beste Lerner (nachträglich je Zelle gewählt) bzw. der zufällige nahe an die beste Regel, und in wie
    vielen erreicht er sie ganz?"""
    zellen = daten["zellen"]
    bester = [n for n, z in zellen.items() if lerner_die_erreichen(z, schritte)]
    zufall = [n for n, z in zellen.items() if erreicht(z, schritte, "zufällig")]
    keiner = [n for n in zellen if n not in bester]
    bester_ganz = [n for n, z in zellen.items() if lerner_die_ganz_erreichen(z, schritte)]
    zufall_ganz = [n for n, z in zellen.items() if erreicht_ganz(z, schritte, "zufällig")]
    return {"gesamt": len(zellen), "bester": bester, "zufall": zufall, "keiner": keiner, "bester_ganz": bester_ganz, "zufall_ganz": zufall_ganz}


def median_lauf(z, schritte, lerner):
    """Index des mittleren Laufs (Ertrag am nächsten am Median; bei Gleichstand der erste)."""
    e = np.array(z["laeufe"][str(schritte)][lerner]["ertrag"], float)
    return int(np.argmin(np.abs(e - np.median(e))))


def vorn(z, schritte):
    """Alle Lerner, deren Median höchstens GLEICH_ANZEIGE unter dem höchsten liegt (Reihenfolge von LERNER)."""
    mediane = {v: kennzahlen(z, schritte, v)["median"] for v in C.LERNER}
    hoch = max(mediane.values())
    return [v for v in C.LERNER if mediane[v] >= hoch - C.GLEICH_ANZEIGE]


def bester_lerner(z, schritte):
    """Lerner mit dem höchsten Median (bei Gleichstand der erste in der Reihenfolge von LERNER; er steht dann nur stellvertretend da)."""
    return vorn(z, schritte)[0]


def vorn_text(z, schritte):
    """Tabellenzelle "bester im Median": bei Gleichstand werden alle genannt."""
    wer = vorn(z, schritte)
    wert = zahl(kennzahlen(z, schritte, wer[0])["median"])
    if len(wer) == 1:
        return f"{C.LERNER_NAMEN[wer[0]]}, {wert}"
    namen = "alle vier" if len(wer) == len(C.LERNER) else aufzaehlung([C.LERNER_NAMEN[v] for v in wer])
    return f"gleichauf: {namen}, {wert}"


def vorn_satz(z, schritte):
    """Klammer hinter "Was wurde gelernt?": von welchem Lerner der mittlere Lauf stammt und ob er allein vorn liegt."""
    wer = vorn(z, schritte)
    erster = f"mittlerer Lauf des Lerners „{C.LERNER_NAMEN[wer[0]]}“"
    if len(wer) == 1:
        return f"{erster}, der hier im Median vorn liegt"
    return f"{erster}; im Median gleichauf mit {aufzaehlung([C.LERNER_NAMEN[v] for v in wer[1:]])}"


def beste_text(z):
    """Wert der besten Regel; "(gefunden)", wenn nicht alle Belegungen geprüft sind."""
    return zahl(z["beste"]["wert"]) + ("" if z["beste"]["exakt"] else " (gefunden)")


def spielraum(z):
    """Wie weit unter der besten Regel ein Median noch "nahe" heißt."""
    return C.NAHE * d_wert(z)


# ---------------------------------------------------------------- Urteil zur Zelle

def verdict_zelle(z, schritte):
    """(Art, Text) zu Reiter 1: wer kommt im Median nahe an die beste Regel, wer erreicht sie ganz?"""
    wer = lerner_die_erreichen(z, schritte)
    ganz = lerner_die_ganz_erreichen(z, schritte)
    regel = f"die beste gefundene Regel ({zahl(z['beste']['wert'])}; „nahe“ heißt höchstens {zahl(spielraum(z))} darunter)"
    if not ganz:
        satz_ganz = " Ganz erreicht sie im Median keiner."
    elif len(ganz) == len(C.LERNER):
        satz_ganz = " Alle vier erreichen sie im Median auch ganz."
    else:
        satz_ganz = f" Ganz erreicht sie im Median nur: {aufzaehlung([C.LERNER_NAMEN[v] for v in ganz])}."
    ziel, blind = z["grenz"]["selbst"], z["v_blind"]
    zufall = "zufällig" in wer
    satz_ziel = ""
    if not zufall:
        lage = "gleich dem Ergebnis ohne jede Meldung" if abs(ziel - blind) < 0.05 else ("darunter" if ziel < blind else "darüber")
        if lage == "darunter":
            lage = "schlechter als ohne jede Meldung"
        elif lage == "darüber":
            lage = "besser als ohne jede Meldung"
        satz_ziel = f" Das Ziel beim zufälligen Probieren liegt bei {zahl(ziel)} und ist {lage}."
    if not wer:
        rest = lerner_ueber_blind(z, schritte)
        zusatz = (f" Über dem Ergebnis ohne jede Meldung ({zahl(blind)}) liegen im Median {aufzaehlung([C.LERNER_NAMEN[v] for v in rest])}."
                  if rest else f" Keiner kommt im Median über das Ergebnis ohne jede Meldung ({zahl(blind)}).")
        return "warning", f"Kein Lerner kommt im Median nahe an {regel}.{zusatz}{satz_ziel}"
    namen = aufzaehlung([C.LERNER_NAMEN[v] for v in wer])
    if len(wer) == len(C.LERNER):
        return "success", f"Alle vier Lerner kommen im Median nahe an {regel}.{satz_ganz}"
    kopf = f"Im Median nahe an {regel} {'kommt' if len(wer) == 1 else 'kommen'}: {namen}."
    return "info", kopf + satz_ganz + satz_ziel


def lerner_ueber_blind(z, schritte):
    return [v for v in C.LERNER if kennzahlen(z, schritte, v)["median"] > z["v_blind"] + 0.05]


def aufzaehlung(namen):
    namen = list(namen)
    if not namen:
        return ""
    if len(namen) == 1:
        return namen[0]
    return ", ".join(namen[:-1]) + " und " + namen[-1]


# ---------------------------------------------------------------- Reiter 2

def regler_wirkt(z):
    w = z["grenz"]["anteile"].values()
    return max(w) - min(w) > 0.05


def verdict_anteil(z, anteil, erste_aktion):
    """(Art, Text) zu Reiter 2: ändert sich das Ziel gegenüber gleichmäßigem Probieren?"""
    gleich = z["grenz"]["selbst"]
    wert = z["grenz"]["anteile"][str(anteil)]
    if not regler_wirkt(z):
        return "info", (f"Hier ändert sich nichts: bei allen Anteilen von 20 % bis 80 % für „{erste_aktion}“ liegt das Ziel bei {zahl(gleich)}, wie beim gleichmäßigen Probieren.")
    text = f"Mit {anteil} % für „{erste_aktion}“ liegt das Ziel bei {zahl(wert)}, beim gleichmäßigen Probieren bei {zahl(gleich)}."
    if abs(wert - gleich) <= 0.05:
        return "info", text + " Bei diesem Anteil ändert sich nichts, bei anderen schon."
    if wert > gleich:
        return "success", text + " Die Schlagseite hilft hier."
    return "warning", text + " Die Schlagseite schadet hier."


# ---------------------------------------------------------------- Sätze zur gelernten Regel

def erreichte_fenster(P, k, inhalt, tabelle):
    """Fenster (mit Leerzeichen), die beim Spielen der Tabelle vom Start aus vorkommen können, mit der Zahl der Schritte bis dahin."""
    weiter = md.weiter_tabelle(P, k, inhalt)
    W = len(weiter)
    moeglich = P.M.sum(axis=(2, 3)) > 0                      # (A, O)
    schritte = {W - 1: 0}
    rand = [W - 1]
    while rand:
        neu = []
        for w in rand:
            a = int(tabelle[w])
            for o in range(P.O):
                if not moeglich[a, o]:
                    continue
                w2 = int(weiter[w, a, o])
                if w2 not in schritte:
                    schritte[w2] = schritte[w] + 1
                    neu.append(w2)
        rand = neu
    return schritte


def erste_fruehestens(P, k, inhalt, tabelle, aktionen):
    """Kleinste Zahl von Schritten, nach der die Regel eine der `aktionen` wählt (None = nie, in keinem erreichbaren Fenster)."""
    s = erreichte_fenster(P, k, inhalt, tabelle)
    treffer = [t for w, t in s.items() if int(tabelle[w]) in aktionen]
    return min(treffer) if treffer else None


def regel_satz(P, k, inhalt, tabelle, welt):
    """Ein Satz darüber, was die Tabelle tut (nur aus der Tabelle abgeleitet, keine Deutung)."""
    if welt.startswith("tiger"):
        t = erste_fruehestens(P, k, inhalt, tabelle, {1, 2})
        if t is None:
            return "Die gezeigte Regel öffnet nie: sie hört immer weiter."
        if t == 0:
            return "Die gezeigte Regel öffnet schon, bevor sie etwas gehört hat."
        return f"Die gezeigte Regel öffnet frühestens nach {t} {'Meldung' if t == 1 else 'Meldungen'}."
    t = erste_fruehestens(P, k, inhalt, tabelle, {2})
    if t is None:
        return "Die gezeigte Regel liefert nie ab."
    if t == 0:
        return "Die gezeigte Regel liefert schon beim ersten Schritt ab."
    return f"Die gezeigte Regel liefert frühestens nach {t} {'Schritt' if t == 1 else 'Schritten'} ab."


MELDUNG_KURZ = {"tiger85": ("links gehört", "rechts gehört"), "tiger95": ("links gehört", "rechts gehört"), "gang90": ("Wand", "Gang")}
AKTION_KURZ = {"tiger85": ("hören", "links öffnen", "rechts öffnen"), "tiger95": ("hören", "links öffnen", "rechts öffnen"),
               "gang90": ("links", "rechts", "abliefern")}


def fenster_text(P, k, inhalt, nr, welt):
    """Fensterinhalt in Worten, ältestes zuerst."""
    teile = []
    for z in md.fenster_zeichen(P, k, inhalt, nr):
        if z is None:
            teile.append("–")
        elif inhalt == "O":
            teile.append(MELDUNG_KURZ[welt][z])
        else:
            a, o = z
            teile.append(f"{AKTION_KURZ[welt][a]} → {MELDUNG_KURZ[welt][o]}")
    return " · ".join(teile)


def regel_zeilen(P, k, inhalt, tabelle, welt):
    """Zeilen (Gedächtnis, Aktion, nach frühestens n Schritten) aller erreichbaren Fenster, sortiert nach Schritten und Fensternummer."""
    s = erreichte_fenster(P, k, inhalt, tabelle)
    return [{"Gedächtnis (ältestes zuerst, – = noch leer)": fenster_text(P, k, inhalt, w, welt), "Aktion": AKTION_KURZ[welt][int(tabelle[w])],
             "Schritte": t} for w, t in sorted(s.items(), key=lambda x: (x[1], x[0]))]
