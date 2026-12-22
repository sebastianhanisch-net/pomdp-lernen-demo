"""Die Bilder der Demo (Plotly, feste Achsen)."""
import numpy as np
import plotly.graph_objects as go

import pml_constants as C
import pml_evaluation as ev


def _fest(fig, hoehe):
    fig.update_layout(height=hoehe, margin=dict(l=10, r=10, t=30, b=10), dragmode=False,
                      legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, traceorder="normal"), showlegend=True)
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True, zeroline=True, zerolinecolor="rgba(128,128,128,0.5)")
    return fig


def _linien(fig, x0, x1, werte):
    """Waagrechte Vergleichslinien als eigene Spuren, damit sie in der Legende stehen."""
    for name, y, farbe, strich in werte:
        fig.add_trace(go.Scatter(x=[x0, x1], y=[y, y], mode="lines", name=f"{name} ({ev.zahl(y)})", line=dict(color=farbe, width=2, dash=strich),
                                 hovertemplate=f"{name}: {ev.zahl(y)}<extra></extra>"))


def y_bereich(tief, hoch, referenzen, mediane=()):
    """Achsenbereich: alle Werte, aber die kleinsten Läufe nach unten höchstens so weit, dass die Vergleichslinien lesbar bleiben. Jeder Median (also
    jeder Balken) liegt immer ganz im Bild; abgeschnitten wird höchstens ein Strich. Gibt (unten, oben)."""
    r_tief, r_hoch = min(referenzen), max(referenzen)
    spanne = max(r_hoch - r_tief, 1.0)
    unten = max(min(tief, r_tief, 0.0), r_tief - 1.0 * spanne)
    unten = min([unten, *mediane])
    oben = max(hoch, r_hoch, 0.0)
    rand = 0.08 * (oben - unten)
    return unten - rand, oben + rand


def build_lerner(z, schritte):
    """Balken je Lerner (Median der 30 Läufe) mit Strich vom kleinsten zum größten Lauf, dazu die Vergleichslinien."""
    kz = [ev.kennzahlen(z, schritte, v) for v in C.LERNER]
    x = [C.LERNER_NAMEN[v] for v in C.LERNER]
    fig = go.Figure()
    fig.add_trace(go.Bar(x=x, y=[k["median"] for k in kz], name="Median der 30 Läufe", marker_color=[C.FARBE_LERNER[v] for v in C.LERNER], width=0.55,
                         error_y=dict(type="data", symmetric=False, array=[k["max"] - k["median"] for k in kz],
                                      arrayminus=[k["median"] - k["min"] for k in kz], color="rgba(128,128,128,0.9)", thickness=1.5, width=8),
                         customdata=[[ev.zahl(k["min"]), ev.zahl(k["max"]), k["nahe"], ev.zahl(k["median"])] for k in kz],
                         hovertemplate="%{x}<br>Median %{customdata[3]}<br>kleinster Lauf %{customdata[0]}, größter %{customdata[1]}<br>"
                                       "%{customdata[2]} von 30 Läufen nahe der besten Regel<extra></extra>", showlegend=False))
    blind, beste, ziel, voll = z["v_blind"], z["beste"]["wert"], z["grenz"]["selbst"], z["v_stern"]
    _linien(fig, -0.5, len(x) - 0.5, [("blind (ohne jede Meldung)", blind, C.FARBE_BLIND, "dot"), ("beste Regel dieses Gedächtnisses", beste, C.FARBE_BESTE, "solid"),
                                      ("Ziel bei zufälligem Probieren", ziel, C.FARBE_ZIEL, "dash"), ("Belief-optimal", voll, C.FARBE_VOLL, "dashdot")])
    unten, oben = y_bereich(min(k["min"] for k in kz), max(k["max"] for k in kz), [blind, beste, ziel, voll], [k["median"] for k in kz])
    fig.update_yaxes(title="Ertrag", range=[unten, oben])
    fig.update_xaxes(type="category", range=[-0.5, len(x) - 0.5])
    return _fest(fig, 430)


def kleinster_abgeschnitten(z, schritte):
    """Kleinster Lauf unterhalb der Achse, sonst None."""
    kz = [ev.kennzahlen(z, schritte, v) for v in C.LERNER]
    unten, _ = y_bereich(min(k["min"] for k in kz), max(k["max"] for k in kz),
                         [z["v_blind"], z["beste"]["wert"], z["grenz"]["selbst"], z["v_stern"]], [k["median"] for k in kz])
    tief = min(k["min"] for k in kz)
    return tief if tief < unten else None


def build_anteil(z, anteil, erste_aktion):
    """Zwei Balken: Ziel des Lerners beim gleichmäßigen und beim schiefen Probieren, dazu beste Regel und blind."""
    gleich = z["grenz"]["selbst"]
    wert = z["grenz"]["anteile"][str(anteil)]
    x = ["gleichmäßig probiert", f"{anteil} % „{erste_aktion}“"]
    y = [gleich, wert]
    fig = go.Figure()
    fig.add_trace(go.Bar(x=x, y=y, width=0.45, marker_color=["#9d9da1", C.FARBE_ZIEL], text=[ev.zahl(v) for v in y], textposition="outside",
                         hovertemplate="%{x}: %{text}<extra></extra>", showlegend=False, name="Ziel des Lerners"))
    _linien(fig, -0.5, 1.5, [("beste Regel dieses Gedächtnisses", z["beste"]["wert"], C.FARBE_BESTE, "solid"),
                             ("blind (ohne jede Meldung)", z["v_blind"], C.FARBE_BLIND, "dot")])
    tief = min(min(y), z["v_blind"], 0.0)
    hoch = max(max(y), z["beste"]["wert"], z["v_blind"], 0.0)
    rand = 0.1 * max(hoch - tief, 1.0)
    fig.update_yaxes(title="Ertrag", range=[tief - rand, hoch + rand])
    fig.update_xaxes(type="category", range=[-0.5, 1.5])
    return _fest(fig, 390)


def build_live(z, schritte_ertraege, wert, lerner_name):
    """Ein eigener Lauf im Vergleich: Punkte = die 30 gemessenen Läufe (30 000 Schritte), Stern = der eigene Lauf."""
    e = np.asarray(schritte_ertraege, float)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=e, y=np.zeros_like(e), mode="markers", name="30 gemessene Läufe", marker=dict(size=10, color="rgba(128,128,128,0.55)"),
                             hovertemplate="%{x:.2f}<extra></extra>"))
    fig.add_trace(go.Scatter(x=[wert], y=[0], mode="markers", name=f"Ihr Lauf ({ev.zahl(wert)})", marker=dict(size=18, symbol="star", color=C.FARBE_ZIEL),
                             hovertemplate="%{x:.2f}<extra></extra>"))
    for name, v, farbe, strich in (("blind", z["v_blind"], C.FARBE_BLIND, "dot"), ("beste Regel", z["beste"]["wert"], C.FARBE_BESTE, "solid")):
        fig.add_trace(go.Scatter(x=[v, v], y=[-0.5, 0.5], mode="lines", name=f"{name} ({ev.zahl(v)})", line=dict(color=farbe, dash=strich, width=2),
                                 hovertemplate=f"{name}: {ev.zahl(v)}<extra></extra>"))
    fig.update_yaxes(visible=False, range=[-0.6, 0.6])
    fig.update_xaxes(title=f"Ertrag ({lerner_name}, 30 000 Schritte)")
    fig.update_layout(height=200, margin=dict(l=10, r=10, t=40, b=10), dragmode=False,
                      legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0))
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    return fig
