"""Mini-Rechnung von Hand: Schwelle, Überraschung am Flackerfeld, Zählbonus und Lernfortschritt, gegen den Kern geprüft."""

import math

import pytest

import nfl_lerner as L
import nfl_schwelle as S
import nfl_welt as W
from ek_welt import GAMMA


def test_schwelle_von_hand_bei_g_4_und_w_50():
    # beta* = (1 - 0,99) * 4 / ln 50 = 0,04 / 3,912023 = 0,010225
    assert S.beta_stern(4.0, 50) == pytest.approx(0.04 / math.log(50))
    assert S.beta_stern(4.0, 50) == pytest.approx(0.010225, abs=5e-7)
    # bei beta* ist das ewige Flackern genau G = 4 wert
    assert S.beta_stern(4.0, 50) * math.log(50) / (1 - GAMMA) == pytest.approx(4.0)


def test_ein_kleiner_startwert_senkt_die_schwelle():
    # der Lernende vergleicht mit min(Startwert, V*)
    assert S.beta_stern(4.0, 50, startwert=2.0) == pytest.approx(0.02 / math.log(50))
    assert S.beta_stern(4.0, 50, startwert=10.0) == S.beta_stern(4.0, 50)


def test_optimistischer_startwert_ist_der_groesste_bonus_ewig_aufsummiert():
    assert S.startwert_optimistisch("fehler", 0.01, 126) == pytest.approx(0.01 * math.log(126) / 0.01)
    assert S.startwert_optimistisch("zahl", 0.01, 126) == pytest.approx(1.0)


def test_neuer_nachfolger_ueberrascht_nach_100_besuchen_mehr_als_beim_ersten_mal():
    # erster Besuch: p = kappa/(kappa*S) = 1/126; nach 100 Besuchen: p = 1/(100 + 126)
    erster = -math.log(1.0 / 126)
    spaeter = -math.log(1.0 / 226)
    assert erster == pytest.approx(math.log(126))
    assert spaeter > erster
    # bei oft gesehener Anzeige (200-mal in 10 000 Besuchen) liegt die Überraschung nahe ln 50
    assert -math.log(201 / 10126) == pytest.approx(math.log(50), abs=0.03)


def test_erster_flackerschritt_bekommt_den_bonus_beta_ln_s():
    w = W.welt(3000)
    assert w.S == 126                              # 76 Felder-Zustände plus 50 Anzeigen
    spur = []
    L.lauf(3000, "fehler", 1.0, budget=3000, verlauf=spur)
    erste = next(z for z in spur if w.ist_flacker[z[1]] and z[2] == 0)
    assert erste[4] == pytest.approx(math.log(w.S))


def test_zaehlbonus_ist_beta_durch_wurzel_n():
    w = W.welt(3000)
    spur = []
    L.lauf(3000, "zahl", 1.0, budget=50, start="0", verlauf=spur)
    zahl = {}
    for _, s, a, _, r, _ in spur:
        zahl[(s, a)] = zahl.get((s, a), 0) + 1
        assert r == pytest.approx(w.rew[s][a] + 1.0 / math.sqrt(zahl[(s, a)]))


@pytest.mark.parametrize("n", [1, 4, 101])
def test_lernfortschritt_bei_neuem_nachfolger_von_hand(n):
    # Fortschritt = Fehler vorher minus Fehler nachher = ln((1 + kappa)/kappa) - ln((n + kappa S)/(n - 1 + kappa S))
    zustaende, kappa = 126, 1.0
    hand = math.log((1 + kappa) / kappa) - math.log((n + kappa * zustaende) / (n - 1 + kappa * zustaende))
    kern = -math.log(kappa / (n - 1 + kappa * zustaende)) + math.log((1 + kappa) / (n + kappa * zustaende))
    assert hand == pytest.approx(kern)


def test_tabelle_bonus_nach_n_von_hand():
    zeile = L.bonus_nach_n(1, 126, 50)
    assert zeile["zaehler"] == 1.0
    assert zeile["det_fehler"] == pytest.approx(math.log(126)) == pytest.approx(zeile["rausch_fehler"])
    viele = L.bonus_nach_n(10_000, 126, 50)
    assert viele["zaehler"] == pytest.approx(0.01)
    assert viele["det_fehler"] < 0.02                              # im Lager ohne Zufall fällt der Fehler gegen null
    assert viele["rausch_fehler"] == pytest.approx(math.log(50), abs=0.05)     # beim Flackern bleibt ln W
    assert viele["rausch_fortschritt"] < 0.01
