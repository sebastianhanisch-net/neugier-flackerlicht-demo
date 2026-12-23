"""Die vorgerechneten Messreihen (daten/*.csv) lesen und zusammenfassen. Erzeugt werden die Dateien von tools/nfl_messen.py.

Zählweise überall: "sitzt" = Anteil am Flackerfeld in den letzten 10 % mindestens 0,5; "gelöst" = erstes Mal gelöst, nachdem die Belohnung schon
gesehen wurde; ein leeres Feld heißt: im Budget nie."""

import csv
from functools import lru_cache
from pathlib import Path

from ek_mess import median

import nfl_constants as C

DATEN = Path(__file__).resolve().parent / "daten"

TEXTSPALTEN = {"bonus", "start", "verfahren", "fall", "art"}
GANZ = {"seed", "treffer", "geloest", "geloest_nach", "werte", "budget", "flacker", "schritte", "zustaende_w50", "abstimm_ausfaelle"}


def _wert(spalte, text):
    if text == "":
        return None
    if spalte in TEXTSPALTEN:
        return text
    if spalte in GANZ:
        return int(text)
    return float(text)


@lru_cache(maxsize=None)
def lies(name):
    """Zeilen einer CSV als Tupel von dicts."""
    with open(DATEN / name, encoding="utf-8", newline="") as f:
        return tuple({k: _wert(k, v) for k, v in z.items()} for z in csv.DictReader(f))


def waehle(name, **bedingung):
    return [z for z in lies(name) if all(z[k] == v for k, v in bedingung.items())]


def kennzahlen(zeilen):
    """Läufe, die sitzen; Läufe unter 10 %; mittlerer Anteil; Median 'gelöst nach' und Zahl ohne Lösung."""
    n = len(zeilen)
    anteile = [z["anteil_ende"] for z in zeilen]
    geloest = [z["geloest_nach"] for z in zeilen]
    return {
        "n": n,
        "sitzt": sum(a >= C.SITZT_AB for a in anteile),
        "frei": sum(a < C.FREI_UNTER for a in anteile),
        "mittel": sum(anteile) / n,
        "median": median(geloest),
        "nie": sum(g is None for g in geloest),
    }


def median_nie(zeilen):
    geloest = [z["geloest_nach"] for z in zeilen]
    return median(geloest), sum(g is None for g in geloest)


def schwelle_zeile(bonus, beta, start="opt"):
    return kennzahlen(waehle("nfl_schwelle.csv", bonus=bonus, start=start, beta=beta))


def werte_zeile(werte, start, faktor, bonus="fehler"):
    return kennzahlen(waehle("nfl_werte.csv", bonus=bonus, werte=werte, start=start, faktor=faktor))


def faktoren(bonus="fehler", start="opt"):
    return sorted({z["faktor"] for z in lies("nfl_werte.csv") if z["bonus"] == bonus and z["start"] == start})


@lru_cache(maxsize=None)
def sprungkurve(werte, start):
    """((f, Läufe die sitzen, Läufe), ...) für den Vorhersagefehler."""
    out = []
    for f in faktoren("fehler", start):
        k = werte_zeile(werte, start, f)
        out.append((f, k["sitzt"], k["n"]))
    return tuple(out)


def erster_faktor_mit_mehrheit(kurve):
    """Kleinstes gemessenes f, bei dem mehr als die Hälfte der Läufe sitzt, sonst None."""
    for f, sitzt, n in kurve:
        if 2 * sitzt > n:
            return f
    return None


def beta_stern_median(werte, start):
    """Median der Schwelle über die Mess-Seeds (aus den Zeilen mit f = 1)."""
    return median([z["beta"] for z in waehle("nfl_werte.csv", bonus="fehler", werte=werte, start=start, faktor=1.0)])


def dauer_zeilen(fall, budget):
    return waehle("nfl_dauer.csv", fall=fall, budget=budget)


def dauer_dezile(fall, budget):
    """Mittlerer Anteil am Flackerfeld je Zehntel des Laufs über die Seeds."""
    z = dauer_zeilen(fall, budget)
    return [sum(r[f"d{i}"] for r in z) / len(z) for i in range(10)]


def dauer_ende(fall, budget):
    """Anteil in den letzten 10 %: Mittel, Zahl der sitzenden Läufe, Läufe, Läufe ohne Lösung."""
    z = dauer_zeilen(fall, budget)
    ende = [r["d9"] for r in z]
    return {"mittel": sum(ende) / len(ende), "sitzt": sum(a >= C.SITZT_AB for a in ende), "n": len(z),
            "nie": sum(r["geloest_nach"] is None for r in z)}


def w200_zeile(faktor, budget):
    """Unter der Schwelle bei W = 200: Läufe, die sitzen, und Läufe."""
    z = waehle("nfl_w200.csv", faktor=faktor, budget=budget)
    return {"n": len(z), "sitzt": sum(r["anteil_ende"] >= C.SITZT_AB for r in z)}


def vergleich(flacker, bonus, beta=None):
    zeilen = waehle("nfl_vergleich.csv", flacker=flacker, bonus=bonus) if beta is None else waehle(
        "nfl_vergleich.csv", flacker=flacker, bonus=bonus, beta=beta)
    return kennzahlen(zeilen)


def abstimm_wahl(flacker, verfahren):
    return waehle("nfl_abstimmen.csv", flacker=flacker, verfahren=verfahren)[0]


def abstimm_messung(flacker, verfahren):
    med, nie = median_nie(waehle("nfl_abstimmen_mess.csv", flacker=flacker, verfahren=verfahren))
    return med, nie


def lernrate_zeile(bonus, alpha, kappa, beta):
    z = waehle("nfl_lernrate.csv", bonus=bonus, alpha=alpha, kappa=kappa, beta=beta)
    return {"n": len(z), "sitzt": sum(r["anteil_ende"] >= C.SITZT_AB for r in z), "mittel": sum(r["anteil_ende"] for r in z) / len(z)}


def ueberraschung_verhaeltnis(werte):
    """Mittlere gemessene Überraschung je Flackerschritt, geteilt durch ln W (gewichtet nach der Zahl der Schritte)."""
    import math

    z = [r for r in waehle("nfl_ueberraschung.csv", werte=werte) if r["mittel"] is not None]
    gesamt = sum(r["schritte"] for r in z)
    return sum(r["mittel"] * r["schritte"] for r in z) / gesamt / math.log(werte), len(z)


def v_lampe_spanne():
    werte = [z["v_lampe"] for z in lies("nfl_vstern.csv")]
    return min(werte), median(werte), max(werte)
