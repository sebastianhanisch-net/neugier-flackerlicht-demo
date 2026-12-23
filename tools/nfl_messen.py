"""Messreihen der Demo neu rechnen: schreibt alle Dateien unter daten/ (höchstens drei Rechenprozesse zugleich).

    python tools/nfl_messen.py                 # alle Teile
    python tools/nfl_messen.py werte dauer     # nur einzelne Teile: schwelle, werte, dauer, vergleich, abstimmen, lernrate, ueberraschung,
                                               # start10, w200, werte_exakt

Lager mit drei Räumen zu 5 x 5, gamma = 0,99, Q-Lerner mit alpha = 1 und kappa = 1, Zufall nur SplitMix64 (rw_rng), Mess-Zufalls-Seeds
3000 bis 3029, Abstimm-Zufalls-Seeds 1100 bis 1129. Zähleinheit: Schritte in der Umgebung. Die Ausgaben sind CSV mit festen Spalten."""

import os

os.environ["OMP_NUM_THREADS"] = "1"

import csv  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from multiprocessing import Pool  # noqa: E402
from pathlib import Path  # noqa: E402

ORDNER = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ORDNER))

from ek_lerner import q_lauf  # noqa: E402
from ek_mess import MESS, abstimmen_sicher  # noqa: E402
from ek_raster import ALPHA, Q0, RASTER, einzellauf  # noqa: E402

import nfl_lerner as L  # noqa: E402
import nfl_schwelle as S  # noqa: E402
import nfl_welt as W  # noqa: E402

DATEN = ORDNER / "daten"
PROZESSE = 3
BONI = ("fehler", "zahl", "fortschritt")
BETAS = (0.001, 0.003, 0.005, 0.007, 0.008, 0.009, 0.01, 0.011, 0.012, 0.013, 0.015, 0.016, 0.02, 0.05, 0.1, 0.3, 1.0)
WERTE_W = (2, 5, 10, 20, 50, 100, 200)
FAKTOREN = (0.5, 0.7, 0.85, 0.9, 0.95, 1.0, 1.05, 1.1, 1.15, 1.25, 1.4, 1.7, 2.0, 3.0)
STARTS = ("opt", "2", "10", "1")          # "1" und "2" liegen unter V*, "10" darüber
FAKTOREN_ZAHL = (1.0, 2.0, 5.0)           # Zählbonus und Lernfortschritt bei beta = f * beta* (nur optimistischer Start)
BUDGETS = (30_000, 100_000, 300_000, 1_000_000)
# Fälle "vorübergehend oder für immer": (Name, Bonus, W, Art von beta ("fest" oder "faktor"), Zahl)
FAELLE = (
    ("fehler_002", "fehler", 50, "fest", 0.02),
    ("zahl_03", "zahl", 50, "fest", 0.3),
    ("fortschritt_005", "fortschritt", 50, "fest", 0.05),
    ("zahl_1", "zahl", 50, "fest", 1.0),
    ("fortschritt_1", "fortschritt", 50, "fest", 1.0),
    ("fehler_knapp", "fehler", 50, "faktor", 1.15),
    ("fehler_w200_05", "fehler", 200, "faktor", 0.5),
    ("fortschritt_w200_5", "fortschritt", 200, "faktor", 5.0),
    ("zahl_w200_5", "zahl", 200, "faktor", 5.0),
)
VERGLEICH_BETAS = (0.001, 0.008, 0.01, 0.02, 0.1)
LERNRATEN = ((1.0, 0.01), (0.5, 1.0), (0.1, 1.0))          # (alpha, kappa); (1, 1) steht in der Schwellenmessung
LERNRATE_BETAS = (0.005, 0.008, 0.01, 0.012, 0.016, 0.02, 0.05)
UEBERRASCHUNG_W = (2, 10, 50, 200)
START10_BUDGETS = (100_000, 300_000, 1_000_000)
W200_FAKTOREN = (0.5, 0.85, 0.95)
W200_BUDGETS = (300_000, 1_000_000)


def zahl(x):
    """Feste, verlustfreie Schreibweise; None -> leer."""
    if x is None:
        return ""
    return repr(float(x)) if isinstance(x, float) else str(x)


