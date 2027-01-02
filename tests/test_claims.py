"""Die Zahlen der README und der App-Texte gegen die vorgerechnete Tabelle."""
import re
from fractions import Fraction as Fr
from pathlib import Path

import pytest

import pml_constants as C
import pml_evaluation as ev
import pml_texte as T

ROOT = Path(__file__).resolve().parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")


def tabellen_modul():
    import importlib.util
    spec = importlib.util.spec_from_file_location("readme_tabellen", ROOT / "tools" / "readme_tabellen.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.mark.parametrize("name", ["haupttabelle", "eigentabelle", "anteiltabelle"])
def test_readme_tabellen_stehen_zeile_fuer_zeile(daten, name):
    for zeile in getattr(tabellen_modul(), name)(daten):
        assert zeile in README, zeile


def zaehlung(daten):
    zs = ev.zaehlung(daten)
    ao = [n for n in C.ZELLEN if "_AO" in n]
    nur_o = [n for n in C.ZELLEN if "_AO" not in n]
    return zs, ao, nur_o


def test_leitzahl_der_kernaussage(daten):
    """Die Leitzahl steht mit ihrer Schwelle (0,1 D) und der exakten Zählung daneben."""
    zs, ao, nur_o = zaehlung(daten)
    assert f"im Median höchstens 0,1·D unter der besten gefundenen Regel in **{len(zs['bester'])} von {zs['gesamt']}**" in README
    assert f"in allen {len(ao)} mit eigener Aktion im Gedächtnis" in README
    assert f"in {sum(n in zs['bester'] for n in nur_o)} von {len(nur_o)} mit nur Meldungen); ganz erreicht er sie in {len(zs['bester_ganz'])} von {zs['gesamt']}." in README
    assert f"Der zufällig probierende Lerner kommt in **{len(zs['zufall'])} von {zs['gesamt']}** so nah (ganz in {len(zs['zufall_ganz'])})" in README
    assert "mit auf 200 000 Schritte abgestimmten Einstellungen" in README


def test_exakte_zaehlung_ist_kleiner(daten):
    zs, _, _ = zaehlung(daten)
    assert (len(zs["bester"]), len(zs["bester_ganz"]), len(zs["zufall"]), len(zs["zufall_ganz"])) == (7, 6, 4, 3)
    assert set(zs["bester_ganz"]) <= set(zs["bester"]) and set(zs["zufall_ganz"]) <= set(zs["zufall"])


def test_regler_wirkt_in_so_vielen_kombinationen_wie_genannt(daten):
    n = sum(ev.regler_wirkt(z) for z in daten["zellen"].values())
    assert f"in {n} von {len(daten['zellen'])} Kombinationen ändert es sich, wenn der Anteil der ersten Aktion zwischen 20 und 80 % variiert wird" in README


def test_preset_hilfe_drei_kommen_nahe(daten):
    """Preset-Hilfe: Schwelle, wer nahe kommt, wer ganz erreicht, der zufällige wie blind."""
    name = "Drei kommen nahe"
    z = daten["zellen"][C.PRESETS[name]["zelle1"]]
    text = C.PRESET_HELP[name]
    assert f"höchstens {ev.zahl(ev.spielraum(z))} darunter" in text
    assert ev.lerner_die_erreichen(z, 200_000) == ["konstant", "abnehmend", "optimistisch"]
    assert ev.lerner_die_ganz_erreichen(z, 200_000) == ["abnehmend"] and "ganz erreicht sie nur der abnehmende" in text
    assert ev.median(z["laeufe"]["200000"]["zufällig"]["ertrag"]) == pytest.approx(z["v_blind"], abs=0.05)


def test_eigen_ohne_neustarts_ist_genannt_und_weicht_ab(daten):
    z = daten["zellen"]["tiger95_O3"]
    assert abs(z["grenz"]["eigen"] - z["grenz"]["selbst"]) > 1
    for text in (README, T.FACHTEIL_GESCHENKT):
        assert "ohne Neustarts" in text and "mit dem Zeichen 0 gefüllt" in text


def test_abstimmung_auf_200000_steht_bei_allen_30000_aussagen():
    for text in (README, T.GRENZEN):
        assert "nach 30 000 Schritten (mit den auf 200 000 Schritte abgestimmten Einstellungen)" in text
    assert "auf 200 000 Schritte abgestimmt" in T.ABSTIMMUNG_KURZ_LAUF and C.SCHRITTE_ABSTIMMEN == 200_000
    assert "nach 200 000 Schritten abgestimmt" in T.LERNER_HINWEIS


def test_mit_eigener_aktion_erreicht_der_beste_lerner_immer(daten):
    zs, ao, _ = zaehlung(daten)
    assert all(n in zs["bester"] for n in ao)


def test_zufaellig_erreicht_nie_mit_nur_meldungen(daten):
    zs, _, nur_o = zaehlung(daten)
    assert not [n for n in nur_o if n in zs["zufall"]]


def allein_und_hinter(daten, schritte, lerner):
    """Zellen, in denen `lerner` im Median allein vorn liegt bzw. hinter einem anderen."""
    allein, hinter = 0, 0
    for z in daten["zellen"].values():
        eigen = ev.kennzahlen(z, schritte, lerner)["median"]
        andere = max(ev.kennzahlen(z, schritte, v)["median"] for v in C.LERNER if v != lerner)
        allein += eigen > andere + 0.05
        hinter += eigen < andere - 0.05
    return allein, hinter


def test_wer_vorn_liegt_haengt_vom_lernbudget_ab(daten):
    lang_allein, lang_hinter = allein_und_hinter(daten, 200_000, "abnehmend")
    kurz_allein, _ = allein_und_hinter(daten, 30_000, "konstant")
    assert lang_hinter == 0
    for text in (README, T.GRENZEN):
        assert f"(allein vorn in {lang_allein}, sonst gleichauf)" in text and f"liegt der konstante in {kurz_allein} Kombinationen allein vorn" in text


def test_geschenkter_anfang_liefert_allein_schon_alles(daten):
    """Die drei in der README genannten Fälle: Präfix allein = Median jedes Lerners mit geschenktem Anfang."""
    for name in ("tiger85_O3", "gang90_O3", "gang90_O5"):
        z = daten["zellen"][name]
        assert all(ev.median(z["eigen"]["ertrag_eigen"][v]) == pytest.approx(z["praefix_allein"]["wert"], abs=0.05) for v in C.LERNER), name


def test_werte_mit_vollem_wissen_und_blind(daten):
    z = daten["zellen"]
    assert (f"„Belief-optimal“ (Welt bekannt, alles Gesehene gemerkt) ist {ev.zahl(z['tiger85_O3']['v_stern'])} (Tiger 0,85), {ev.zahl(z['tiger95_O3']['v_stern'])} (Tiger 0,95) "
            f"und {ev.zahl(z['gang90_O3']['v_stern'])} (Gang); blind {ev.zahl(z['tiger85_O3']['v_blind'])} (Tiger) und {ev.zahl(z['gang90_O3']['v_blind'])} (Gang).") in README


def test_anzahl_der_zellen_auf_dem_ziel(daten):
    """Der zufällige Lerner liegt im Median auf dem berechneten Ziel: so viele Zellen, wie die README nennt."""
    n = sum(abs(ev.median(z["laeufe"]["200000"]["zufällig"]["ertrag"]) - z["grenz"]["selbst"]) <= 0.05 for z in daten["zellen"].values())
    assert f"der zufällige Lerner im Median in {n} von {len(daten['zellen'])} Kombinationen auf diesem Ziel liegt" in README


def test_handrechnung_in_readme_und_app():
    g = Fr(19, 20)
    vh = (110 * Fr(95, 100) - 100 - g) / (1 - g ** 2)
    vn = -1 + g * vh
    for text in (README, T.FACHTEIL_HAND):
        assert f"V_H = {float(vh):.2f}".replace(".", ",") in text
        assert f"V_N = {float(vn):.2f}".replace(".", ",") in text
        assert "V_N = V_H = −20" in text


def test_modellzahlen_der_texte_stimmen_mit_den_welten():
    import pml_modell as md
    tiger, gang = md.welt("tiger85"), md.welt("gang90")
    assert tiger.R[0, 0] == -1 and tiger.R[0, 2] == 10 and tiger.R[0, 1] == -100
    assert md.welt("tiger95").Z[0, 0, 0] == pytest.approx(0.95) and tiger.Z[0, 0, 0] == pytest.approx(0.85)
    assert gang.R[3, 2] == 10 and gang.R[0, 2] == -30 and gang.Z[0, 0, 0] == pytest.approx(0.9) and gang.T[0, 3, 2] == pytest.approx(0.9)
    for text in (README, T.SO_FUNKTIONIERT):
        assert "0,85" in text and "0,95" in text and "0,9" in text and "+10" in text and "−100" in text and "−30" in text


def test_lerner_gitter_in_den_texten():
    for text in (README, T.FACHTEIL_LERNER):
        for wort in ("0,02, 0,1 oder 0,3", "0,6, 0,8 oder 1", "0,05 oder 0,2"):
            assert wort in text, wort
    assert C.ALPHAS == (0.02, 0.1, 0.3) and C.OMEGAS == (0.6, 0.8, 1.0) and C.EPS_WAHL == (0.05, 0.2)
    assert "Startwert 200" in README and "Startwert 200" in T.FACHTEIL_LERNER and "Wert 200" in T.LERNER_HINWEIS
    assert C.SEED_ABSTIMMEN == 5000 and C.SEED_MESSEN == 9000 and "Zufalls-Seed 5000" in README and "Zufalls-Seed 9000" in README
    assert C.LAEUFE_ABSTIMMEN == 10 and C.LAEUFE_MESSEN == 30 and C.NEUSTART == pytest.approx(0.05)


def test_zwei_welten_in_drei_einstellungen():
    assert len(C.WELT_NAMEN) == 3 and max(C.teile_zelle(z)[2] for z in C.ZELLEN) == 5


def test_testzahl_der_readme_stimmt():
    """Die README nennt die Zahl der Tests (pytest --collect-only)."""
    import subprocess
    import sys
    aus = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider", str(ROOT / "tests")], capture_output=True,
                         text=True, cwd=ROOT).stdout
    n = int(re.search(r"(\d+) tests? collected", aus).group(1))
    assert f"{n} Tests (`pytest`)" in README


@pytest.mark.parametrize("schritte,erwartet", [(30_000, 5), (200_000, 6)])
def test_gleichstand_an_der_spitze_in_den_daten(daten, schritte, erwartet):
    assert sum(len(ev.vorn(z, schritte)) > 1 for z in daten["zellen"].values()) == erwartet


@pytest.mark.parametrize("schritte", C.SCHRITTE_MARKEN)
def test_jeder_balken_liegt_ganz_im_bild(daten, schritte):
    """Kein Median unter der unteren Achsengrenze (abgeschnitten wird höchstens ein Strich)."""
    from pml_charts import build_lerner
    for name, z in daten["zellen"].items():
        unten = build_lerner(z, schritte).layout.yaxis.range[0]
        assert unten < min(ev.kennzahlen(z, schritte, v)["median"] for v in C.LERNER), name
        assert unten < 0, name
