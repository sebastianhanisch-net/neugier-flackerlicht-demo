"""Ein Lauf des Q-Lerners aus dem Kern (`ek_lerner.q_lauf`) im Lager mit Lampe, dazu die drei Boni als Formeln.

"Sitzt an der Lampe" heißt: in den letzten 10 % der Schritte steht der Lerner in mindestens der Hälfte der Schritte am Flackerfeld."""

import math
from dataclasses import dataclass

from ek_lerner import q_lauf

import nfl_schwelle as S
import nfl_welt as W

BUDGET = 100_000
KAPPA = 1.0


@dataclass
class Lauf:
    anteil_ende: float          # Anteil der Schritte am Flackerfeld in den letzten 10 %
    dezil: list                 # derselbe Anteil je Zehntel des Laufs
    treffer: int | None         # erste Belohnung (Schritt)
    geloest: int | None         # erste Lösung, auch ohne vorher gesehene Belohnung
    geloest_nach: int | None    # erste Lösung, nachdem die Belohnung einmal gesehen wurde
    besuche: dict | None = None  # Zustand -> Besuche in den letzten 10 % (nur mit spur=True)


def startwert(bonus, beta, zustaende, start="opt"):
    """'opt' = optimistisch (hängt an beta), sonst eine feste Zahl."""
    if start == "opt":
        return S.startwert_optimistisch(bonus, beta, zustaende)
    return float(start)


def lauf(seed, bonus, beta, werte=50, budget=BUDGET, start="opt", alpha=1.0, kappa=KAPPA, flackern=True, spur=False, verlauf=None):
    """bonus: 'ohne' | 'zahl' | 'fehler' | 'fortschritt'. Bei 'ohne' ist der Startwert 1 (Vergleichslinie), beta wird nicht benutzt."""
    w = W.welt(seed, werte=werte, flackern=flackern)
    liste = [] if (spur or verlauf is not None) else None
    if verlauf is not None:
        liste = verlauf
    if bonus == "ohne":
        q0 = 1.0 if start == "opt" else float(start)
        erg = q_lauf(w, seed, budget, alpha=alpha, q0=q0, volle_laenge=True, spur=liste)
    else:
        q0 = startwert(bonus, beta, w.S, start)
        erg = q_lauf(w, seed, budget, alpha=alpha, q0=q0, beta=beta, bonus=bonus, kappa=kappa, volle_laenge=True, spur=liste)
    besuche = None
    if spur:
        besuche = {}
        for z in liste[-(len(liste) // 10):]:
            besuche[z[1]] = besuche.get(z[1], 0) + 1
    return Lauf(erg["flacker_ende"], erg["flacker_dezil"], erg["treffer"], erg["geloest"], erg["geloest_nach"], besuche)


def bonus_nach_n(n, zustaende, werte, kappa=KAPPA):
    """Bonus (ohne den Faktor beta) beim n-ten Besuch eines Paars: Zähler, Vorhersagefehler und Lernfortschritt.

    'deterministisch': der Nachfolger ist immer derselbe. 'rauschen': W gleich wahrscheinliche Anzeigen, jede bisher (n-1)/W mal gesehen
    (Erwartungswert)."""
    frueher = n - 1
    det_fehler = -math.log((frueher + kappa) / (frueher + kappa * zustaende))
    det_fortschritt = det_fehler + math.log((frueher + 1 + kappa) / (frueher + 1 + kappa * zustaende))
    c = frueher / werte
    rausch_fehler = -math.log((c + kappa) / (frueher + kappa * zustaende))
    rausch_fortschritt = rausch_fehler + math.log((c + 1 + kappa) / (frueher + 1 + kappa * zustaende))
    return {"zaehler": 1.0 / math.sqrt(n), "det_fehler": det_fehler, "det_fortschritt": det_fortschritt,
            "rausch_fehler": rausch_fehler, "rausch_fortschritt": rausch_fortschritt}
