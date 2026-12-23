"""Eigenschaften, die ohne feste Zahlen gelten: gleiche Eingaben gleiche Läufe, Bonus 0 wie ohne Bonus, Anteile zwischen 0 und 1."""

import math

import pytest

import nfl_lerner as L
import nfl_schwelle as S
import nfl_welt as W


def _kurz(r):
    return (r.anteil_ende, r.dezil, r.treffer, r.geloest, r.geloest_nach)


@pytest.mark.parametrize("bonus", ["fehler", "zahl", "fortschritt"])
def test_bonus_null_ist_derselbe_lauf_wie_ohne_bonus_bei_gleichem_startwert(bonus):
    # beim optimistischen Start wäre bei beta = 0 auch der Startwert 0, deshalb hier der feste Startwert 1
    ohne = L.lauf(3001, "ohne", 0.0, budget=8000)
    mit_null = L.lauf(3001, bonus, 0.0, budget=8000, start=1)
    assert _kurz(mit_null) == _kurz(ohne)


@pytest.mark.parametrize("bonus", ["fehler", "zahl", "fortschritt", "ohne"])
def test_gleiche_eingaben_gleiche_laeufe(bonus):
    a = L.lauf(3005, bonus, 0.01, budget=6000, spur=True)
    b = L.lauf(3005, bonus, 0.01, budget=6000, spur=True)
    assert _kurz(a) == _kurz(b) and a.besuche == b.besuche


def test_anteile_liegen_zwischen_null_und_eins_und_passen_zum_letzten_zehntel():
    r = L.lauf(3000, "fehler", 0.05, budget=20_000, spur=True)
    assert all(0.0 <= d <= 1.0 for d in r.dezil) and r.anteil_ende == r.dezil[9]
    assert sum(r.besuche.values()) == 2000
    assert r.treffer is None or r.geloest_nach is None or r.treffer <= r.geloest_nach


def test_ohne_flackerfeld_haengt_der_vorhersagefehler_nur_vom_zaehler_ab():
    w = W.welt(3000, flackern=False)
    assert not w.flacker
    spur, beta, kappa = [], 0.01, 1.0
    L.lauf(3000, "fehler", beta, budget=3000, flackern=False, verlauf=spur)
    zahl = {}
    for _, s, a, _, r, _ in spur:
        n = zahl.get((s, a), 0)
        soll = beta * -math.log((n + kappa) / (n + kappa * w.S))      # immer derselbe Nachfolger: c = n
        assert min(abs(r - soll), abs(r - soll - 1.0)) < 1e-12
        zahl[(s, a)] = n + 1


def test_schwelle_waechst_mit_v_und_faellt_mit_w():
    assert S.beta_stern(5.0, 50) > S.beta_stern(4.0, 50)
    assert S.beta_stern(4.0, 200) < S.beta_stern(4.0, 50) < S.beta_stern(4.0, 2)


@pytest.mark.parametrize("werte", [2, 200])
def test_der_wert_an_der_lampe_haengt_nicht_an_der_zahl_der_anzeigen(werte):
    w = W.welt(3000, werte=werte)
    P, R = w.PR()
    from ek_welt import politik_iteration

    V, _, _ = politik_iteration(P, R)
    assert float(V[w.ist_flacker.index(True)]) == pytest.approx(W.werte_exakt(3000)[0], abs=1e-8)


def test_positionen_von_anzeigezustaenden_sind_das_lampenfeld():
    w = W.welt(3000)
    karte = W.karte(w)
    assert all(karte.positionen[f] == karte.lampe for f in w.flacker)
