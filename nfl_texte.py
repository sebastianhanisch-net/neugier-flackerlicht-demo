"""Alle längeren Texte der App. Zahlen aus Messreihen kommen aus daten/*.csv (nfl_vorrechnung), nichts ist abgetippt."""

import math

import nfl_auswertung as A
import nfl_constants as C
import nfl_lerner as L
import nfl_vorrechnung as V

INTRO = """
Ein Lernender bekommt für **Überraschung** eine Zusatzbelohnung, einen **Bonus**, damit er nicht immer dasselbe tut. Was aber, wenn etwas jedes Mal
überrascht und trotzdem nichts lehrt, wie eine **Lampe, die zufällig flackert**? Diese Demo zeigt, ab welcher Bonusstärke er vor der Lampe sitzen
bleibt, und bei welchem Bonus er wieder loskommt.

**„Neugier“ heißt hier:** eine Zusatzbelohnung für selten Probiertes, schlecht Vorhergesagtes oder beim Vorhersagen Gelerntes. Nicht gemeint ist das
zufällige Würfeln (ε) oder ein Bonus, der die Auswahl eines einzelnen Spielautomaten lenkt.

Am Ende der Seite: **Fachteil**, **Wo die Annahmen enden** und **Mathematische Formulierung**.
"""

AUFBAU = """
1. **Das Lager:** drei Räume zu 5 × 5 Feldern nebeneinander, zwischen Nachbarn je eine Tür. Er startet links unten; wer rechts oben ankommt, bekommt die Belohnung 1 und beginnt
   wieder am Start. Vorher sieht er nie eine Belohnung.
2. **Die Lampe:** auf einem Feld der oberen Zeile im ersten Raum zeigt die Aktion „oben“ (gegen die Wand) eine von **W = 50** zufälligen Anzeigen.
   Die Anzeige gehört zum Zustand: für den Lernenden ist jede Anzeige ein eigener Zustand.
3. **Der Lernende:** Q-Learning mit Tabelle. Er nimmt immer die Aktion mit dem höchsten geschätzten Wert. Zu Anfang bewertet er jede Aktion mit einem
   Startwert, der mit der Bonusstärke wächst (**optimistischer Startwert**). Bei starkem Bonus liegt er weit über allem, was das Lager hergibt, und er
   versucht auch Unprobiertes.
4. **Drei Boni:**
   * **Vorhersagefehler:** je überraschender der Nachfolger nach dem bisher Gesehenen war, desto mehr.
   * **Zählbonus:** β geteilt durch die Wurzel der Zahl der bisherigen Versuche.
   * **Lernfortschritt:** wie sehr diese Beobachtung die Vorhersage verbessert hat.
5. **„Sitzt an der Lampe“** heißt: in den letzten 10 % der Schritte steht er mindestens die halbe Zeit auf dem Lampenfeld.
"""

SCHWELLE_EINLEITUNG = """
Die Lampe überrascht jedes Mal mit etwa ln W. Wer dafür β·ln W bekommt, kann sich an der Lampe dauerhaft den Wert β·ln W / (1 − γ) holen.
Lohnt sich das mehr als der Weg zum Ziel, müsste er sitzen bleiben. Daraus folgt eine **Schwelle** β*; wie gut sie trifft, zeigt das Bild, die
Rechnung und die Ausnahmen stehen im Fachteil.
"""


def beta_name(stufe):
    if stufe == "u":
        return f"knapp darunter ({A.zahl(C.FAKTOR_UNTER)} × Schwelle)"
    if stufe == "o":
        return f"knapp darüber ({A.zahl(C.FAKTOR_UEBER)} × Schwelle)"
    return stufe.replace(".", ",")


def lager_satz(seed, v_lampe, bstern, beta, bonus, startwert):
    anfang = (f"Lager mit Zufalls-Seed {seed}. Vom Lampenfeld aus ist bestes Verhalten (immer wieder zum Ziel) V* = {A.zahl(v_lampe)} wert; die Schwelle ist "
              f"β* = {A.beta_text(bstern)}. Eingestellt: β = {A.beta_text(beta)}, das ist das {A.zahl(beta / bstern, 2)}-Fache der Schwelle. "
              f"Startwert jeder Aktion: {A.zahl(startwert)}.")
    if bonus != "fehler":
        anfang += " Die Schwelle gilt für den Vorhersagefehler; beim gewählten Bonus bedeutet dieselbe Zahl etwas anderes."
    return anfang


