"""Randfälle: kleinste Budgets und Anzeigenzahlen, Bonus 0, größte Bonusstärke, Wertgrenzen der Regler."""

import math

import pytest

import nfl_constants as C
import nfl_lerner as L
import nfl_schwelle as S
import nfl_welt as W


def test_kurzer_lauf_ohne_belohnung_meldet_nie():
    r = L.lauf(3000, "fehler", 0.02, budget=10, spur=True)
    assert r.treffer is None and r.geloest_nach is None and sum(r.besuche.values()) == 1


def test_zwei_anzeigen_sind_das_kleinste_w():
    w = W.welt(3000, werte=2)
    assert len(w.flacker) == 2
    assert S.beta_stern(4.0, 2) == pytest.approx(0.04 / math.log(2))


def test_beta_null_beim_optimistischen_start_heisst_startwert_null():
    assert L.startwert("fehler", 0.0, 126) == 0.0
    r = L.lauf(3000, "fehler", 0.0, budget=2000)
    assert 0.0 <= r.anteil_ende <= 1.0


@pytest.mark.parametrize("beta", [1e-9, 1.0, 5.0])
def test_sehr_kleine_und_grosse_beta_laufen(beta):
    for bonus in C.BONI:
        r = L.lauf(3001, bonus, beta, budget=3000)
        assert 0.0 <= r.anteil_ende <= 1.0


def test_groesster_regler_w_rechnet():
    r = L.lauf(3000, "fehler", 0.02, werte=max(C.W_STUFEN), budget=3000)
    assert 0.0 <= r.anteil_ende <= 1.0
