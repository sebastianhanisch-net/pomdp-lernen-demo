"""Die festen Texte der App (kurze Sätze für Einsteiger; die Formeln stehen im letzten Aufklapper)."""

TITEL = "🎓 Lernen, ohne alles zu sehen"

GITHUB = "https://github.com/sebastianhanisch-net"

REIHE = (
    f"Teil der Reihe „Teilbeobachtbare Entscheidungen“: [Reicht die letzte Meldung?]({GITHUB}/verdeckter-zustand-demo), [Wie sicher muss man sein?]({GITHUB}/belief-demo), "
    f"[Was ist ein Belief wert?]({GITHUB}/belief-wertfunktion-demo), [Abkürzungen beim Entscheiden unter Unsicherheit]({GITHUB}/punktbasiert-demo), "
    f"[Wie weit zurück?]({GITHUB}/gedaechtnis-fenster-demo) und [Welches Verfahren wann?]({GITHUB}/pomdp-verfahrenswahl-demo)."
)

EINLEITUNG = """
Manchmal sieht man den Zustand der Welt nicht und kennt auch ihre Regeln nicht: Man kann nur **ausprobieren**, hat eine verrauschte **Meldung** und eine **Belohnung**.
Ein Lerner (**Q-Learning** mit einer Tabelle) merkt sich dann nur eine kurze Vorgeschichte, sein **Gedächtnis**, etwa die letzten drei Meldungen.
Die Frage: **Findet er die beste Regel, die je Gedächtnisinhalt eine feste Aktion wählt?**
"""

SO_FUNKTIONIERT = """
1. **Zwei Welten.** Der **Tiger** sitzt hinter einer von zwei Türen: hören (kostet 1) sagt die richtige Seite nur mit einer gewissen Güte (0,85 oder 0,95), die richtige Tür bringt +10, die falsche −100; danach liegt er neu.
   Im **Gang** muss ein Lagerroboter am rechten Ende abliefern (+10, sonst −30), sein Sensor meldet „Stirnwand“ oder „Regalgang“ nur mit 0,9 richtig.
2. **Gedächtnis.** Der Lerner sieht nur das Fenster der letzten Meldungen (auf Wunsch mit seinen eigenen Aktionen). Für jedes Fenster führt er eine Zahl je Aktion.
3. **Vier Lerner.** Sie unterscheiden sich darin, wie schnell sie vergessen und wie sie ausprobieren: konstant, abnehmend, optimistisch und rein zufällig.
4. **Vergleich.** Jede gelernte Regel wird ohne Zufall genau ausgerechnet (Ertrag = abgezinste Summe der Belohnungen). Daneben stehen: die **beste Regel dieses Gedächtnisses**, das **Ziel bei zufälligem Probieren** (aus dem Modell berechnet), **blind** (ohne jede Meldung) und **Belief-optimal** (alles Gesehene gemerkt, Welt bekannt).
"""

LERNER_HINWEIS = (
    "**konstant:** gleichbleibende Lernrate. **abnehmend:** Lernrate sinkt mit jedem Besuch. **optimistisch:** alle Aktionen beginnen mit dem Wert 200, das drängt zum Probieren. "
    "**zufällig:** wählt jede Aktion gleich oft und mittelt die Erfahrungen (Lernrate 1 durch (1 + Zahl der Besuche)). Die ersten drei sind je Welt und Gedächtnis "
    "auf ihr bestes Ergebnis nach 200 000 Schritten abgestimmt, der zufällige nicht."
)

ABSTIMMUNG_KURZ_LAUF = "Bei 30 000 Schritten rechnen die Lerner mit den Einstellungen, die auf 200 000 Schritte abgestimmt sind; für 30 000 wurde nicht neu abgestimmt."

FACHTEIL_GESCHENKT = (
    "**Mit geschenktem Anfang (Startfenster eigen), Median nach 200 000 Schritten** (getrennt abgestimmt). Diese Lerner lernen in einem einzigen langen Lauf "
    "**ohne Neustarts**, das Gedächtnis ist zu Beginn mit dem Zeichen 0 gefüllt; nur bewertet wird mit den aus dem Modell gesetzten kurzen Vorgeschichten. "
    "Auch das Ziel bei zufälligem Probieren ist hier ohne Neustarts gerechnet; bei den Gedächtnissen aus nur Meldungen ist es ein anderes als oben, mit eigener Aktion dasselbe. „Präfix allein“: nur der geschenkte Anfang, "
    "in allen vollen Fenstern dieselbe feste Aktion, ohne Lernen."
)

