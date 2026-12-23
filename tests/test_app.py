"""Die ganze App mit AppTest: jedes Preset, jeder Regler an seinen Rändern, Permalink, Kennzahlen, Reiter und Klapptexte."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import nfl_auswertung as A
import nfl_constants as C
import nfl_lerner as L
import nfl_schwelle as S
import nfl_welt as W

APP = str(Path(__file__).resolve().parent.parent / "app.py")


def _app(**query) -> AppTest:
    at = AppTest.from_file(APP, default_timeout=180)
    for k, v in query.items():
        at.query_params[k] = v
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _metrik(at, label):
    return next(m.value for m in at.metric if m.label == label)


def _beta(stufe, seed):
    b = S.beta_stern(W.werte_exakt(seed)[0], C.WERTE_LIVE)
    return C.BETA_RELATIV[stufe] * b if stufe in C.BETA_RELATIV else float(stufe)


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_kennzahlen_der_presets(name):
    at = _app()
    at.button(key="preset_" + name).click().run()
    assert not at.exception
    p = C.PRESETS[name]
    r = L.lauf(p["seed"], p["bonus"], _beta(p["beta"], p["seed"]))
    assert _metrik(at, "Am Flackerfeld (letzte 10 %)") == A.prozent(r.anteil_ende, 1)
    assert _metrik(at, "Erste Belohnung nach") == A.schritte(r.treffer, C.BUDGET)
    assert _metrik(at, "Lager gelöst nach") == A.schritte(r.geloest_nach, C.BUDGET)


@pytest.mark.parametrize("bonus", C.BONI)
@pytest.mark.parametrize("stufe", [C.BETA_STUFEN[0], "0.3", "u", "o"])
def test_raender_von_reiter_1(bonus, stufe):
    at = _app(bonus=bonus, beta=stufe, seed=str(C.SEED_MAX))
    assert at.selectbox(key="bonus").value == bonus and at.selectbox(key="beta").value == stufe


@pytest.mark.parametrize("w", [C.W_STUFEN[0], C.W_STUFEN[-1]])
@pytest.mark.parametrize("start", C.STARTS)
def test_raender_von_reiter_2(w, start):
    at = _app(w=str(w), start=start)
    assert at.select_slider(key="w").value == w and at.radio(key="start").value == start
    assert any(f"(W = {w})" in e.value for e in list(at.success) + list(at.info) + list(at.warning))


@pytest.mark.parametrize("dauer", C.BONI)
def test_reiter_3_jeder_bonus(dauer):
    at = _app(dauer=dauer)
    assert at.radio(key="dauer").value == dauer


def test_permalink_wird_eingerastet_und_unlesbares_ignoriert():
    at = _app(bonus="nix", beta="0.7", seed="-4", w="6", start="x", dauer="y")
    assert at.selectbox(key="bonus").value == C.DEFAULT_BONUS
    assert at.selectbox(key="beta").value == C.DEFAULT_BETA
    assert at.session_state["seed"] == 0
    assert at.select_slider(key="w").value == 5
    assert at.radio(key="start").value == "opt" and at.radio(key="dauer").value == "fehler"


def test_adresszeile_spiegelt_die_einstellungen():
    at = _app()
    at.selectbox(key="bonus").set_value("zahl").run()
    assert at.query_params["bonus"] in ("zahl", ["zahl"])
    assert at.query_params["seed"] in (str(C.DEFAULT_SEED), [str(C.DEFAULT_SEED)])


def test_drei_reiter_und_die_drei_klapptexte_am_ende():
    at = _app()
    assert [t.label for t in at.tabs] == ["1 · Vor der Lampe", "2 · Die Schwelle", "3 · Vorübergehend oder für immer"]
    labels = [e.label for e in at.expander]
    assert labels[:2] == ["💬 In einfachen Worten", "So funktioniert die Demo"]
    assert labels[-3:] == ["🔬 Fachteil: Boni, Herleitung der Schwelle, Vergleichsläufe, Literatur", "🚧 Wo die Annahmen enden",
                           "📐 Mathematische Formulierung"]
