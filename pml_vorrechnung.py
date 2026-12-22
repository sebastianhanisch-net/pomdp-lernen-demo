"""Vorrechnung aller Zahlen der Demo nach pml_tabellen.json.

Aufruf:
    python pml_vorrechnung.py                  alles (nacheinander, mehrere Stunden möglich)
    python pml_vorrechnung.py tiger85_O3 ...   nur diese Zellen (Zwischendateien in teile/)
    python pml_vorrechnung.py zusammen         Zwischendateien zu pml_tabellen.json zusammenfügen

Je Zelle: beste gefundene Regel, Grenzpolitik (auch je Anteil für Reiter 2), Präfix allein, Protokoll "selbst gelernt" (abstimmen auf Basis-Seed 5000
mit 10 Läufen, messen auf Basis-Seed 9000 mit 30 Läufen, Marken 30 000 und 200 000) und Vergleichsmessung mit geschenktem Anfang ("eigen", getrennt
abgestimmt; dieselben Tabellen auch mit Startfenster "null" bewertet).
"""
import json
import os
import sys
import time

os.environ.setdefault("OMP_NUM_THREADS", "1")

import numpy as np

import pml_bewertung as bw
import pml_constants as C
import pml_lerner as ln
import pml_modell as md
import rw_pomdp as M

HIER = os.path.dirname(os.path.abspath(__file__))
TEILE = os.path.join(HIER, "teile")
ZIEL = os.path.join(HIER, "pml_tabellen.json")
ABGESTIMMT = ("konstant", "abnehmend", "optimistisch")


def rund(x, n=6):
    return round(float(x), n)


def abstimmen(P, k, inhalt, neustarts, bewerten):
    """Je abgestimmtem Lerner die Einstellung mit dem höchsten mittleren Ertrag über 10 Läufe (Basis-Seed 5000). Gibt (Wahl, Mittel je Einstellung)."""
    q0 = ln.optimum_schranke(P)
    cfg = [ln.einstellung(v, nr, q0) for v in ABGESTIMMT for nr in range(6) for _ in range(C.LAEUFE_ABSTIMMEN)]
    lauf = [r for _ in ABGESTIMMT for _ in range(6) for r in range(C.LAEUFE_ABSTIMMEN)]
    tab, _ = ln.qlernen(P, k, inhalt, cfg, lauf, C.SEED_ABSTIMMEN, C.SCHRITTE_ABSTIMMEN, {C.SCHRITTE_ABSTIMMEN}, neustarts=neustarts)
    werte = bewerten(tab[C.SCHRITTE_ABSTIMMEN]).reshape(len(ABGESTIMMT), 6, C.LAEUFE_ABSTIMMEN).mean(2)
    wahl = {v: int(np.argmax(werte[i])) for i, v in enumerate(ABGESTIMMT)}
    wahl["zufällig"] = 0
    return wahl, {v: [rund(x) for x in werte[i]] for i, v in enumerate(ABGESTIMMT)}


def messen(P, k, inhalt, neustarts, wahl, marken):
    """30 Läufe je Lerner mit der gewählten Einstellung (Basis-Seed 9000, gepaart). Gibt {Marke: Tabellen (4*30, W)}."""
    q0 = ln.optimum_schranke(P)
    cfg = [ln.einstellung(v, wahl[v], q0) for v in C.LERNER for _ in range(C.LAEUFE_MESSEN)]
    lauf = [r for _ in C.LERNER for r in range(C.LAEUFE_MESSEN)]
    tab, _ = ln.qlernen(P, k, inhalt, cfg, lauf, C.SEED_MESSEN, max(marken), set(marken), neustarts=neustarts)
    return tab


def teilen(a):
    n = C.LAEUFE_MESSEN
    return {v: a[n * i:n * i + n] for i, v in enumerate(C.LERNER)}