def schreibe(name, kopf, zeilen):
    DATEN.mkdir(exist_ok=True)
    with open(DATEN / name, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(kopf)
        for z in zeilen:
            w.writerow([zahl(x) for x in z])
    print(f"  {name}: {len(zeilen)} Zeilen", flush=True)


_V = {}


def v_lampe(seed):
    if seed not in _V:
        _V[seed] = W.werte_exakt(seed)[0]
    return _V[seed]


def beta_fuer(seed, werte, start):
    return S.beta_stern(v_lampe(seed), werte, None if start == "opt" else float(start))


# ---- Aufgaben für den Pool (nur einfache Werte, damit sie sich übertragen lassen) ------------------------------------------------------

def _schwelle(job):
    bonus, start, beta, seed = job
    r = L.lauf(seed, bonus, beta, start="opt" if start == "opt" else 1)
    return [bonus, start, beta, seed, r.anteil_ende, r.treffer, r.geloest, r.geloest_nach]


def _werte(job):
    bonus, werte, start, f, seed = job
    beta = f * beta_fuer(seed, werte, start)
    r = L.lauf(seed, bonus, beta, werte=werte, start="opt" if start == "opt" else float(start))
    return [bonus, werte, start, f, seed, beta, r.anteil_ende, r.treffer, r.geloest_nach]


def _dauer(job):
    (name, bonus, werte, art, wert), budget, seed = job
    beta = wert if art == "fest" else wert * beta_fuer(seed, werte, "opt")
    r = L.lauf(seed, bonus, beta, werte=werte, budget=budget)
    return [name, bonus, werte, art, wert, budget, seed, beta, r.treffer, r.geloest_nach] + r.dezil


def _vergleich(job):
    flacker, bonus, beta, seed = job
    r = L.lauf(seed, bonus, beta, flackern=bool(flacker))
    return [flacker, bonus, beta, seed, r.anteil_ende, r.treffer, r.geloest_nach]


def _lernrate(job):
    bonus, alpha, kappa, beta, seed = job
    r = L.lauf(seed, bonus, beta, alpha=alpha, kappa=kappa)
    return [bonus, alpha, kappa, beta, seed, r.anteil_ende, r.geloest_nach]


def _ueberraschung(job):
    """Mittlere Überraschung je Flackerschritt (Aktion oben an der Lampe) in den letzten 10 %, beta = 2 * beta*."""
    werte, seed = job
    beta = 2.0 * beta_fuer(seed, werte, "opt")
    spur = []
    L.lauf(seed, "fehler", beta, werte=werte, verlauf=spur)
    w = W.welt(seed, werte=werte)
    boni = [z[4] / beta for z in spur[-(len(spur) // 10):] if w.ist_flacker[z[1]] and z[2] == 0]
    return [werte, seed, beta, (sum(boni) / len(boni)) if boni else None, len(boni)]


# ---- Abstimmen (ein Prozess je Aufgabe und Verfahren) --------------------------------------------------------------------------------

def abstimmraster(verfahren):
    if verfahren in ("opt", "zahl"):
        return RASTER[verfahren]
    return [dict(alpha=a, q0=q, beta=b) for a in ALPHA for q in Q0 for b in (0.001, 0.01, 0.1)]


def abstimmlauf(flacker, verfahren, cfg, seed, budget=100_000):
    """'opt' und 'zahl' über den Kern bzw. ek_bonus (wie in den Nachbar-Demos), 'fehler' und 'fortschritt' über q_lauf."""
    spec = ("lager", 3, 0.0, False, bool(flacker))
    if verfahren in ("opt", "zahl"):
        return einzellauf(verfahren, cfg, spec, seed, budget)
    w = W.welt(seed, flackern=bool(flacker))
    return q_lauf(w, seed, budget, alpha=cfg["alpha"], q0=cfg["q0"], beta=cfg["beta"], bonus=verfahren, kappa=1.0)


def _abstimmen(job):
    flacker, verfahren = job
    cfg, med, fehl = abstimmen_sicher(lambda c, s: abstimmlauf(flacker, verfahren, c, s), abstimmraster(verfahren))
    mess = [[flacker, verfahren, s, abstimmlauf(flacker, verfahren, cfg, s)["geloest_nach"]] for s in MESS]
    kopf = [flacker, verfahren, cfg["alpha"], cfg.get("q0"), cfg.get("beta"), med, fehl]
    return kopf, mess


# ---- Teile ----------------------------------------------------------------------------------------------------------------------------

def teil_schwelle(pool):
    jobs = [(b, "opt", beta, s) for b in BONI for beta in BETAS for s in MESS]
    jobs += [("fehler", "fest", beta, s) for beta in BETAS for s in MESS]
    zeilen = pool.map(_schwelle, jobs, chunksize=4)
    schreibe("nfl_schwelle.csv", ["bonus", "start", "beta", "seed", "anteil_ende", "treffer", "geloest", "geloest_nach"], zeilen)


def teil_werte(pool):
    jobs = [("fehler", w, st, f, s) for w in WERTE_W for st in STARTS for f in FAKTOREN for s in MESS]
    jobs += [(b, w, "opt", f, s) for b in ("zahl", "fortschritt") for w in WERTE_W for f in FAKTOREN_ZAHL for s in MESS]
    zeilen = pool.map(_werte, jobs, chunksize=4)
    schreibe("nfl_werte.csv", ["bonus", "werte", "start", "faktor", "seed", "beta", "anteil_ende", "treffer", "geloest_nach"], zeilen)


def teil_dauer(pool):
    jobs = [(fall, budget, s) for fall in FAELLE for budget in BUDGETS for s in MESS]
    zeilen = pool.map(_dauer, jobs, chunksize=1)
    schreibe("nfl_dauer.csv", ["fall", "bonus", "werte", "art", "wert", "budget", "seed", "beta", "treffer", "geloest_nach"]
             + [f"d{i}" for i in range(10)], zeilen)


def teil_vergleich(pool):
    jobs = [(fl, "ohne", 0.0, s) for fl in (0, 1) for s in MESS]
    jobs += [(fl, b, beta, s) for fl in (0, 1) for b in BONI for beta in VERGLEICH_BETAS for s in MESS]
    zeilen = pool.map(_vergleich, jobs, chunksize=4)
    schreibe("nfl_vergleich.csv", ["flacker", "bonus", "beta", "seed", "anteil_ende", "treffer", "geloest_nach"], zeilen)


def teil_abstimmen(pool):
    jobs = [(fl, v) for fl in (0, 1) for v in ("opt", "zahl", "fehler", "fortschritt")]
    erg = pool.map(_abstimmen, jobs, chunksize=1)
    schreibe("nfl_abstimmen.csv", ["flacker", "verfahren", "alpha", "q0", "beta", "abstimm_median", "abstimm_ausfaelle"], [e[0] for e in erg])
    schreibe("nfl_abstimmen_mess.csv", ["flacker", "verfahren", "seed", "geloest_nach"], [z for e in erg for z in e[1]])


def teil_lernrate(pool):
    jobs = [(b, a, k, beta, s) for b in ("fehler", "fortschritt") for a, k in LERNRATEN for beta in LERNRATE_BETAS for s in MESS]
    zeilen = pool.map(_lernrate, jobs, chunksize=4)
    schreibe("nfl_lernrate.csv", ["bonus", "alpha", "kappa", "beta", "seed", "anteil_ende", "geloest_nach"], zeilen)


def teil_ueberraschung(pool):
    jobs = [(w, s) for w in UEBERRASCHUNG_W for s in MESS]
    zeilen = pool.map(_ueberraschung, jobs, chunksize=1)
    schreibe("nfl_ueberraschung.csv", ["werte", "seed", "beta", "mittel", "schritte"], zeilen)


def _start10(job):
    """Die Ausnahme von der Formel: Startwert 10, W = 200, beta = 0,85 x Schwelle, je Laufdauer."""
    budget, seed = job
    beta = 0.85 * beta_fuer(seed, 200, "10")
    r = L.lauf(seed, "fehler", beta, werte=200, budget=budget, start=10.0)
    return [budget, seed, beta, r.anteil_ende, r.geloest_nach]


def teil_start10(pool):
    jobs = [(budget, s) for budget in START10_BUDGETS for s in MESS]
    zeilen = pool.map(_start10, jobs, chunksize=1)
    schreibe("nfl_start10.csv", ["budget", "seed", "beta", "anteil_ende", "geloest_nach"], zeilen)


def _w200(job):
    """Unter der Schwelle bei W = 200 und optimistischem Start: wer sitzt bei längeren Läufen?"""
    faktor, budget, seed = job
    beta = faktor * beta_fuer(seed, 200, "opt")
    r = L.lauf(seed, "fehler", beta, werte=200, budget=budget)
    return [faktor, budget, seed, beta, r.anteil_ende, r.geloest_nach]


def teil_w200(pool):
    jobs = [(f, budget, s) for f in W200_FAKTOREN for budget in W200_BUDGETS for s in MESS]
    zeilen = pool.map(_w200, jobs, chunksize=1)
    schreibe("nfl_w200.csv", ["faktor", "budget", "seed", "beta", "anteil_ende", "geloest_nach"], zeilen)


def teil_werte_exakt(pool):
    zeilen = []
    for s in MESS:
        vf, vs = W.werte_exakt(s)
        zeilen.append([s, vf, vs, W.welt(s, werte=50).S])
    schreibe("nfl_vstern.csv", ["seed", "v_lampe", "v_start", "zustaende_w50"], zeilen)


TEILE = {
    "werte_exakt": teil_werte_exakt,
    "schwelle": teil_schwelle,
    "werte": teil_werte,
    "dauer": teil_dauer,
    "vergleich": teil_vergleich,
    "abstimmen": teil_abstimmen,
    "lernrate": teil_lernrate,
    "ueberraschung": teil_ueberraschung,
    "start10": teil_start10,
    "w200": teil_w200,
}


def main(argv):
    namen = argv or list(TEILE)
    start = time.time()
    with Pool(PROZESSE) as pool:
        for n in namen:
            t = time.time()
            print(f"== {n}", flush=True)
            TEILE[n](pool)
            print(f"   {time.time() - t:.0f} s", flush=True)
    print(f"GESAMT: {len(namen)} Teile in {time.time() - start:.0f} s")


if __name__ == "__main__":
    main(sys.argv[1:])
