# Neugier und das Flackerlicht: wann ein Bonus hängen bleibt – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-neugier-flackerlicht-demo.streamlit.app/)**

Teil der Reihe „Erkunden bei seltener Belohnung“ in der „Konzepte“-Reihe der Website „Sebastian Hanisch – Operations Research und Machine Learning“:
[Würfeln reicht nicht](https://github.com/sebastianhanisch-net/wuerfeln-reicht-nicht-demo) →
[Woher kommt der Antrieb?](https://github.com/sebastianhanisch-net/zaehler-oder-optimismus-demo) →
[Das Unbekannte zuerst: R-Max](https://github.com/sebastianhanisch-net/rmax-demo) →
[Suchen oder bleiben?](https://github.com/sebastianhanisch-net/vorwissen-beim-erkunden-demo) →
[Neugier und das Flackerlicht](https://github.com/sebastianhanisch-net/neugier-flackerlicht-demo) (diese Demo) →
[Welches Verfahren, wenn die Belohnung selten ist?](https://github.com/sebastianhanisch-net/erkunden-verfahrenswahl-demo)

Ein Lernender bekommt für **Überraschung** eine Zusatzbelohnung. Eine Lampe, die zufällig flackert, überrascht jedes Mal und lehrt nichts. Die Demo
zeigt, ab welcher Bonusstärke er davor sitzen bleibt, ob er wieder loskommt, und ob ein Bonus beim Suchen überhaupt hilft.

## Warum dieses Problem

„Neugier“ als Zusatzbelohnung für Überraschung klingt nach einer einfachen Lösung für seltene Belohnungen. Zufall in der Welt überrascht aber auch,
obwohl man daraus nichts lernt. Die Kernfrage: ab welcher Stärke des Bonus bleibt der Lernende am Zufall hängen, und kann man die Stelle vorher
ausrechnen?

## Modell

* **Welt:** drei Räume zu 5 × 5 Feldern nebeneinander, zwischen Nachbarn je eine Tür; Start links unten, Ziel rechts oben, Belohnung 1, danach zurück zum Start, Abzinsung 0,99.
  Auf einem Feld der oberen Zeile des ersten Raums zeigt die Aktion „oben“ eine von W gleich wahrscheinlichen Anzeigen; die Anzeige gehört zum
  Zustand (mit W = 50 sind es 126 Zustände).
* **Lernender:** Q-Learning mit Tabelle, Lernrate 1, gierig; optimistischer Startwert β ln S/(1−γ) (beim Zählbonus β/(1−γ)).
* **Boni:** Vorhersagefehler −ln p̂ mit p̂ = (c + κ)/(n + κS), κ = 1; Zählbonus β/√n; Lernfortschritt (Abnahme des Fehlers durch die neue
  Beobachtung). Alle mal β.
* **Schwelle** für den Vorhersagefehler: β* = (1 − γ) · min(Startwert, V*) / ln W, V* der Wert besten Verhaltens vom Lampenfeld aus (immer wieder
  zum Ziel).

Die Formeln stehen im 📐-Aufklapptext der App.

## Methodik

Gezählt werden Schritte in der Umgebung. Mess-Zufalls-Seeds 3000 bis 3029 (30 Lager), 100 000 Schritte je Lauf, wenn nichts anderes steht.
„**Sitzt**“ heißt: in den letzten 10 % der Schritte mindestens 50 % der Zeit auf dem Lampenfeld. „**Gelöst**“ heißt: der gierige Weg erreicht,
exakt ausgewertet, mindestens 95 % des bestmöglichen Werts am Start, erstmals nachdem die Belohnung einmal gesehen wurde (geprüft etwa alle 1 %
der bisherigen Schritte); „ungelöst“ zählt Läufe, die das im Budget nicht schaffen. Die langen Reihen sind vorgerechnet (`tools/nfl_messen.py`, Ergebnisse in `daten/`); die App rechnet in Reiter 1 zwei Läufe
selbst.

## Befunde (gemessen, keine Behauptungen)

### Die Schwelle

Über die 30 Lager reicht V* am Lampenfeld von 3,24 bis 4,72, Median 4,36; die Schwelle wird je Lager mit seinem V* berechnet und ist bei W = 50 im Median β* = 0,011.

Bei W = 50 (je Zelle: mittlerer Anteil am Flackerfeld in den letzten 10 %, beim Vorhersagefehler auch die Läufe, die sitzen, und überall die
ungelösten Läufe von 30):

| β | Vorhersagefehler: Anteil, sitzen, ungelöst | Zählbonus: Anteil, ungelöst | Lernfortschritt: Anteil, ungelöst |
|---|---|---|---|
| 0,0010 | 0,6 %, 0, 5 | 0,4 %, 2 | 0,5 %, 1 |
| 0,0080 | 0,7 %, 0, 5 | 0,4 %, 2 | 0,4 %, 0 |
| 0,0090 | 2,9 %, 0, 5 | 0,4 %, 2 | 0,3 %, 0 |
| 0,010 | 15,1 %, 4, 3 | 0,4 %, 2 | 0,4 %, 0 |
| 0,011 | 29,5 %, 8, 0 | 0,4 %, 2 | 0,3 %, 0 |
| 0,012 | 56,9 %, 15, 1 | 0,4 %, 2 | 0,3 %, 0 |
| 0,013 | 94,4 %, 30, 2 | 0,4 %, 2 | 0,3 %, 0 |
| 0,020 | 98,6 %, 30, 19 | 0,4 %, 2 | 0,7 %, 0 |
| 0,050 | 98,7 %, 30, 30 | 0,6 %, 0 | 13,7 %, 8 |
| 0,1 | 98,8 %, 30, 30 | 2,2 %, 0 | 30,2 %, 30 |
| 0,3 | 99,2 %, 30, 30 | 23,2 %, 30 | 34,0 %, 30 |
| 1 | 98,1 %, 30, 30 | 29,7 %, 30 | 34,1 %, 30 |

Zählbonus und Lernfortschritt sitzen in keiner dieser Zeilen (kein Lauf erreicht 50 %); bei großem β verlieren sie aber das Ziel.

**Sprung über die Zahl der Anzeigen W** (Vorhersagefehler, optimistischer Start: Läufe von 30, die sitzen, bei β = f × β* mit der Schwelle β* des
jeweiligen Lagers; die Spalte β* nennt den Median über die 30 Lager):

| W | β* | f = 0,5 | 0,85 | 1,0 | 1,15 | 1,4 | 2,0 | 3,0 |
|---|---|---|---|---|---|---|---|---|
| 2 | 0,063 | 0 | 0 | 0 | 0 | 13 | 30 | 30 |
| 5 | 0,027 | 0 | 0 | 0 | 30 | 30 | 30 | 30 |
| 10 | 0,019 | 0 | 0 | 0 | 30 | 30 | 30 | 30 |
| 20 | 0,015 | 0 | 0 | 0 | 30 | 30 | 30 | 30 |
| 50 | 0,011 | 0 | 0 | 0 | 30 | 30 | 30 | 30 |
| 100 | 0,0095 | 0 | 0 | 1 | 30 | 30 | 30 | 30 |
| 200 | 0,0082 | 7 | 7 | 7 | 21 | 30 | 30 | 30 |

Für W = 5 bis 100 springt der Anteil zwischen β* und 1,15 × β*. Bei W = 2 springt er erst später, bei W = 200 sitzen schon unter der Schwelle
einige Läufe (meist vorübergehend, siehe unten).

**Fester Startwert** (die Schwelle nutzt dann min(Startwert, V*): nur ein Startwert unter V* senkt sie, 10 liegt darüber und lässt sie wie beim
optimistischen Start; dieselbe Zählung, β = f × β* je Lager, Spalte β* wieder der Median):

| Startwert | W | β* | f = 0,85 | 1,0 | 1,15 | 1,4 |
|---|---|---|---|---|---|---|
| 1 | 50 | 0,0026 | 0 | 30 | 30 | 30 |
| 2 | 50 | 0,0051 | 0 | 30 | 30 | 30 |
| 10 | 50 | 0,011 | 0 | 0 | 28 | 30 |
| 2 | 10 | 0,0087 | 0 | 30 | 30 | 30 |
| 2 | 200 | 0,0038 | 0 | 30 | 30 | 30 |
| 1 | 2 | 0,014 | 0 | 29 | 30 | 30 |
| 1 | 200 | 0,0019 | 0 | 30 | 30 | 30 |
| 10 | 10 | 0,019 | 0 | 0 | 30 | 30 |
| 10 | 200 | 0,0082 | 27 | 30 | 30 | 30 |

Bei Startwert 10 (über V*) und W = 200 sitzen nach 100 000 Schritten auch unter der Formel die meisten Läufe (27 von 30 bei 0,85 × β*). Das ist
vorübergehend: nach 300 000 Schritten sitzt keiner mehr (0 von 30), und nach 1 000 000 hat jeder das Lager gelöst.

**Zählbonus und Lernfortschritt** bei β = 1, 2 und 5 × β*: der Zählbonus sitzt bei keinem W (mittlerer Anteil höchstens 1 %), der
Lernfortschritt nur bei W = 200 und β = 5 × β* (30 von 30).

### Vorübergehend oder für immer

Anteil am Flackerfeld in den letzten 10 % (Mittel über 30 Läufe), je Laufdauer:

| Fall | 30 000 Schritte | 100 000 Schritte | 300 000 Schritte | 1 000 000 Schritte |
|---|---|---|---|---|
| Vorhersagefehler, β = 0,02 (W = 50) | 70 % (30 von 30 sitzen) | 99 % (30 von 30 sitzen) | 100 % (30 von 30 sitzen) | 100 % (30 von 30 sitzen) |
| Vorhersagefehler, β = 1,15 × Schwelle (W = 50) | 38 % (3 von 30 sitzen) | 95 % (30 von 30 sitzen) | 100 % (30 von 30 sitzen) | 100 % (30 von 30 sitzen) |
| Vorhersagefehler, β = 0,5 × Schwelle (W = 200) | 90 % (30 von 30 sitzen) | 29 % (7 von 30 sitzen) | 4 % (0 von 30 sitzen) | 4 % (0 von 30 sitzen) |
| Zählbonus, β = 0,3 (W = 50) | 30 % (0 von 30 sitzen) | 23 % (0 von 30 sitzen) | 1 % (0 von 30 sitzen) | 0 % (0 von 30 sitzen) |
| Zählbonus, β = 1 (W = 50) | 31 % (0 von 30 sitzen) | 30 % (0 von 30 sitzen) | 6 % (0 von 30 sitzen) | 1 % (0 von 30 sitzen) |
| Zählbonus, β = 5 × Schwelle (W = 200) | 0 % (0 von 30 sitzen) | 0 % (0 von 30 sitzen) | 0 % (0 von 30 sitzen) | 0 % (0 von 30 sitzen) |
| Lernfortschritt, β = 0,05 (W = 50) | 33 % (0 von 30 sitzen) | 14 % (0 von 30 sitzen) | 0 % (0 von 30 sitzen) | 0 % (0 von 30 sitzen) |
| Lernfortschritt, β = 1 (W = 50) | 32 % (0 von 30 sitzen) | 34 % (0 von 30 sitzen) | 24 % (0 von 30 sitzen) | 0 % (0 von 30 sitzen) |
| Lernfortschritt, β = 5 × Schwelle (W = 200) | 57 % (26 von 30 sitzen) | 58 % (30 von 30 sitzen) | 0 % (0 von 30 sitzen) | 0 % (0 von 30 sitzen) |

In den beiden Fällen mit W = 50 über der Schwelle (β = 0,02 und 1,15 × Schwelle) sitzen auch nach 1 000 000 Schritten alle 30 Läufe. Bei
Zählbonus und Lernfortschritt steht er nach 1 000 000 Schritten in allen gemessenen Fällen weniger als 2 % der Zeit am Flackerfeld: ihr Bonus geht
mit den Besuchen gegen null, der Vorhersagefehler an der Lampe dagegen nur auf ln W. Die mittlere gemessene Überraschung je Flackerschritt liegt
beim 1,006- bis 1,045-Fachen von ln W (W = 2, 10, 50, 200).

**Unter der Schwelle bei W = 200** (optimistischer Start): nach 100 000 Schritten sitzen bei 0,5, 0,85 und 0,95 × β* 7, 7 und 6 von 30 Läufen. Bei
0,5 und 0,85 × β* sitzt nach 300 000 und nach 1 000 000 Schritten keiner mehr. Bei 0,95 × β* sitzt auch nach 1 000 000 Schritten ein Lauf
(Zufalls-Seed 3010): knapp unter der Schwelle kann er also auch länger hängen bleiben.

### Hilft ein Bonus beim Suchen?

Median der Schritte bis gelöst, in Klammern ungelöste Läufe von 30 (100 000 Schritte):

| Verfahren | Lager ohne Lampe | Lager mit Lampe (W = 50) |
|---|---|---|
| kein Bonus, Startwert 1 | 3 249 (3) | 6 130 (3) |
| Zählbonus, β = 0,01 | 3 514 (4) | 5 981 (2) |
| Vorhersagefehler, β = 0,01 | 3 782 (2) | 12 694 (3) |
| Lernfortschritt, β = 0,01 | 3 313 (0) | 5 981 (0) |
| Vorhersagefehler, β = 0,008 | 3 782 (4) | 12 694 (5) |

**Nachgestimmt** (Raster α, Startwert und β, gewählt auf den Zufalls-Seeds 1100 bis 1129 nach wenigsten Ausfällen, dann Median; gemessen auf 3000 bis
3029):

| Nachgestimmt | Lager ohne Lampe | Lager mit Lampe (W = 50) |
|---|---|---|
| kein Bonus, nur Startwert | 4 604 (1), α = 0,5, Start 1 | 13 674 (3), α = 0,3, Start 3 |
| Zählbonus | 4 720 (1), α = 0,5, Start 3, β = 0,0010 | 29 362 (1), α = 0,1, Start 0,3, β = 0,0010 |
| Vorhersagefehler | 4 837 (1), α = 0,5, Start 1, β = 0,0010 | 34 940 (1), α = 0,1, Start 1, β = 0,0010 |
| Lernfortschritt | 3 313 (1), α = 1, Start 1, β = 0,0010 | 29 514 (2), α = 0,1, Start 0,3, β = 0,0010 |

Keiner der gemessenen Boni ist beim Median deutlich besser als gar kein Bonus mit Startwert 1 (3 249 bzw. 6 130 Schritte). Mit Lampe sind die
nachgestimmten Boni beim Median rund doppelt so langsam, das 2,1- bis 2,6-Fache des nachgestimmten Verfahrens ohne Bonus, verlieren aber etwas
weniger Läufe (1 bis 2 statt 3). Gewählt wurde bei jedem Bonus das kleinste β des Rasters; mit noch kleinerem β kann der Abstand kleiner sein. Mit dem
festen β = 0,01 verliert der Lernfortschritt keinen Lauf (ohne Bonus 3). Solche Unterschiede bei wenigen Läufen sind mit 30 Lagern nicht gesichert.

### Lernrate und Glättung

Vorhersagefehler, W = 50: Läufe von 30, die sitzen.

| Lernrate, Glättung | β = 0,008 | 0,01 | 0,012 | 0,016 | 0,02 |
|---|---|---|---|---|---|
| α = 1, κ = 1 | 0 | 4 | 15 | 30 | 30 |
| α = 0,5 | 0 | 2 | 15 | 30 | 30 |
| α = 0,1 | 1 | 1 | 17 | 29 | 26 |
| κ = 0,01 | 0 | 5 | 15 | 30 | 30 |

In allen vier Zeilen sitzen bei β = 0,008 und 0,01 höchstens 5 von 30 Läufen, bei β = 0,012 sind es 15 bis 17 und bei β = 0,016 und 0,02
mindestens 26.

## Ehrliche Grenzen

* Gemessen ist eine Welt (drei Räume, eine Lampe), eine Belohnung, eine Tabelle. Ob die Zahlen anderswo gelten, ist nicht gemessen.
* Die Formel setzt gleich wahrscheinliche Anzeigen voraus (ln W). Bei schiefer Verteilung müsste die Entropie stehen; nicht gemessen.
* Die Formel trifft nicht in jedem Fall: W = 2 springt erst später; bei W = 200 sitzen Läufe schon darunter (bei 0,95 × β* einer von 30 auch nach
  1 000 000 Schritten), mit Startwert 10 die Mehrheit
  (nach 100 000 Schritten, später nicht mehr). Bei festem Startwert und sehr großem β sitzen wieder weniger Läufe (Startwert 1, W = 50: bei
  β = 0,02, rund 8 × β*, noch 28 von 30; bei β = 0,05 noch 14, bei β = 1 einer).
* „Für immer“ heißt nur: bis 1 000 000 Schritte.
* Lerner ohne Modell: ein planender Lerner mit demselben Bonus ist nicht gemessen.
* Die Zahlen β der drei Boni sind nicht vergleichbar (verschiedene Größen).
* Nicht gezeigt: Zufallsnetze als Vorhersageziel (RND), Modelle, die nur das Beeinflussbare vorhersagen, und das Abziehen der Zufallsstreuung.
* Die Literatur ist in Teilen gelesen, die genutzten Stellen am Volltext (Liste im Fachteil der App).

## Verifikation

* **Kern:** die gemeinsamen Dateien der Reihe (`rw_rng.py`, `ek_*.py`) sind per SHA-256 festgehalten (`tests/test_kern.py`).
* **Zweiter Rechenweg:** V* aus eigenen Weglängen gegen die Politik-Iteration, die Schwelle auf einer Kleinstwelt per Wertiteration, die Boni und
  Q-Werte aus der Schrittspur nachgerechnet (`tests/test_oracle_schwelle.py`, `tests/test_hand.py`).
* **Aussagen:** die Tabellen und Kennzahlen dieses Textes werden in `tests/test_claims.py` gegen die Dateien unter `daten/` geprüft.
* **Oberfläche:** AppTest (jedes Preset, Regler an den Rändern, Permalink, Layout, Footer), Verdikte und Presets.

## Dateistruktur

| Datei | Zweck |
|---|---|
| `app.py` | Streamlit-Oberfläche |
| `nfl_welt.py`, `nfl_lerner.py`, `nfl_schwelle.py` | Welt, ein Lauf, Schwelle |
| `nfl_vorrechnung.py`, `daten/` | vorgerechnete Messreihen lesen |
| `nfl_auswertung.py` | Zahlenschreibweise und Verdikte |
| `nfl_texte.py`, `nfl_plots.py` | Texte und Bilder |
| `nfl_constants.py`, `nfl_presets.py`, `nfl_layout.py` | Konstanten, Presets und Permalink, Kopf |
| `rw_rng.py`, `ek_*.py` | gemeinsame Rechendateien der Reihe |
| `modul_frisch.py` | lädt Hilfsmodule nach einem Update neu |
| `tools/nfl_messen.py` | schreibt die Dateien in `daten/` neu |

## Bewusst nicht umgesetzt

* Kein Regler für die Größe der Welt oder die Zahl der Räume: eine Welt, damit die Zahlen vergleichbar bleiben.
* Keine neuronalen Boni (RND, inverse Modelle): die Frage ist hier mit Tabellen klar zu beantworten.

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Messreihen neu rechnen (einige Stunden, drei Prozesse): `python tools/nfl_messen.py`.

Gebaut mit Streamlit, Plotly und NumPy.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zur Reihe: [Erkunden bei seltener Belohnung](https://sebastianhanisch.net/konzepte-erkunden.html).
