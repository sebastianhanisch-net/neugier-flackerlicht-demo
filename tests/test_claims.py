"""Jede Zahl und jede Aussage aus README und App gegen die vorgerechneten Messreihen (daten/*.csv)."""

from pathlib import Path

import pytest

import nfl_auswertung as A
import nfl_constants as C
import nfl_lerner as L
import nfl_schwelle as S
import nfl_vorrechnung as V
import nfl_welt as W

README = (Path(__file__).resolve().parent.parent / "README.md").read_text(encoding="utf-8")
MESS = list(range(3000, 3030))


def _zeile(*zellen):
    return "| " + " | ".join(str(z) for z in zellen) + " |"


def _pz(k):
    return A.prozent(k["mittel"], 1)


@pytest.mark.parametrize("name,seeds", [("nfl_vstern.csv", 30), ("nfl_schwelle.csv", 30 * 17 * 4), ("nfl_werte.csv", 30 * (7 * 4 * 14 + 2 * 7 * 3))])
def test_messreihen_sind_vollstaendig(name, seeds):
    zeilen = V.lies(name)
    assert len(zeilen) == seeds
    assert sorted({z["seed"] for z in zeilen}) == MESS


def test_v_lampe():
    lo, med, hi = V.v_lampe_spanne()
    assert f"{A.zahl(lo, 2)} bis {A.zahl(hi, 2)}, Median {A.zahl(med, 2)}" in README
    assert A.beta_text(V.beta_stern_median(50, "opt")) in README


# --- Vorhersagefehler, Zählbonus und Lernfortschritt bei W = 50 -------------------------------------------------------------------------------

BETAS_TABELLE = (0.001, 0.008, 0.009, 0.01, 0.011, 0.012, 0.013, 0.02, 0.05, 0.1, 0.3, 1.0)


@pytest.mark.parametrize("beta", BETAS_TABELLE)
def test_tabelle_boni_bei_w50(beta):
    f, z, p = (V.schwelle_zeile(b, beta) for b in C.BONI)
    zeile = _zeile(A.beta_text(beta), f"{_pz(f)}, {f['sitzt']}, {f['nie']}", f"{_pz(z)}, {z['nie']}", f"{_pz(p)}, {p['nie']}")
    assert zeile in README, zeile


def test_zaehlbonus_und_fortschritt_sitzen_bei_w50_nie():
    for beta in sorted({r["beta"] for r in V.lies("nfl_schwelle.csv")}):
        for bonus in ("zahl", "fortschritt"):
            assert V.schwelle_zeile(bonus, beta)["sitzt"] == 0, (bonus, beta)


def test_fehler_bis_0008_bleibt_frei():
    for beta in (0.001, 0.003, 0.005, 0.007, 0.008):
        k = V.schwelle_zeile("fehler", beta)
        assert k["sitzt"] == 0 and k["mittel"] < 0.01
    assert V.schwelle_zeile("zahl", 0.05)["mittel"] <= 0.006


def test_fehler_ab_0013_sitzen_alle():
    for beta in (0.013, 0.015, 0.016, 0.02, 0.05, 0.1, 0.3, 1.0):
        assert V.schwelle_zeile("fehler", beta)["sitzt"] == 30


# --- Die Schwelle über W und Startwert ----------------------------------------------------------------------------------------------------------

F_SPALTEN = (0.5, 0.85, 1.0, 1.15, 1.4, 2.0, 3.0)


@pytest.mark.parametrize("w", C.W_STUFEN)
def test_tabelle_sprung_optimistisch(w):
    zeile = _zeile(w, A.beta_text(V.beta_stern_median(w, "opt")), *[V.werte_zeile(w, "opt", f)["sitzt"] for f in F_SPALTEN])
    assert zeile in README, zeile


STARTZEILEN = (("1", 50), ("2", 50), ("10", 50), ("2", 10), ("2", 200), ("1", 2), ("1", 200), ("10", 10), ("10", 200))


@pytest.mark.parametrize("start,w", STARTZEILEN)
def test_tabelle_startwert(start, w):
    zellen = [V.werte_zeile(w, start, f)["sitzt"] for f in (0.85, 1.0, 1.15, 1.4)]
    zeile = _zeile(start, w, A.beta_text(V.beta_stern_median(w, start)), *zellen)
    assert zeile in README, zeile


def test_sprung_bei_w5_bis_w100_liegt_zwischen_1_und_115():
    for w in (5, 10, 20, 50, 100):
        assert V.werte_zeile(w, "opt", 1.0)["sitzt"] <= 1, w
        assert V.werte_zeile(w, "opt", 1.15)["sitzt"] == 30, w