def vergleich_satz(ohne):
    """Vergleichslinie ohne Bonus (Startwert 1, sonst gleich)."""
    satz = f"Zum Vergleich ohne Bonus (Startwert 1, sonst gleich): am Flackerfeld {A.prozent(ohne.anteil_ende, 1)}, "
    satz += f"erste Belohnung nach {A.tausend(ohne.treffer)} Schritten, " if ohne.treffer is not None else "keine Belohnung, "
    if ohne.geloest_nach is not None:
        satz += f"gelöst nach {A.tausend(ohne.geloest_nach)} Schritten"
    else:
        satz += f"in {A.tausend(C.BUDGET)} Schritten nicht gelöst"
    if ohne.geloest_nach is None:
        satz += ". Nicht an der Lampe zu sitzen heißt noch nicht gelöst"
    return satz + "."


def formel_mit_zahlen(werte, start):
    vmin, vmed, vmax = V.v_lampe_spanne()
    b = V.beta_stern_median(werte, start)
    if start == "opt":
        g = (f"V* (der Wert besten Verhaltens vom Lampenfeld aus, immer wieder zum Ziel; über die 30 Lager {A.zahl(vmin)} bis {A.zahl(vmax)}, "
             f"Median {A.zahl(vmed)})")
    elif float(start) < vmin:
        g = f"der Startwert {start} (kleiner als V* in allen 30 Lagern)"
    elif float(start) > vmax:
        g = f"V* (der Startwert {start} liegt darüber; V* im Median {A.zahl(vmed)})"
    else:
        g = f"der kleinere von Startwert {start} und V*"
    return (f"**Formel:** β* = (1 − γ) · min(Startwert, V*) / ln W = 0,01 · min(Startwert, V*) / ln {werte}. Hier zählt {g}. "
            f"Die Messung nimmt β als Vielfaches der Schwelle des jeweiligen Lagers; im Median über die 30 Lager ist β* = **{A.beta_text(b)}**.")


def dauer_tabelle():
    kopf = "| Fall | " + " | ".join(f"{A.tausend(b)} Schritte" for b in C.BUDGETS) + " |"
    zeilen = [kopf, "|" + "---|" * (len(C.BUDGETS) + 1)]
    for fall, name in C.DAUER_NAMEN.items():
        zellen = []
        for b in C.BUDGETS:
            e = V.dauer_ende(fall, b)
            zellen.append(f"{A.prozent(e['mittel'])} ({e['sitzt']} von {e['n']} sitzen)")
        zeilen.append(f"| {name} | " + " | ".join(zellen) + " |")
    return "\n".join(zeilen)


def bonus_tabelle(zustaende=126, werte=C.WERTE_LIVE):
    zeilen = ["| n | Zählbonus 1/√n | Fehler, ohne Zufall | Fehler, Flackern | Fortschritt, ohne Zufall | Fortschritt, Flackern |",
              "|---|---|---|---|---|---|"]
    for n in (1, 50, 1000, 10_000):
        z = L.bonus_nach_n(n, zustaende, werte)
        zeilen.append(f"| {A.tausend(n)} | {A.zahl(z['zaehler'], 3)} | {A.zahl(z['det_fehler'], 3)} | {A.zahl(z['rausch_fehler'], 2)} | "
                      f"{A.zahl(z['det_fortschritt'], 4)} | {A.zahl(z['rausch_fortschritt'], 4)} |")
    zeilen.append("")
    zeilen.append(f"Beim Flackern geht der Fehler gegen ln {werte} = {A.zahl(math.log(werte), 2)}, alle anderen Spalten gegen null.")
    return "\n".join(zeilen)


def _verh(werte):
    v, _ = V.ueberraschung_verhaeltnis(werte)
    return v


