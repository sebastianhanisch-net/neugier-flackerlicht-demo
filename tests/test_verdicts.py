"""Verdikte an von Hand gesetzten Werten: jede Schwelle und jede Zahl im Text."""

import pytest

import nfl_auswertung as A


def test_lauf_sitzt_ab_genau_50_prozent():
    art, text = A.verdict_lauf(0.5, 11_961, 100_000)
    assert art == "warning" and "sitzt an der Lampe" in text and "50 %" in text and "11 961 Schritten" in text
    assert A.verdict_lauf(0.4999, 11_961, 100_000)[0] == "info"


def test_lauf_frei_unter_10_prozent():
    art, text = A.verdict_lauf(0.004, 5_693, 100_000)
    assert art == "success" and "nicht hängen" in text and "0,4 %" in text and "5 693" in text
    assert A.verdict_lauf(0.1, 5_693, 100_000)[0] == "info"
    assert A.verdict_lauf(0.0999, None, 100_000)[0] == "success"


def test_lauf_ohne_loesung_sagt_nicht_geloest():
    art, text = A.verdict_lauf(0.002, None, 100_000)
    assert "nicht" in text and "100 000" in text and "Gelöst war" not in text


def test_schwelle_erfolg_nur_wenn_der_sprung_bei_der_formel_liegt():
    art, text = A.verdict_schwelle(1.15, 0, 30, 30, 50)
    assert art == "success" and "1,15-Fachen" in text and "0 von 30" in text and "30 von 30" in text and "W = 50" in text
    art, text = A.verdict_schwelle(1.0, 1, 30, 30, 50)
    assert art == "info" and "schon darunter" in text and "1 von 30" in text
    assert A.verdict_schwelle(1.0, 0, 30, 30, 50)[0] == "success"
    assert A.verdict_schwelle(1.4, 0, 12, 30, 2)[0] == "warning"
    assert A.verdict_schwelle(0.85, 20, 30, 30, 5)[0] == "warning"
    assert A.verdict_schwelle(None, 0, 0, 30, 2)[0] == "info"


def test_dauer_vorlaeufig_bleibend_und_nie():
    art, text = A.verdict_dauer([(30_000, 0.29), (100_000, 0.23), (1_000_000, 0.011)])
    assert art == "success" and "vorübergehend" in text and "29 % bei 30 000" in text and "1 % bei 1 000 000" in text
    assert A.verdict_dauer([(30_000, 0.7), (1_000_000, 1.0)])[0] == "warning"
    assert "nie nennenswert" in A.verdict_dauer([(30_000, 0.02), (100_000, 0.01)])[1]
    art, text = A.verdict_dauer([(30_000, 0.3), (100_000, 0.2)])
    assert art == "info"


@pytest.mark.parametrize("x,soll", [(0.0111, "0,011"), (0.0095, "0,0095"), (0.012, "0,012"), (0.02, "0,020"), (0.3, "0,3"), (1.0, "1"),
                                   (0.001, "0,0010")])
def test_beta_schreibweise(x, soll):
    assert A.beta_text(x) == soll


def test_kennzahl_nennt_das_budget_statt_nie():
    assert A.schritte(None, 100_000) == "nicht in 100 000 Schritten"
    assert A.schritte(5_693, 100_000) == "5 693 Schritten"


def test_zahlen_schreibweise():
    assert A.tausend(100000) == "100 000" and A.tausend(None) == "nie" and A.tausend(float("inf")) == "nie"
    assert A.prozent(0.256) == "26 %" and A.prozent(0.256, 1) == "25,6 %" and A.zahl(4.358, 2) == "4,36"