def rechne_zelle(name):
    t0 = time.time()
    P, inhalt, k = md.zelle(name)
    L = M.loese(P)
    v_stern = L.wert()
    v_blind = M.wert_blind(P)
    z = {"zelle": name, "v_stern": rund(v_stern), "v_blind": rund(v_blind)}

    beste = bw.beste_klasse(P, k, inhalt, L)
    z["beste"] = {"wert": rund(beste.wert), "exakt": bool(beste.exakt), "voll": bw.kodiere(beste.voll)}
    w_pre, a_pre = bw.praefix_allein(P, k, inhalt)
    z["praefix_allein"] = {"wert": rund(w_pre), "aktion": a_pre}
    wert, gleich = bw.grenz_wert(P, k, inhalt)
    voll = bw.grenz_tabelle_voll(P, k, inhalt)
    z["grenz"] = {"selbst": rund(wert), "gleichstaende": gleich, "eigen": rund(bw.wert_start(P, k, inhalt, voll[None], "eigen")[0]),
                  "anteile": {str(p): rund(bw.grenz_wert(P, k, inhalt, bw.sigma_anteil(P, p / 100.0))[0]) for p in C.ANTEILE}}
    print(f"{name}: V*={v_stern:.4f} blind={v_blind:.4f} beste={beste.wert:.4f} {'e' if beste.exakt else 'u'} grenz={wert:.4f} ({time.time() - t0:.0f}s)", flush=True)

    # Protokoll "selbst gelernt"
    wahl, mittel = abstimmen(P, k, inhalt, True, lambda t: bw.wert_tabellen(P, k, inhalt, t))
    z["abstimmen"], z["wahl"] = mittel, wahl
    print(f"  abgestimmt {wahl} ({time.time() - t0:.0f}s)", flush=True)
    tab = messen(P, k, inhalt, True, wahl, C.SCHRITTE_MARKEN)
    z["laeufe"] = {}
    for marke in C.SCHRITTE_MARKEN:
        ertrag = teilen(bw.wert_tabellen(P, k, inhalt, tab[marke]))
        tabellen = teilen(tab[marke])
        z["laeufe"][str(marke)] = {v: {"ertrag": [rund(x) for x in ertrag[v]], "tabellen": [bw.kodiere(t) for t in tabellen[v]]} for v in C.LERNER}
        print(f"  {marke}: " + " ".join(f"{v} {np.median(ertrag[v]):.3f}" for v in C.LERNER) + f" ({time.time() - t0:.0f}s)", flush=True)

    # Vergleich mit geschenktem Anfang (eigen), getrennt abgestimmt
    wahl_e, mittel_e = abstimmen(P, k, inhalt, False, lambda t: bw.wert_start(P, k, inhalt, t, "eigen"))
    tab_e = messen(P, k, inhalt, False, wahl_e, (C.SCHRITTE_ABSTIMMEN,))[C.SCHRITTE_ABSTIMMEN]
    eigen = teilen(bw.wert_start(P, k, inhalt, tab_e, "eigen"))
    null = teilen(bw.wert_start(P, k, inhalt, tab_e, "null"))
    tabellen = teilen(tab_e)
    z["eigen"] = {"abstimmen": mittel_e, "wahl": wahl_e, "ertrag_eigen": {v: [rund(x) for x in eigen[v]] for v in C.LERNER},
                  "ertrag_null": {v: [rund(x) for x in null[v]] for v in C.LERNER},
                  "tabellen": {v: [bw.kodiere(t) for t in tabellen[v]] for v in C.LERNER}}
    print(f"  eigen: " + " ".join(f"{v} {np.median(eigen[v]):.3f}" for v in C.LERNER) + f" ({time.time() - t0:.0f}s)", flush=True)
    print(f"  null:  " + " ".join(f"{v} {np.median(null[v]):.3f}" for v in C.LERNER), flush=True)
    z["sekunden"] = round(time.time() - t0, 1)
    return z


def zusammenfuegen():
    zellen = {}
    for name in C.ZELLEN:
        with open(os.path.join(TEILE, name + ".json"), encoding="utf-8") as f:
            zellen[name] = json.load(f)
        zellen[name].pop("sekunden", None)
    daten = {"gamma": C.GAMMA, "seed_abstimmen": C.SEED_ABSTIMMEN, "seed_messen": C.SEED_MESSEN, "zellen": zellen}
    with open(ZIEL, "w", encoding="utf-8", newline="\n") as f:
        json.dump(daten, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")
    print("geschrieben:", ZIEL, os.path.getsize(ZIEL), "Bytes")


def main(argumente):
    os.makedirs(TEILE, exist_ok=True)
    if argumente == ["zusammen"]:
        zusammenfuegen()
        return
    for name in argumente or C.ZELLEN:
        ziel = os.path.join(TEILE, name + ".json")
        z = rechne_zelle(name)
        with open(ziel, "w", encoding="utf-8", newline="\n") as f:
            json.dump(z, f, ensure_ascii=False)
    if not argumente:
        zusammenfuegen()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
    main(sys.argv[1:])
