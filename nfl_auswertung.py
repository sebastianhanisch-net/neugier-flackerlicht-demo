"""Verdikte als reine Funktionen (Art, Text) und die deutsche Schreibweise der Zahlen."""

import math

import nfl_constants as C


def zahl(x, stellen=2):
    return f"{x:.{stellen}f}".replace(".", ",")


def tausend(n):
    """Ganze Zahl mit Leerzeichen als Tausendertrennung; None -> 'nie', unendlich -> 'nie'."""
    if n is None or n == math.inf:
        return "nie"
    return f"{int(round(n)):,}".replace(",", " ")


def schritte(n, budget):
    """Kennzahl: „... Schritten“, oder dass es im Budget nicht vorkam."""
    if n is None:
        return f"nicht in {tausend(budget)} Schritten"
    return f"{tausend(n)} Schritten"


def prozent(anteil, stellen=0):
    return zahl(100.0 * anteil, stellen) + " %"


def beta_text(beta):
    """Bonusstärke mit zwei bis drei gültigen Stellen, deutsches Komma."""
    if beta >= 0.0995:
        return zahl(beta, 2).rstrip("0").rstrip(",")
    if beta >= 0.00995:
        return zahl(beta, 3)
    return zahl(beta, 4)


def verdict_lauf(anteil, geloest_nach, budget):
    """Urteil zu einem Lauf: sitzt ab 50 %, frei unter 10 %, sonst teils; dazu, ob das Lager gelöst wurde."""
    ziel = (f" Gelöst war das Lager nach {tausend(geloest_nach)} Schritten." if geloest_nach is not None
            else f" Gelöst hat er das Lager in {tausend(budget)} Schritten nicht.")
    if anteil >= C.SITZT_AB:
        return "warning", (f"**Er sitzt an der Lampe:** in den letzten 10 % der Schritte stand er zu {prozent(anteil)} am Flackerfeld." + ziel)
    if anteil < C.FREI_UNTER:
        return "success", (f"**Er bleibt nicht hängen:** in den letzten 10 % der Schritte stand er zu {prozent(anteil, 1)} am Flackerfeld." + ziel)
    return "info", (f"**Teils:** in den letzten 10 % der Schritte stand er zu {prozent(anteil)} am Flackerfeld." + ziel)


def verdict_schwelle(erster_f, sitzt_unter, sitzt_ueber, n, werte):
    """Urteil zur Sprungkurve. erster_f = kleinstes gemessenes beta/beta*, bei dem mehr als die Hälfte sitzt (oder None)."""
    stand = (f"Bei {zahl(C.FAKTOR_UNTER)} × Schwelle sitzen {sitzt_unter} von {n} Läufen an der Lampe, bei {zahl(C.FAKTOR_UEBER)} × Schwelle "
             f"{sitzt_ueber} von {n} (W = {werte}).")
    if erster_f is None:
        return "info", f"**Bis zum höchsten gemessenen Vielfachen sitzt nie die Mehrheit an der Lampe.** {stand}"
    ab = f"Die Mehrheit der Läufe sitzt ab dem {zahl(erster_f)}-Fachen der Formel."
    if C.FAKTOR_UNTER < erster_f <= C.FAKTOR_UEBER:
        if sitzt_unter == 0:
            return "success", f"**Die Formel trifft den Sprung.** {ab} {stand}"
        return "info", f"**Die Mehrheit springt an der Formel, einige Läufe sitzen aber schon darunter.** {ab} {stand}"
    return "warning", f"**Hier liegt der Sprung neben der Formel.** {ab} {stand}"


def verdict_dauer(anteile):
    """anteile: [(Budget, mittlerer Anteil in den letzten 10 %)] aufsteigend."""
    b_erst, a_erst = anteile[0]
    b_letzt, a_letzt = anteile[-1]
    verlauf = ", ".join(f"{prozent(a)} bei {tausend(b)}" for b, a in anteile)
    if a_letzt >= C.SITZT_AB:
        return "warning", f"**Er bleibt sitzen, soweit gemessen** (bis {tausend(b_letzt)} Schritte): {verlauf} Schritten."
    if a_letzt < C.FREI_UNTER and max(a for _, a in anteile) >= C.FREI_UNTER:
        return "success", f"**Nur vorübergehend:** {verlauf} Schritten."
    if a_letzt < C.FREI_UNTER:
        return "success", f"**Er bleibt nie nennenswert hängen:** {verlauf} Schritten."
    return "info", f"**Noch nicht ganz los:** {verlauf} Schritten."
