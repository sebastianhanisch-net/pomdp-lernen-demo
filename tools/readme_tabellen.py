"""Die Tabellen der README aus pml_tabellen.json. Aufruf: python tools/readme_tabellen.py (druckt die Zeilen; die Tests vergleichen sie mit der README)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pml_constants as C
import pml_evaluation as ev


def haupttabelle(daten):
    """Median des Ertrags nach 200 000 Schritten, in Klammern Läufe nahe an der besten Regel; fett: Median nahe an der besten Regel (bis 0,1 D darunter)."""
    zeilen = ["| Welt und Gedächtnis | beste Regel | Ziel bei zufälligem Probieren | konstant | abnehmend | optimistisch | zufällig |",
              "|---|---|---|---|---|---|---|"]
    for name, z in daten["zellen"].items():
        zellen = [C.zellen_name(name), ev.beste_text(z), ev.zahl(z["grenz"]["selbst"])]
        for v in C.LERNER:
            kz = ev.kennzahlen(z, 200_000, v)
            text = f"{ev.zahl(kz['median'])} ({kz['nahe']})"
            zellen.append(f"**{text}**" if ev.erreicht(z, 200_000, v) else text)
        zeilen.append("| " + " | ".join(zellen) + " |")
    return zeilen


def eigentabelle(daten):
    """Geschenkter Anfang (Startfenster eigen): Median nach 200 000 Schritten."""
    zeilen = ["| Welt und Gedächtnis | beste Regel | Präfix allein | Ziel bei zufälligem Probieren (ohne Neustarts) | konstant | abnehmend | optimistisch | zufällig |",
              "|---|---|---|---|---|---|---|---|"]
    for name, z in daten["zellen"].items():
        zellen = [C.zellen_name(name), ev.beste_text(z), ev.zahl(z["praefix_allein"]["wert"]), ev.zahl(z["grenz"]["eigen"])]
        zellen += [ev.zahl(ev.median(z["eigen"]["ertrag_eigen"][v])) for v in C.LERNER]
        zeilen.append("| " + " | ".join(zellen) + " |")
    return zeilen


def anteiltabelle(daten):
    """Ziel des Lerners je Anteil der ersten Aktion."""
    zeilen = ["| Welt und Gedächtnis | " + " | ".join(f"{p} %" for p in C.ANTEILE) + " |", "|---" * (len(C.ANTEILE) + 1) + "|"]
    for name, z in daten["zellen"].items():
        zeilen.append("| " + C.zellen_name(name) + " | " + " | ".join(ev.zahl(z["grenz"]["anteile"][str(p)]) for p in C.ANTEILE) + " |")
    return zeilen


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    daten = ev.lade()
    for tabelle in (haupttabelle, eigentabelle, anteiltabelle):
        print("\n".join(tabelle(daten)), end="\n\n")
