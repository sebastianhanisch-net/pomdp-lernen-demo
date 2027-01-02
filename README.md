# Lernen, ohne alles zu sehen: Findet ein Lerner die beste Regel für sein Gedächtnis?

Ein Lerner, der den Zustand der Welt nicht sieht und ihre Regeln nicht kennt, probiert aus (Q-Learning mit einer Tabelle) und merkt sich nur die letzten Meldungen, sein **Gedächtnis**. Findet er die beste Regel, die je Gedächtnisinhalt eine feste Aktion wählt?

**[→ Demo live ausprobieren](https://sebastianhanisch-pomdp-lernen-demo.streamlit.app/)** · [GitHub](https://github.com/sebastianhanisch-net/pomdp-lernen-demo)

Teil der Reihe „Teilbeobachtbare Entscheidungen“: [Reicht die letzte Meldung?](https://github.com/sebastianhanisch-net/verdeckter-zustand-demo), [Wie sicher muss man sein?](https://github.com/sebastianhanisch-net/belief-demo), [Was ist ein Belief wert?](https://github.com/sebastianhanisch-net/belief-wertfunktion-demo), [Abkürzungen beim Entscheiden unter Unsicherheit](https://github.com/sebastianhanisch-net/punktbasiert-demo), [Wie weit zurück?](https://github.com/sebastianhanisch-net/gedaechtnis-fenster-demo) und [Welches Verfahren wann?](https://github.com/sebastianhanisch-net/pomdp-verfahrenswahl-demo).

## Was man sieht

1. **Zwei Welten.** Der **Tiger** hinter einer von zwei Türen (hören −1, mit Gehör q richtig; die richtige Tür +10, die falsche −100; danach liegt er neu), mit q = 0,85 und q = 0,95. Der **Lagerroboter im Gang** (vier Zellen, Ziel am rechten Ende; links und rechts je −1 und mit 0,9 erfolgreich; abliefern im Ziel +10, sonst −30; der Sensor „Stirnwand“ oder „Regalgang“ stimmt mit 0,9).
2. **Was lernt der Lerner?** Vier Lerner (konstant, abnehmend, optimistisch, zufällig) als Balken: Median von 30 Läufen mit kleinstem und größtem, dazu die **beste Regel dieses Gedächtnisses**, das **Ziel bei zufälligem Probieren** (aus dem Modell berechnet), **blind** und **Belief-optimal**.
3. **Wie man probiert.** Beim zufällig probierenden Lerner lässt sich sein Ziel ausrechnen; in 6 von 11 Kombinationen ändert es sich, wenn der Anteil der ersten Aktion zwischen 20 und 80 % variiert wird.
4. **Live:** ein einzelner Lauf mit 30 000 Schritten zum Selberrechnen.

## Kernaussage

Ohne Modell hängt es am Gedächtnis und am Lerner, wie nah er an die beste Regel kommt; wer nur zufällig probiert, landet bei einem berechenbaren Ziel, das oft nicht die beste Regel ist. Gemessen in elf Kombinationen aus Welt und Gedächtnis, nach 200 000 Schritten, mit auf 200 000 Schritte abgestimmten Einstellungen: Der jeweils beste der vier Lerner (je Kombination nachträglich gewählt) liegt im Median höchstens 0,1·D unter der besten gefundenen Regel in **7 von 11** (in allen 5 mit eigener Aktion im Gedächtnis, in 2 von 6 mit nur Meldungen); ganz erreicht er sie in 6 von 11. Der zufällig probierende Lerner kommt in **4 von 11** so nah (ganz in 3), bei den Gedächtnissen aus nur Meldungen in keiner. D ist der Belief-optimale Ertrag minus Ertrag ohne jede Meldung.

## Zahlen (200 000 Schritte, Abzinsung 0,95, „selbst gelernt“)

Ertrag = abgezinste Summe der Belohnungen ab dem Start-Belief. In Klammern: Läufe (von 30) höchstens 0,1·D unter der besten Regel, D = Belief-optimaler Ertrag minus Ertrag ohne jede Meldung. **Fett:** der Median liegt höchstens 0,1·D unter der besten Regel (nahe, nicht unbedingt ganz erreicht). „(gefunden)“: die beste Regel stammt aus einer Suche, nicht aus allen Belegungen. „Belief-optimal“ (Welt bekannt, alles Gesehene gemerkt) ist 19,4 (Tiger 0,85), 43,2 (Tiger 0,95) und 34,1 (Gang); blind −20,0 (Tiger) und 17,7 (Gang).

| Welt und Gedächtnis | beste Regel | Ziel bei zufälligem Probieren | konstant | abnehmend | optimistisch | zufällig |
|---|---|---|---|---|---|---|
| Tiger, Gehör 0,85: letzte drei Meldungen | −13,3 | −20,0 | −17,4 (9) | **−14,8 (29)** | −17,4 (8) | −20,0 (0) |
| Tiger, Gehör 0,85: letzte fünf Meldungen | 8,1 (gefunden) | −20,0 | −0,4 (5) | 3,4 (10) | −12,5 (0) | −20,0 (0) |
| Tiger, Gehör 0,85: letzte zwei Meldungen und eigene Aktionen | 12,0 (gefunden) | 12,0 | **12,0 (28)** | **12,0 (30)** | **12,0 (27)** | **12,0 (30)** |
| Tiger, Gehör 0,95: letzte drei Meldungen | 12,3 | −20,0 | **10,9 (24)** | **12,3 (27)** | **9,5 (22)** | −20,0 (0) |
| Tiger, Gehör 0,95: letzte fünf Meldungen | 31,2 (gefunden) | −20,0 | 10,4 (0) | 12,4 (1) | 2,7 (0) | −20,0 (0) |
| Tiger, Gehör 0,95: letzte Meldung und eigene Aktion | 33,6 | 33,6 | **33,6 (30)** | **33,6 (30)** | **33,6 (29)** | **33,6 (30)** |
| Tiger, Gehör 0,95: letzte zwei Meldungen und eigene Aktionen | 42,9 (gefunden) | 42,9 | **42,9 (30)** | **42,9 (30)** | **42,9 (29)** | **42,4 (30)** |
| Gang, Sensor 0,9: letzte drei Meldungen | 22,2 | −20,0 | −20,0 (0) | −20,0 (0) | −20,0 (0) | −20,0 (0) |
| Gang, Sensor 0,9: letzte fünf Meldungen | 29,3 (gefunden) | −20,0 | −20,0 (0) | −13,3 (0) | −20,0 (0) | −20,0 (0) |
| Gang, Sensor 0,9: letzte Meldung und eigene Aktion | 26,4 | 26,4 | **26,4 (30)** | **26,4 (30)** | **26,4 (30)** | **26,4 (30)** |
| Gang, Sensor 0,9: letzte zwei Meldungen und eigene Aktionen | 31,7 (gefunden) | 27,5 | **31,7 (23)** | **31,7 (29)** | **31,7 (18)** | 27,5 (7) |

## Wie man probiert

Ziel des zufällig probierenden Lerners, je Anteil der ersten Aktion (Tiger: hören, Gang: links; die übrigen Aktionen teilen den Rest), Protokoll „selbst gelernt“:

| Welt und Gedächtnis | 20 % | 30 % | 40 % | 50 % | 60 % | 70 % | 80 % |
|---|---|---|---|---|---|---|---|
| Tiger, Gehör 0,85: letzte drei Meldungen | −20,0 | −20,0 | −20,0 | −20,0 | −20,0 | −20,0 | −123,8 |
| Tiger, Gehör 0,85: letzte fünf Meldungen | −20,0 | −20,0 | −20,0 | −20,0 | −20,0 | −20,0 | −107,7 |
| Tiger, Gehör 0,85: letzte zwei Meldungen und eigene Aktionen | 12,0 | 12,0 | 12,0 | 12,0 | 12,0 | 12,0 | 12,0 |
| Tiger, Gehör 0,95: letzte drei Meldungen | −20,0 | −20,0 | −20,0 | −20,0 | −20,0 | −20,0 | −140,2 |
| Tiger, Gehör 0,95: letzte fünf Meldungen | −20,0 | −20,0 | −20,0 | −20,0 | −20,0 | −20,0 | −154,9 |
| Tiger, Gehör 0,95: letzte Meldung und eigene Aktion | 33,6 | 33,6 | 33,6 | 33,6 | 33,6 | 33,6 | 33,6 |
| Tiger, Gehör 0,95: letzte zwei Meldungen und eigene Aktionen | 42,9 | 42,9 | 42,9 | 42,9 | 42,9 | 42,9 | 42,9 |
| Gang, Sensor 0,9: letzte drei Meldungen | −20,0 | −20,0 | −20,0 | −20,0 | −20,0 | −20,0 | −20,0 |
| Gang, Sensor 0,9: letzte fünf Meldungen | −20,0 | −20,0 | −20,0 | −20,0 | −20,0 | −20,0 | −20,0 |
| Gang, Sensor 0,9: letzte Meldung und eigene Aktion | 26,4 | 26,4 | −20,0 | −20,0 | −20,0 | −20,0 | −20,0 |
| Gang, Sensor 0,9: letzte zwei Meldungen und eigene Aktionen | 31,7 | 27,5 | 27,5 | 27,5 | 26,9 | 26,9 | 26,9 |

## Mit geschenktem Anfang

Werden die kurzen Vorgeschichten aus dem Modell optimal gesetzt (Startfenster „eigen“, Median nach 200 000 Schritten, je Lerner getrennt abgestimmt), liefert der Anfang bei manchen Gedächtnissen aus nur Meldungen schon allein alles, was die Lerner erreichen (Tiger 0,85 mit drei Meldungen, beide Gang-Fälle). „Präfix allein“ heißt: in allen vollen Fenstern dieselbe feste Aktion, ohne Lernen. Deshalb führt die Demo „selbst gelernt“.

Die Lerner dieser Tabelle lernen in einem einzigen langen Lauf ohne Neustarts, das Gedächtnis ist zu Beginn mit dem Zeichen 0 gefüllt; nur bewertet wird mit den aus dem Modell gesetzten kurzen Vorgeschichten. Auch das Ziel bei zufälligem Probieren ist hier ohne Neustarts gerechnet; bei den Gedächtnissen aus nur Meldungen ist es ein anderes als oben, mit eigener Aktion dasselbe.

| Welt und Gedächtnis | beste Regel | Präfix allein | Ziel bei zufälligem Probieren (ohne Neustarts) | konstant | abnehmend | optimistisch | zufällig |
|---|---|---|---|---|---|---|---|
| Tiger, Gehör 0,85: letzte drei Meldungen | −13,3 | −14,8 | −14,8 | −14,8 | −14,8 | −14,8 | −14,8 |
| Tiger, Gehör 0,85: letzte fünf Meldungen | 8,1 (gefunden) | −12,7 | −12,7 | 0,8 | 4,6 | 0,3 | −12,7 |
| Tiger, Gehör 0,85: letzte zwei Meldungen und eigene Aktionen | 12,0 (gefunden) | −20,0 | 12,0 | 12,0 | 12,0 | 12,0 | 12,0 |
| Tiger, Gehör 0,95: letzte drei Meldungen | 12,3 | −11,3 | −11,3 | 12,3 | 12,3 | 12,3 | −11,3 |
| Tiger, Gehör 0,95: letzte fünf Meldungen | 31,2 (gefunden) | −6,5 | −6,5 | 8,7 | 21,0 | 20,1 | −6,5 |
| Tiger, Gehör 0,95: letzte Meldung und eigene Aktion | 33,6 | −20,0 | 33,6 | 33,6 | 33,6 | 33,6 | 33,6 |
| Tiger, Gehör 0,95: letzte zwei Meldungen und eigene Aktionen | 42,9 (gefunden) | −14,8 | 42,9 | 42,9 | 42,9 | 42,9 | 42,9 |
| Gang, Sensor 0,9: letzte drei Meldungen | 22,2 | −14,6 | −14,6 | −14,6 | −14,6 | −14,6 | −14,6 |
| Gang, Sensor 0,9: letzte fünf Meldungen | 29,3 (gefunden) | −10,2 | −10,2 | −10,2 | −10,2 | −10,2 | −10,2 |
| Gang, Sensor 0,9: letzte Meldung und eigene Aktion | 26,4 | −20,0 | 26,4 | 26,4 | 26,4 | 26,4 | 26,4 |
| Gang, Sensor 0,9: letzte zwei Meldungen und eigene Aktionen | 31,7 (gefunden) | −17,5 | 27,5 | 31,7 | 31,7 | 31,7 | 27,5 |

## Wie gemessen wird

* **Gedächtnis:** die letzten k Meldungen oder die letzten k Paare (eigene Aktion, Meldung), k ≤ 5.
* **Selbst gelernt:** nach jedem Schritt wird mit Wahrscheinlichkeit 0,05 neu begonnen (Start-Belief, leeres Gedächtnis); ein Leerzeichen steht für „noch nicht belegt“. So lernt der Lerner auch die kurzen Vorgeschichten selbst, ohne Modellwissen.
* **Vier Lerner:** konstant (Lernrate 0,02, 0,1 oder 0,3; ε 0,05 oder 0,2), abnehmend (Lernrate (1 + Besuche)^-ω, ω 0,6, 0,8 oder 1; ε 0,05 oder 0,2), optimistisch (wie konstant, Startwert 200), zufällig (ε = 1, Lernrate 1/(1 + Besuche), nicht abgestimmt).
* **Abstimmen und Messen getrennt:** je Kombination und Lerner auf den mittleren Ertrag nach 200 000 Schritten über 10 Läufe (Zufalls-Seed 5000), gemessen mit 30 neuen Läufen (Zufalls-Seed 9000), gepaart. Zufall nur SplitMix64.
* **Bewertung:** jede gelernte Tabelle exakt als Regler (lineares System über Zustand und Fenster), ohne Testläufe.
* **Beste Regel:** beste gefundene oder, wo vollständig aufgezählt, beste deterministische Regel derselben Klasse (Startfenster eigen).
* **Ziel bei zufälligem Probieren:** Ersatz-MDP auf den Fenstern mit der stationären Verteilung beim Probieren, Gleichstände mit gleichen Anteilen.

## Von Hand mitrechnen

Tiger, Gedächtnis „letzte Meldung und eigene Aktion“, gleich oft probiert. Es gibt nur zwei Lagen, gerade geöffnet (N) und gerade gehört (H):

V_N = max(−1 + 0,95·V_H, −45 + 0,95·V_N), V_H = max(−1 + 0,95·V_H, (110q − 100) + 0,95·V_N, (10 − 110q) + 0,95·V_N).

Für q = 0,95 ergibt das V_H = 36,41 und V_N = 33,59, gleich der besten Regel dieses Gedächtnisses. Für q = 0,85 bleibt nur Hören: V_N = V_H = −20. Öffnen nach einem Hinweis lohnt genau für q über 0,9 (bei 0,9 gleichauf mit Hören). Die Rechnung steht in `tests/test_hand.py`.

## Grenzen

* Tabellen-Q-Learning, 200 000 Schritte, 30 Läufe; keine Aussage über andere Lernraten, Funktionsnäherung oder Policy-Gradient.
* Zwei Welten in drei Einstellungen, Gedächtnis höchstens fünf Zeichen. Größere Welten, längere Gedächtnisse und andere Neustart-Wahrscheinlichkeiten sind nicht gemessen.
* „Beste Regel“ ist bei den längeren Gedächtnissen ein gefundener Wert (ein Lerner könnte ihn übertreffen); das beste Verfahren wird je Kombination nachträglich gewählt.
* Welcher Lerner vorn liegt, hängt vom Lernbudget ab: Nach 200 000 Schritten liegt der abnehmende im Median in keiner Kombination hinter einem anderen (allein vorn in 5, sonst gleichauf), nach 30 000 Schritten (mit den auf 200 000 Schritte abgestimmten Einstellungen) liegt der konstante in 5 Kombinationen allein vorn.
* Das Ziel bei zufälligem Probieren ist eine eigene Übertragung eines Konvergenzsatzes. Gemessen ist, dass der zufällige Lerner im Median in 10 von 11 Kombinationen auf diesem Ziel liegt; verglichen sind damit die gewählten Aktionen, nicht die Q-Werte, die nach 200 000 Schritten noch weit vom Grenzwert entfernt sein können.
* Die Demo sagt nicht, wie viel Gedächtnis man bräuchte; das zeigt [Wie weit zurück?](https://github.com/sebastianhanisch-net/gedaechtnis-fenster-demo) mit bekanntem Modell.

## Quellen

* Kara, A. D., und Yüksel, S. (2023): Convergence of Finite Memory Q-Learning for POMDPs and Near Optimality of Learned Policies under Filter Stability, [arXiv:2103.12158](https://arxiv.org/abs/2103.12158) (nur in Teilen gelesen; vor dem Zitieren am Original prüfen). Ihr Fenster besteht aus N + 1 Meldungen und N Aktionen; das Fenster hier ist ein anderes, die Rechnung eine eigene Übertragung.
* Singh, S. P., Jaakkola, T., und Jordan, M. I. (1994): Learning without state-estimation in partially observable Markovian decision processes (nur Kurzfassung gelesen).
* Hausknecht, M., und Stone, P. (2015): Deep recurrent Q-learning for partially observable MDPs, [arXiv:1507.06527](https://arxiv.org/abs/1507.06527) (nur Kurzfassung gelesen; dort ohne Tabellen).

## Neu rechnen

`python pml_vorrechnung.py` schreibt `pml_tabellen.json` (rund anderthalb Stunden auf einem belasteten Laptop, ein Faden). Einzelne Kombinationen: `python pml_vorrechnung.py tiger95_O3`, danach `python pml_vorrechnung.py zusammen`; `zusammen` braucht die Zwischendateien aller elf Kombinationen (Ordner `teile/`, nicht im Repo). `python tools/readme_tabellen.py` druckt die Tabellen dieser Seite.

## Tests

221 Tests (`pytest`): der vektorisierte Lerner bitgleich gegen eine schlichte Schleife mit eigenem SplitMix64; die Bewertung und die Grenzpolitik gegen eigene Rechnungen ohne die Mittel des Kerns; Handrechnung mit Brüchen; jede gespeicherte Tabelle gegen ihren Ertrag; die Zahlen dieser Seite; die App mit jeder Welt-und-Gedächtnis-Wahl in beiden Reitern und mit jedem Preset.

```
pip install -r requirements-dev.txt
pytest
streamlit run app.py
```

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).