BALKEN_ERLAEUTERUNG = (
    "Balken: mittlerer Lauf (Median) von 30 Läufen; Strich: kleinster und größter Lauf. Ertrag = Summe der Belohnungen auf Dauer, spätere Schritte mit 0,95 je Schritt "
    "abgezinst, ab dem Start-Belief (die Welt ist zu Beginn gleichverteilt unbekannt). Jede gelernte Regel wird exakt bewertet, nicht mit Zufallsläufen."
)

ERKLAERUNG_ANTEIL = (
    "Der Lerner, der nur zufällig probiert, kommt bei vielen Schritten auf eine Regel, die man aus dem Modell ausrechnen kann. Wie oft er welche Aktion probiert, "
    "gehört zu dieser Rechnung. Hier ändert sich der Anteil der ersten Aktion (beim Tiger: hören, im Gang: links), die übrigen Aktionen teilen den Rest gleich."
)

GRENZEN = """
* Tabellen-Q-Learning auf einem Fenster, Abzinsung 0,95, 200 000 Lernschritte, 30 Läufe je Kombination. Gelernt wird mit Neustarts (nach jedem Schritt mit Wahrscheinlichkeit 0,05 von vorn, Gedächtnis leer), damit der Lerner auch den Anfang eines Laufs selbst lernt.
* Keine Aussage über andere Lernraten als die abgestimmten, über Funktionsnäherung oder Policy-Gradient.
* Zwei Welten (Tiger mit Gehör 0,85 und 0,95, Gang mit Sensor 0,9), Gedächtnis höchstens fünf Zeichen. Größere Welten und längere Gedächtnisse sind nicht gemessen.
* „Beste Regel dieses Gedächtnisses“ ist bei den längeren Gedächtnissen ein **gefundener** Wert aus einer Suche (ein Lerner könnte ihn übertreffen); das beste Verfahren wird je Kombination nachträglich gewählt.
* Welcher Lerner vorn liegt, hängt vom Lernbudget ab: Nach 200 000 Schritten liegt der abnehmende im Median in keiner Kombination hinter einem anderen (allein vorn in 5, sonst gleichauf), nach 30 000 Schritten (mit den auf 200 000 Schritte abgestimmten Einstellungen) liegt der konstante in 5 Kombinationen allein vorn.
* Das „Ziel bei zufälligem Probieren“ ist eine Übertragung eines Konvergenzsatzes (Kara und Yüksel 2023, dort mit etwas anderem Fenster). Verglichen sind die gewählten Aktionen, nicht die Q-Werte: Diese können nach 200 000 Schritten noch weit vom Grenzwert entfernt sein.
"""

FACHTEIL_STARTFENSTER = """
**Startfenster.** Am Anfang eines Laufs ist das Gedächtnis noch leer. Drei Möglichkeiten: Der Lerner lernt die kurzen Vorgeschichten selbst, ein Leerzeichen steht für „noch nicht belegt“ (**selbst gelernt**, so misst diese Demo).
Die kurzen Vorgeschichten werden aus dem Modell optimal gesetzt (**eigen**, ein geschenkter Anfang). Oder das Fenster wird mit dem Zeichen 0 aufgefüllt (**null**), bei Gedächtnissen mit eigener Aktion ist das eine erfundene Meldung.
Die Frage, wie weit ein Fenster mit bekanntem Modell reicht, gehört zur Demo [Wie weit zurück?]({github}/gedaechtnis-fenster-demo); die Tabelle unten zeigt nur, wie viel der geschenkte Anfang beim Lernen beiträgt.
"""