def fachteil_boni():
    lo, hi = min(_verh(w) for w in (2, 10, 50, 200)), max(_verh(w) for w in (2, 10, 50, 200))
    return f"""
**Die drei Boni.** Der Lernende zählt je Zustand und Aktion, welche Nachfolger er gesehen hat. Aus n Besuchen und c Sichtungen des Nachfolgers
schätzt er p̂ = (c + 1) / (n + S), S die Zahl der Zustände (hier mit W = 50: 126). Dann ist der **Vorhersagefehler** −ln p̂, der **Lernfortschritt**
die Abnahme dieses Fehlers durch die neue Beobachtung, der **Zählbonus** β/√n mit n einschließlich des laufenden Besuchs. Alle Boni werden mit β
multipliziert und zur Belohnung addiert. Gelernt wird mit Lernrate 1.

**Gemessene Überraschung an der Lampe.** Im Mittel der letzten 10 % liegt der Vorhersagefehler je Flackerschritt beim {A.zahl(lo, 3)}- bis
{A.zahl(hi, 3)}-Fachen von ln W (W = 2, 10, 50, 200; je 30 Läufe bei β = 2 × Schwelle).
"""


def fachteil_schwelle():
    q = [(f, V.werte_zeile(50, "1", f)) for f in (0.85, 1.15)]
    fest_01, fest_1 = V.schwelle_zeile("fehler", 0.1, "fest"), V.schwelle_zeile("fehler", 1.0, "fest")
    zwei, opt200, zehn200 = V.werte_zeile(2, "opt", 1.4), V.werte_zeile(200, "opt", 0.5), V.werte_zeile(200, "10", 0.85)
    zwei_17 = V.werte_zeile(2, "opt", 1.7)
    knapp = V.w200_zeile(0.95, 1_000_000)
    fest_002, fest_005 = V.schwelle_zeile("fehler", 0.02, "fest"), V.schwelle_zeile("fehler", 0.05, "fest")
    geloest_fest = [30 - fest_01["nie"], 30 - fest_1["nie"]]
    geloest_text = ("keiner dieser Läufe" if geloest_fest == [0, 0]
                    else f"nur {geloest_fest[0]} bzw. {geloest_fest[1]} von 30 Läufen")
    return f"""
**Herleitung der Schwelle.** Wer an der Lampe bleibt, bekommt jeden Schritt β·ln W und damit, abgezinst, β·ln W / (1 − γ). Wer weggeht, bekommt
auf Dauer (ohne die abklingenden Boni unterwegs) höchstens V*; schätzt er das anfangs niedriger ein (Startwert q₀ < V*), rechnet die Formel mit q₀.
Rechnerisch lohnt sich das Bleiben also, wenn β > (1 − γ) · min(q₀, V*) / ln W. Die Formel ist eine elementare eigene Rechnung und setzt gleich wahrscheinliche Anzeigen voraus.

**Wo die Rechnung nicht trifft.** Bei W = 2 sitzt die Mehrheit erst ab 1,7 × Schwelle ({zwei_17['sitzt']} von 30 Läufen); bei 1,4 × sind es
{zwei['sitzt']} von 30. Bei W = 200 sitzen Läufe schon darunter: mit optimistischem Start {opt200['sitzt']} von 30 bei 0,5 × Schwelle, mit Startwert 10
{zehn200['sitzt']} von 30 bei 0,85 × Schwelle. In diesen beiden Fällen sitzt nach 300 000 Schritten keiner mehr. Knapp darunter (0,95 ×, optimistisch)
sitzt dagegen auch nach 1 000 000 Schritten {knapp['sitzt']} von 30. Bei festem Startwert und sehr großem β sitzen wieder weniger Läufe (Startwert 1,
W = 50: bei β = 0,02, rund 8 × Schwelle, noch {fest_002['sitzt']} von 30; bei β = 0,05 noch {fest_005['sitzt']}, bei β = 1 noch {fest_1['sitzt']}).

**Warum der Startwert zählt.** Ein fester Startwert senkt die Schwelle nur, wenn er unter V* liegt; 10 liegt darüber und lässt sie wie beim
optimistischen Start. Mit festem Startwert 1 liegt sie viel niedriger: bei W = 50 sitzen bei 0,85 × Schwelle {q[0][1]['sitzt']} von 30 und bei
1,15 × Schwelle {q[1][1]['sitzt']} von 30 Läufen.

**Nicht an der Lampe heißt nicht gelöst.** Bei festem Startwert 1 sitzen bei β = 0,1 nur {fest_01['sitzt']} von 30 und bei β = 1 nur {fest_1['sitzt']}
von 30 Läufen an der Lampe. Gelöst hat das Lager trotzdem {geloest_text}.
"""