def test_grenzen_der_formel():
    assert V.werte_zeile(2, "opt", 1.15)["sitzt"] == 0 and V.werte_zeile(2, "opt", 1.4)["sitzt"] == 13
    assert V.werte_zeile(200, "opt", 0.5)["sitzt"] == 7
    assert all(V.werte_zeile(200, "10", f)["sitzt"] > 0 for f in (0.5, 0.7, 0.85))
    assert V.werte_zeile(200, "10", 0.85)["sitzt"] == 27


def test_zaehlbonus_sitzt_bei_keinem_w():
    for w in C.W_STUFEN:
        for f in (1.0, 2.0, 5.0):
            k = V.werte_zeile(w, "opt", f, "zahl")
            assert k["sitzt"] == 0 and k["mittel"] <= 0.01, (w, f)


def test_fortschritt_sitzt_nur_bei_w200_und_fuenffacher_schwelle():
    for w in C.W_STUFEN:
        for f in (1.0, 2.0, 5.0):
            k = V.werte_zeile(w, "opt", f, "fortschritt")
            assert k["sitzt"] == (30 if (w, f) == (200, 5.0) else 0), (w, f)
            if f <= 2.0 and w < 200:
                assert k["mittel"] <= 0.02, (w, f)


# --- Vorübergehend oder für immer --------------------------------------------------------------------------------------------------------------

def test_dauer_messreihe_vollstaendig():
    zeilen = V.lies("nfl_dauer.csv")
    assert len(zeilen) == 30 * len(C.DAUER_NAMEN) * len(C.BUDGETS)
    assert {z["fall"] for z in zeilen} == set(C.DAUER_NAMEN)


@pytest.mark.parametrize("fall", list(C.DAUER_NAMEN))
def test_tabelle_dauer(fall):
    zellen = []
    for b in C.BUDGETS:
        e = V.dauer_ende(fall, b)
        zellen.append(f"{A.prozent(e['mittel'])} ({e['sitzt']} von {e['n']} sitzen)")
    zeile = _zeile(C.DAUER_NAMEN[fall], *zellen)
    assert zeile in README, zeile


def test_fehler_ueber_der_schwelle_bleibt_bis_eine_million():
    for fall in ("fehler_002", "fehler_knapp"):
        assert V.dauer_ende(fall, 1_000_000)["sitzt"] == 30


def test_zaehlbonus_und_fortschritt_nur_voruebergehend():
    for fall in C.DAUER_NAMEN:
        if not fall.startswith("fehler"):
            assert V.dauer_ende(fall, 1_000_000)["mittel"] < 0.02, fall
    assert V.dauer_ende("fehler_w200_05", 300_000)["sitzt"] == 0


def test_ueberraschung_ist_ln_w():
    v = [V.ueberraschung_verhaeltnis(w) for w in (2, 10, 50, 200)]
    assert all(n == 30 for _, n in v)
    assert f"{A.zahl(min(x for x, _ in v), 3)}- bis {A.zahl(max(x for x, _ in v), 3)}-Fachen" in README


# --- Hilft ein Bonus beim Suchen? --------------------------------------------------------------------------------------------------------------

def _zelle_vergleich(flacker, bonus, beta=None):
    k = V.vergleich(flacker, bonus, beta)
    return f"{A.tausend(k['median'])} ({k['nie']})"


@pytest.mark.parametrize("name,bonus,beta", [("kein Bonus, Startwert 1", "ohne", None), ("Zählbonus, β = 0,01", "zahl", 0.01),
                                             ("Vorhersagefehler, β = 0,01", "fehler", 0.01), ("Lernfortschritt, β = 0,01", "fortschritt", 0.01),
                                             ("Vorhersagefehler, β = 0,008", "fehler", 0.008)])
def test_tabelle_vergleich(name, bonus, beta):
    zeile = _zeile(name, _zelle_vergleich(0, bonus, beta), _zelle_vergleich(1, bonus, beta))
    assert zeile in README, zeile


def _zahl_kurz(x):
    return f"{x:g}".replace(".", ",")


@pytest.mark.parametrize("verfahren,name", [("opt", "kein Bonus, nur Startwert"), ("zahl", "Zählbonus"), ("fehler", "Vorhersagefehler"),
                                            ("fortschritt", "Lernfortschritt")])
def test_tabelle_abstimmen(verfahren, name):
    zellen = []
    for fl in (0, 1):
        w = V.abstimm_wahl(fl, verfahren)
        med, nie = V.abstimm_messung(fl, verfahren)
        cfg = f"α = {_zahl_kurz(w['alpha'])}, Start {_zahl_kurz(w['q0'])}"
        if w["beta"] is not None:
            cfg += f", β = {A.beta_text(w['beta'])}"
        zellen.append(f"{A.tausend(med)} ({nie}), {cfg}")
    zeile = _zeile(name, *zellen)
    assert zeile in README, zeile


