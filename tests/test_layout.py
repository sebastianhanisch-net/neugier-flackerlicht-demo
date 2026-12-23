"""Layout: fester Kopf, Schnellstart oben in der Seitenleiste, aktives Preset hervorgehoben, höchstens zwei Regler je Reiter."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import nfl_constants as C
import nfl_presets as P

APP = str(Path(__file__).resolve().parent.parent / "app.py")
REGLER_ARTEN = ("slider", "number_input", "select_slider", "selectbox", "radio", "toggle", "checkbox", "text_input")
ANDERER_WERT = {"bonus": "zahl", "beta": "0.1", "w": 10, "start": "10", "dauer": "zahl"}


def _app() -> AppTest:
    at = AppTest.from_file(APP, default_timeout=180)
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _typen(at) -> dict:
    return {b.label: b.proto.type for b in at.sidebar.button if b.label in C.PRESETS}


def _regler(at, key):
    for art in REGLER_ARTEN:
        try:
            return getattr(at, art)(key=key)
        except KeyError:
            continue
    raise AssertionError(f"Regler {key} fehlt")


def test_presets_stehen_in_der_seitenleiste_und_nicht_im_hauptbereich():
    at = _app()
    assert [b.label for b in at.sidebar.button] == list(C.PRESETS)
    assert not [b for b in at.main.button if b.label in C.PRESETS]


def test_titel_steht_im_festen_kopf():
    at = _app()
    assert "st-key-kopf" in " ".join(h.proto.body for h in at.get("html"))
    assert at.title[0].value


def test_hoechstens_zwei_regler_je_reiter():
    at = _app()
    for reiter in at.tabs:
        schluessel = {w.key for art in REGLER_ARTEN for w in getattr(reiter, art) if w.key}
        assert len(schluessel) <= 2, (reiter.label, schluessel)
    assert not [w for art in REGLER_ARTEN for w in getattr(at.sidebar, art)]


def test_beim_start_ist_genau_das_standard_preset_hervorgehoben():
    assert [n for n, typ in _typen(_app()).items() if typ == "primary"] == [next(iter(C.PRESETS))]


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_angeklicktes_preset_ist_hervorgehoben_und_setzt_seine_werte(name):
    at = _app()
    for key in ("bonus", "beta"):
        _regler(at, key).set_value(ANDERER_WERT[key])
    at.run()
    at.button(key="preset_" + name).click().run()
    assert not at.exception
    assert _regler(at, "bonus").value == C.PRESETS[name]["bonus"]
    assert _regler(at, "beta").value == C.PRESETS[name]["beta"]
    assert at.session_state["seed"] == C.PRESETS[name]["seed"]
    assert [n for n, typ in _typen(at).items() if typ == "primary"] == [name]
    at.run()
    assert [n for n, typ in _typen(at).items() if typ == "primary"] == [name]


@pytest.mark.parametrize("key", ["bonus", "beta"])
def test_jede_aenderung_eines_preset_reglers_hebt_die_hervorhebung_auf(key):
    at = _app()
    at.button(key="preset_Knapp unter der Schwelle").click().run()      # von hier aus führt keine einzelne Änderung zu einem anderen Preset
    _regler(at, key).set_value(ANDERER_WERT[key]).run()
    assert not at.exception
    assert "primary" not in _typen(at).values()


def test_wer_die_werte_eines_presets_von_hand_einstellt_bekommt_es_markiert():
    at = _app()
    _regler(at, "bonus").set_value("zahl").run()
    assert [n for n, typ in _typen(at).items() if typ == "primary"] == ["Zählbonus gleicher Stärke"]


def test_ein_neuer_zufalls_seed_hebt_die_hervorhebung_auf():
    at = _app()
    next(b for b in at.button if "Zufalls-Seed" in b.label).click().run()
    assert not at.exception
    assert at.session_state["seed"] != C.DEFAULT_SEED and "primary" not in _typen(at).values()


@pytest.mark.parametrize("key", ["w", "start", "dauer"])
def test_regler_der_reiter_2_und_3_lassen_das_preset_markiert(key):
    at = _app()
    _regler(at, key).set_value(ANDERER_WERT[key]).run()
    assert not at.exception
    assert [n for n, typ in _typen(at).items() if typ == "primary"] == [next(iter(C.PRESETS))]


def test_setting_specs_decken_alle_regler_ab():
    at = _app()
    schluessel = {w.key for art in REGLER_ARTEN for w in getattr(at, art) if w.key}
    assert schluessel <= set(P.SETTING_SPECS)