def vergleich_tabelle():
    """Feste Einstellungen (β = 0,01), ohne und mit Lampe."""
    zeilen = ["| Verfahren | Lager ohne Lampe | Lager mit Lampe (W = 50) |", "|---|---|---|"]

    def zelle(flacker, bonus, beta=None):
        k = V.vergleich(flacker, bonus, beta)
        return f"{A.tausend(k['median'])} ({k['nie']})"

    zeilen.append(f"| kein Bonus, Startwert 1 | {zelle(0, 'ohne')} | {zelle(1, 'ohne')} |")
    for bonus in ("zahl", "fehler", "fortschritt"):
        zeilen.append(f"| {C.BONUS_NAMEN[bonus]}, β = 0,01 | {zelle(0, bonus, 0.01)} | {zelle(1, bonus, 0.01)} |")
    zeilen.append(f"| {C.BONUS_NAMEN['fehler']}, β = 0,008 | {zelle(0, 'fehler', 0.008)} | {zelle(1, 'fehler', 0.008)} |")
    return "\n".join(zeilen)


ABSTIMM_NAMEN = {"opt": "kein Bonus, nur Startwert", "zahl": "Zählbonus", "fehler": "Vorhersagefehler", "fortschritt": "Lernfortschritt"}


def abstimm_tabelle():
    zeilen = ["| Nachgestimmt | Lager ohne Lampe | Lager mit Lampe (W = 50) |", "|---|---|---|"]
    for v, name in ABSTIMM_NAMEN.items():
        zellen = []
        for fl in (0, 1):
            w = V.abstimm_wahl(fl, v)
            med, nie = V.abstimm_messung(fl, v)
            cfg = f"α = {A.beta_text(w['alpha']) if w['alpha'] < 1 else '1'}, Start {w['q0']:g}".replace(".", ",")
            if w["beta"] is not None:
                cfg += f", β = {A.beta_text(w['beta'])}"
            zellen.append(f"{A.tausend(med)} ({nie}), {cfg}")
        zeilen.append(f"| {name} | " + " | ".join(zellen) + " |")
    return "\n".join(zeilen)


def fachteil_vergleich():
    return f"""
**Hilft ein Bonus beim Suchen?** Median der Schritte bis gelöst, in Klammern Läufe ohne Lösung (von 30, Budget 100 000 Schritte):

{vergleich_tabelle()}

**Nach dem Abstimmen** (je Zelle das Raster α ∈ {{1; 0,5; 0,3; 0,1}}, Startwert ∈ {{1; 3; 0,3; 10; 30; 100}}, beim Bonus β ∈ {{0,001; 0,01; 0,1}};
gewählt auf den Zufalls-Seeds 1100 bis 1129 nach den wenigsten Läufen ohne Lösung, dann dem kleinsten Median; gemessen auf 3000 bis 3029):

{abstimm_tabelle()}
"""


def fachteil_nebenbefunde():
    zeilen = ["| Lernrate, Glättung | β = 0,008 | 0,01 | 0,012 | 0,016 | 0,02 |", "|---|---|---|---|---|---|"]
    for name, alpha, kappa in (("α = 1, κ = 1", 1.0, 1.0), ("α = 0,5", 0.5, 1.0), ("α = 0,1", 0.1, 1.0), ("κ = 0,01", 1.0, 0.01)):
        zellen = []
        for beta in (0.008, 0.01, 0.012, 0.016, 0.02):
            if alpha == 1.0 and kappa == 1.0:
                zellen.append(str(V.schwelle_zeile("fehler", beta)["sitzt"]))
            else:
                zellen.append(str(V.lernrate_zeile("fehler", alpha, kappa, beta)["sitzt"]))
        zeilen.append(f"| {name} | " + " | ".join(zellen) + " |")
    return ("**Lernrate und Glättung** (Vorhersagefehler, W = 50: Läufe von 30, die sitzen):\n\n" + "\n".join(zeilen))