def test_kein_bonus_ist_beim_median_deutlich_besser_als_kein_bonus_mit_startwert_1():
    """Die Kernaussage: kein Bonus (fest oder nachgestimmt) liegt beim Median mehr als 5 % unter dem festen Startwert 1 ohne Bonus."""
    for fl, ref in ((0, "3 249"), (1, "6 130")):
        basis = V.vergleich(fl, "ohne")["median"]
        assert A.tausend(basis) == ref
        for bonus in C.BONI:
            assert V.vergleich(fl, bonus, 0.01)["median"] >= 0.95 * basis, (fl, bonus)
            assert V.abstimm_messung(fl, bonus)[0] >= 0.95 * basis, (fl, bonus)


def test_nachgestimmt_mit_lampe_sind_die_boni_rund_doppelt_so_langsam():
    ohne, ohne_nie = V.abstimm_messung(1, "opt")
    assert ohne_nie == 3
    for bonus in C.BONI:
        med, nie = V.abstimm_messung(1, bonus)
        assert 1 <= nie <= 2, (bonus, nie)
    v = [V.abstimm_messung(1, bonus)[0] / ohne for bonus in C.BONI]
    assert f"das {A.zahl(min(v), 1)}- bis {A.zahl(max(v), 1)}-Fache" in README
    assert V.vergleich(1, "fortschritt", 0.01)["nie"] == 0 and V.vergleich(1, "ohne")["nie"] == 3


# --- Lernrate, Glättung und Bonus-Tabelle ------------------------------------------------------------------------------------------------------

LERN_BETAS = (0.008, 0.01, 0.012, 0.016, 0.02)


@pytest.mark.parametrize("name,alpha,kappa", [("α = 1, κ = 1", 1.0, 1.0), ("α = 0,5", 0.5, 1.0), ("α = 0,1", 0.1, 1.0), ("κ = 0,01", 1.0, 0.01)])
def test_tabelle_lernrate(name, alpha, kappa):
    zellen = [V.schwelle_zeile("fehler", b)["sitzt"] if (alpha, kappa) == (1.0, 1.0) else V.lernrate_zeile("fehler", alpha, kappa, b)["sitzt"]
              for b in LERN_BETAS]
    zeile = _zeile(name, *zellen)
    assert zeile in README, zeile


def test_lernfortschritt_sitzt_auch_bei_kleinerer_lernrate_nie():
    for alpha, kappa in ((0.5, 1.0), (0.1, 1.0), (1.0, 0.01)):
        for beta in (0.005, 0.008, 0.01, 0.012, 0.016, 0.02, 0.05):
            assert V.lernrate_zeile("fortschritt", alpha, kappa, beta)["sitzt"] == 0


def test_startwert_10_bei_w200_sitzt_nur_voruebergehend():
    zeilen = V.lies("nfl_start10.csv")
    assert len(zeilen) == 90
    je = {b: [z for z in zeilen if z["budget"] == b] for b in (100_000, 300_000, 1_000_000)}
    sitzt = {b: sum(z["anteil_ende"] >= C.SITZT_AB for z in je[b]) for b in je}
    assert sitzt == {100_000: 27, 300_000: 0, 1_000_000: 0}
    assert sitzt[100_000] == V.werte_zeile(200, "10", 0.85)["sitzt"]
    assert not any(z["geloest_nach"] is None for z in je[1_000_000])
    assert "27 von 30 bei 0,85 × β*" in README


# --- Die Schnellstarts halten, was ihre Hilfetexte sagen -------------------------------------------------------------------------------------

@pytest.mark.parametrize("name,sitzt", [("Die Falle: Vorhersagefehler", True), ("Knapp unter der Schwelle", False),
                                        ("Knapp über der Schwelle", True), ("Zählbonus gleicher Stärke", False),
                                        ("Lernfortschritt gleicher Stärke", False)])
def test_presets_halten_was_die_hilfe_sagt(name, sitzt):
    p = C.PRESETS[name]
    bstern = S.beta_stern(W.werte_exakt(p["seed"])[0], C.WERTE_LIVE)
    beta = C.BETA_RELATIV[p["beta"]] * bstern if p["beta"] in C.BETA_RELATIV else float(p["beta"])
    anteil = L.lauf(p["seed"], p["bonus"], beta).anteil_ende
    assert anteil >= C.SITZT_AB if sitzt else anteil < C.FREI_UNTER