FACHTEIL_LERNER = """
**Lerner und Abstimmung.** Jeder Lerner führt Q[Fenster, Aktion]. Gleiche Höchstwerte (Rand 1e-12) löst ein eigener Zufallsstrom. Konstant: Lernrate 0,02, 0,1 oder 0,3, ε 0,05 oder 0,2. Abnehmend: Lernrate (1 + Besuche)^-ω mit ω 0,6, 0,8 oder 1, ε 0,05 oder 0,2.
Optimistisch: wie konstant, Startwert 200 (größte Belohnung 10 durch 1 − 0,95). Zufällig: ε = 1, Lernrate 1/(1 + Besuche), nicht abgestimmt.
Abgestimmt wird je Welt, Gedächtnis und Lerner auf den mittleren Ertrag nach 200 000 Schritten über 10 Läufe (Zufalls-Seed 5000), gemessen wird mit 30 neuen Läufen (Zufalls-Seed 9000). Derselbe Lauf bekommt in jedem Lerner dieselben Zufallszahlen. Alle Zahlen kommen aus dem eigenen SplitMix64-Zufall.

**Bewertung.** Die gelernte Tabelle mit ihren Zufallsentscheidungen wird als Regler exakt bewertet (lineares System über Zustand und Fenster). Das Ziel bei zufälligem Probieren wird dagegen mit gleichen Anteilen bei Gleichstand bewertet.

**Konvergenz.** Kara und Yüksel (2023) zeigen: Lernt man Q auf einem Fenster mit Lernrate 1/(1 + Besuche) und unabhängiger zufälliger Erkundung, werden die Paare aus Fenster und Aktion unendlich oft besucht und hat der versteckte Zustand dabei eine eindeutige stationäre Verteilung, dann konvergiert Q gegen den Fixpunkt einer Ersatz-MDP auf den Fenstern. Ihr Fenster besteht aus N + 1 Meldungen und N Aktionen; das Fenster hier (k Paare oder k Meldungen) ist ein anderes, die Rechnung ist deshalb eine eigene Übertragung. Vor dem Zitieren am Original prüfen.
"""

FACHTEIL_HAND = """
**Von Hand (Tiger, Gedächtnis „letzte Meldung und eigene Aktion“, gleich oft probiert).** Es gibt nur zwei Lagen: gerade geöffnet (N) und gerade gehört (H). Dann gilt
V_N = max(−1 + 0,95·V_H, −45 + 0,95·V_N) und V_H = max(−1 + 0,95·V_H, (110q − 100) + 0,95·V_N, (10 − 110q) + 0,95·V_N).
Für q = 0,95 ergibt das V_H = 36,41 und V_N = 33,59, genau die beste Regel dieses Gedächtnisses. Für q = 0,85 bleibt nur Hören: V_N = V_H = −20. Öffnen nach einem Hinweis lohnt genau für q über 0,9 (bei 0,9 gleichauf mit Hören).
"""

FORMELN_LESEHILFE = """
**Gegeben:** eine Welt mit verstecktem Zustand, Aktionen, Meldungen und Belohnung; der Lerner kennt sie nicht. **Gesucht:** eine Regel, die aus dem Fenster der letzten Zeichen eine Aktion wählt und möglichst viel Ertrag bringt.

| Symbol | Bedeutung |
|---|---|
| s, a, o | versteckter Zustand, Aktion, Meldung |
| w, w' | Fenster (Gedächtnis) jetzt und nach dem Schritt |
| r, γ | Belohnung, Abzinsung 0,95 |
| α | Lernrate |
| V\\* | Belief-optimaler Ertrag (Welt bekannt, alles gemerkt) |
"""

FORMELN = (
    r"Q(w,a) \leftarrow Q(w,a) + \alpha\,\big[r + \gamma \max_{a'} Q(w',a') - Q(w,a)\big]",
    r"\bar r(w,a) = \sum_s \nu(s\mid w)\,R(s,a), \qquad \bar P(o\mid w,a) = \sum_{s,s'} \nu(s\mid w)\,T(s'\mid s,a)\,Z(o\mid a,s')",
    r"Q^\ast(w,a) = \bar r(w,a) + \gamma \sum_o \bar P(o\mid w,a)\, \max_{a'} Q^\ast(w \circ (a,o), a')",
    r"g = \frac{V^\ast - V}{V^\ast - V_{\text{blind}}}",
)
FORMELN_UNTERSCHRIFT = (
    "Erste Zeile: die Lernregel. Zweite und dritte Zeile: die Ersatz-MDP des zufälligen Probierens; ν(s | w) ist die stationäre Verteilung des versteckten Zustands, wenn das Fenster w vorliegt "
    "(beim Probieren mit festen Anteilen, mit Neustarts). Vierte Zeile: der verfehlte Anteil des Beobachtungswerts g (0 = so gut wie Belief-optimal, 1 = so gut wie blind, über 1 = schlechter als blind)."
)

FOOTER = (
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning "
    "([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html)."
)
