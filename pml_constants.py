"""Feste Werte der Demo: Welten, Gedächtnisse, Lerner, Zufalls-Seeds, Reglergrenzen."""

GAMMA = 0.95
NEUSTART = 1.0 - GAMMA          # Wahrscheinlichkeit, nach einem Schritt von vorn zu beginnen (leeres Gedächtnis, Start-Belief)

# ---------------------------------------------------------------- Welten und Gedächtnisse (Zellen)
WELT_NAMEN = {"tiger85": "Tiger, Gehör 0,85", "tiger95": "Tiger, Gehör 0,95", "gang90": "Gang, Sensor 0,9"}

# Gedächtnis: (Inhalt "O" = nur Meldungen, "AO" = eigene Aktion und Meldung; Länge k)
GEDAECHTNIS_NAMEN = {
    ("O", 3): "letzte drei Meldungen",
    ("O", 5): "letzte fünf Meldungen",
    ("AO", 1): "letzte Meldung und eigene Aktion",
    ("AO", 2): "letzte zwei Meldungen und eigene Aktionen",
}
ZELLEN = (
    "tiger85_O3", "tiger85_O5", "tiger85_AO2",
    "tiger95_O3", "tiger95_O5", "tiger95_AO1", "tiger95_AO2",
    "gang90_O3", "gang90_O5", "gang90_AO1", "gang90_AO2",
)
# Zellen, die nicht in der Auswahl stehen (die beste Regel ihres Gedächtnisses ist blind oder schlechter)
OHNE_ZELLEN = ("tiger85_O1", "tiger95_O1", "tiger85_AO1", "gang90_O1")


def teile_zelle(zelle):
    """'tiger85_AO2' -> ('tiger85', 'AO', 2)."""
    welt, gedaechtnis = zelle.split("_")
    inhalt = gedaechtnis.rstrip("0123456789")
    return welt, inhalt, int(gedaechtnis[len(inhalt):])


def zellen_name(zelle):
    welt, inhalt, k = teile_zelle(zelle)
    return f"{WELT_NAMEN[welt]}: {GEDAECHTNIS_NAMEN[(inhalt, k)]}"


# ---------------------------------------------------------------- Lerner
LERNER = ("konstant", "abnehmend", "optimistisch", "zufällig")
LERNER_NAMEN = {"konstant": "konstant", "abnehmend": "abnehmend", "optimistisch": "optimistisch", "zufällig": "zufällig"}
LERNER_LANG = {
    "konstant": "gleichbleibende Lernrate, meist die beste bekannte Aktion, sonst zufällig probieren",
    "abnehmend": "Lernrate sinkt mit jedem Besuch, meist die beste bekannte Aktion, sonst zufällig probieren",
    "optimistisch": "wie konstant, aber jede Aktion beginnt mit einem sehr hohen Wert, was zum Probieren drängt",
    "zufällig": "wählt jede Aktion gleich oft, Lernrate 1 durch (1 + Zahl der Besuche)",
}
EPS_WAHL = (0.05, 0.2)
ALPHAS = (0.02, 0.1, 0.3)
OMEGAS = (0.6, 0.8, 1.0)

# ---------------------------------------------------------------- Zufall und Messung
SEED_ABSTIMMEN = 5000
SEED_MESSEN = 9000
LAEUFE_ABSTIMMEN = 10
LAEUFE_MESSEN = 30
SCHRITTE_MARKEN = (30_000, 200_000)
SCHRITTE_ABSTIMMEN = 200_000
NAHE = 0.1                      # "nahe an der besten Regel": höchstens 0,1 D darunter
GLEICH_ANZEIGE = 0.05           # Erträge, die sich höchstens so weit unterscheiden, gelten als gleich ("ganz erreicht", "gleichauf")

# ---------------------------------------------------------------- Reiter 2
ANTEILE = (20, 30, 40, 50, 60, 70, 80)       # Anteil der ersten Aktion beim Probieren in Prozent
ERSTE_AKTION = {"tiger85": "hören", "tiger95": "hören", "gang90": "links"}

# ---------------------------------------------------------------- Live-Lauf
LIVE_SCHRITTE = 30_000
LIVE_SEED_MAX = 9999

# ---------------------------------------------------------------- Farben
FARBE_LERNER = {"konstant": "#4c78a8", "abnehmend": "#72b7b2", "optimistisch": "#b279a2", "zufällig": "#f58518"}
FARBE_BLIND = "#888888"
FARBE_BESTE = "#54a24b"
FARBE_ZIEL = "#e45756"
FARBE_VOLL = "#7f7fbf"

# ---------------------------------------------------------------- Presets (Schnellstart)
# Regler: zelle1/schritte (Reiter 1), zelle2/anteil (Reiter 2)
PRESETS = {
    "Drei kommen nahe": {"zelle1": "tiger95_O3", "schritte": 200_000, "zelle2": "gang90_AO1", "anteil": 20},
    "Mit eigener Aktion": {"zelle1": "tiger95_AO2", "schritte": 200_000, "zelle2": "gang90_AO2", "anteil": 20},
    "Keiner schafft es": {"zelle1": "gang90_O3", "schritte": 200_000, "zelle2": "gang90_AO1", "anteil": 20},
    "Schief probiert": {"zelle1": "gang90_AO1", "schritte": 200_000, "zelle2": "gang90_AO1", "anteil": 50},
}
PRESET_HELP = {
    "Drei kommen nahe": ("Tiger mit Gehör 0,95 und den letzten drei Meldungen: drei Lerner kommen im Median nahe an die beste Regel (höchstens 6,3 darunter; "
                         "ganz erreicht sie nur der abnehmende), der zufällige bleibt wie ohne jede Meldung. Voreinstellung."),
    "Mit eigener Aktion": "Tiger: im Gedächtnis steht auch, was man selbst getan hat.",
    "Keiner schafft es": "Gang mit den letzten drei Meldungen: keiner der vier Lerner kommt über das Ergebnis ohne jede Meldung.",
    "Schief probiert": "Reiter 2: im Gang mit eigener Aktion im Gedächtnis verschiebt häufigeres Probieren nach links das Ziel des Lerners.",
}