def test_lernrate_zaehlung_im_satz():
    zeilen = {b: [V.schwelle_zeile("fehler", b)["sitzt"]] + [V.lernrate_zeile("fehler", a, k, b)["sitzt"]
                                                             for a, k in ((0.5, 1.0), (0.1, 1.0), (1.0, 0.01))] for b in LERN_BETAS}
    assert max(zeilen[0.008] + zeilen[0.01]) == 5
    assert min(zeilen[0.012]) == 15 and max(zeilen[0.012]) == 17
    assert min(zeilen[0.016] + zeilen[0.02]) == 26
    for satz in ("höchstens 5 von 30", "15 bis 17", "mindestens 26"):
        assert satz in README, satz


def test_preset_hilfe_nennt_das_vielfache_der_schwelle():
    bstern = S.beta_stern(W.werte_exakt(C.DEFAULT_SEED)[0], C.WERTE_LIVE)
    assert f"{A.zahl(0.02 / bstern, 1)}-Fache" in C.PRESET_HELP["Die Falle: Vorhersagefehler"]


# --- Grenzen der Formel und der Abstimmung (aus der unabhängigen Aussagenprüfung) --------------------------------------------------------------

def test_fester_startwert_bei_sehr_grossem_beta_sitzen_wieder_weniger():
    assert [V.schwelle_zeile("fehler", b, "fest")["sitzt"] for b in (0.02, 0.05, 1.0)] == [28, 14, 1]
    bstern = S.beta_stern(min(z["v_lampe"] for z in V.lies("nfl_vstern.csv")), 50, 1.0)      # Startwert 1 liegt unter jedem V*
    assert round(0.02 / bstern) == 8
    assert "rund 8 × β*, noch 28 von 30; bei β = 0,05 noch 14, bei β = 1 einer" in README


def test_beta_ist_das_vielfache_der_schwelle_des_jeweiligen_lagers():
    v = {z["seed"]: z["v_lampe"] for z in V.lies("nfl_vstern.csv")}
    zeilen = V.waehle("nfl_werte.csv", bonus="fehler", werte=50)
    for z in zeilen:
        start = None if z["start"] == "opt" else float(z["start"])
        assert z["beta"] == pytest.approx(z["faktor"] * S.beta_stern(v[z["seed"]], 50, start), rel=1e-9)
    assert len({z["beta"] for z in zeilen if z["start"] == "opt" and z["faktor"] == 1.0}) > 1    # nicht ein gemeinsamer Median
    assert "mit der Schwelle β* des\njeweiligen Lagers" in README


def test_nur_ein_startwert_unter_v_stern_senkt_die_schwelle():
    def je_lager(start):
        return {z["seed"]: z["beta"] for z in V.waehle("nfl_werte.csv", bonus="fehler", werte=50, start=start, faktor=1.0)}

    opt, zwei, zehn = je_lager("opt"), je_lager("2"), je_lager("10")
    assert all(zwei[s] < opt[s] for s in opt)
    assert all(zehn[s] == pytest.approx(opt[s], rel=1e-9) for s in opt)
    assert "nur ein Startwert unter V* senkt sie" in README


def test_w2_mehrheit_erst_ab_1_7():
    assert V.werte_zeile(2, "opt", 1.4)["sitzt"] == 13 and V.werte_zeile(2, "opt", 1.7)["sitzt"] == 30
    assert V.erster_faktor_mit_mehrheit(V.sprungkurve(2, "opt")) == 1.7


def test_abstimmung_waehlt_bei_jedem_bonus_das_kleinste_beta_des_rasters():
    for fl in (0, 1):
        for bonus in C.BONI:
            assert V.abstimm_wahl(fl, bonus)["beta"] == 0.001, (fl, bonus)
    assert "kleinste β des Rasters" in README


def test_unter_der_schwelle_bei_w200():
    assert len(V.lies("nfl_w200.csv")) == 180
    assert [V.werte_zeile(200, "opt", f)["sitzt"] for f in (0.5, 0.85, 0.95)] == [7, 7, 6]
    for budget in (300_000, 1_000_000):
        assert V.w200_zeile(0.5, budget)["sitzt"] == 0 and V.w200_zeile(0.85, budget)["sitzt"] == 0
    assert V.w200_zeile(0.95, 1_000_000)["sitzt"] == 1
    sitzend = [z["seed"] for z in V.waehle("nfl_w200.csv", faktor=0.95, budget=1_000_000) if z["anteil_ende"] >= C.SITZT_AB]
    assert sitzend == [3010]
    for satz in ("7, 7 und 6 von 30", "Zufalls-Seed 3010", "einer von 30 auch nach\n  1 000 000 Schritten"):
        assert satz in README, satz