def grenzen():
    return """
| Grenze | Was das heißt |
|---|---|
| Eine Welt, eine Belohnung, Tabelle | Gemessen ist das Lager mit drei Räumen und Lampe. Ob die Zahlen anderswo gelten, ist nicht gemessen. |
| Gleich wahrscheinliche Anzeigen | Die Formel nutzt ln W. Bei schiefer Verteilung müsste die Entropie stehen (nicht gemessen). |
| Lerner ohne Modell | Q-Learning, kein Planen. Ein planender Lerner mit demselben Bonus ist nicht gemessen. |
| Formel nicht überall | Bei W = 2 springt der Anteil erst später, bei W = 200 sitzen Läufe schon darunter (nicht alle nur vorübergehend). Bei festem Startwert und sehr großem β sitzen wieder weniger Läufe (Fachteil). |
| „Für immer“ | Nur bis zur gemessenen Laufdauer, höchstens 1 000 000 Schritte. |
| Boni nicht vergleichbar | Dasselbe β bedeutet bei den drei Boni etwas anderes. |
| Nicht gezeigt | Zufallsnetze als Ziel des Fehlers (RND), Modelle, die nur das Beeinflussbare vorhersagen, und das Abziehen der Zufallsstreuung. |
"""


MATHE = r"""
**Welt.** Endliche Zustände $s$ (mit der Anzeige), vier Aktionen $a$, Belohnung 1 am Ziel, dann zurück zum Start, Abzinsung $\gamma = 0{,}99$.

**Lernen.** $Q(s,a) \leftarrow Q(s,a) + \alpha\,\big(r + b(s,a,s') + \gamma \max_{a'} Q(s',a') - Q(s,a)\big)$ mit $\alpha = 1$; die Aktion ist gierig,
Gleichstände werden gewürfelt.

**Modellschätzung** mit $n$ Versuchen des Paars $(s,a)$ und $c$ Sichtungen des Nachfolgers: $\hat p(s' \mid s,a) = \dfrac{c + \kappa}{n + \kappa S}$,
$\kappa = 1$.

**Boni** (jeweils mal $\beta$):
* Vorhersagefehler $-\ln \hat p(s' \mid s,a)$ (vor dem Zählen der neuen Beobachtung)
* Zählbonus $1/\sqrt{n+1}$
* Lernfortschritt $-\ln \dfrac{c+\kappa}{n+\kappa S} + \ln \dfrac{c+1+\kappa}{n+1+\kappa S}$

**Startwert** (optimistisch): $q_0 = \beta \ln S / (1-\gamma)$, beim Zählbonus $\beta / (1-\gamma)$.

**Schwelle** für den Vorhersagefehler: $\beta^* = (1-\gamma)\,\dfrac{\min(q_0, V^*)}{\ln W}$, $V^*$ der optimale Wert am Lampenfeld.

**Gelöst:** der gierige Weg (Gleichstände gleich gewichtet) erreicht exakt ausgewertet mindestens 95 % von $V^*$ am Start, erstmals nachdem die
Belohnung einmal gesehen wurde. Geprüft wird etwa alle 1 % der bisherigen Schritte, kurze Zwischenerfolge können fehlen.
"""

LITERATUR = """
**Literatur** (in Teilen gelesen, die hier genutzten Stellen am Volltext):

* Schmidhuber (1991), *Adaptive Confidence and Adaptive Curiosity*, Bericht FKI-149-91, TU München: Belohnung dafür, dass das eigene Weltmodell besser
  wird, statt für seinen Fehler, der in einer zufälligen Welt zum Unvorhersagbaren zieht.
* Pathak u. a. (2017), arXiv:1705.05363: Vorhersagefehler als Neugier, in Merkmalen, die nur abbilden sollen, was der Agent beeinflusst oder was ihn betrifft.
* Burda u. a. (2018), arXiv:1808.04355: ein Fernseher im Labyrinth, dessen Kanal eine Aktion wechselt, bremst das Lernen mit solcher Neugier stark; bei
  langem Training erreichen die Agenten das Ziel manchmal trotzdem zuverlässig.
* Burda u. a. (2018), arXiv:1810.12894: Fehler beim Nachbilden eines festen Zufallsnetzes auf der aktuellen Beobachtung statt beim Vorhersagen des nächsten
  Zustands.
* Achiam, Sastry (2017), arXiv:1703.01732: Überraschung und Lernfortschritt als zwei Boni.
* Lopes, Lang, Toussaint, Oudeyer (2012), NeurIPS: Erkunden nach gemessenem Lernfortschritt, als Erweiterung von R-Max und BEB.
* Mavor-Parker u. a. (2022), arXiv:2102.04399: die vorhergesagte Zufallsstreuung vom Vorhersagefehler abziehen.
"""
