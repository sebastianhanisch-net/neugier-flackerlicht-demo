"""Presets: vollständig, gültig, Standard-Preset gleich den Standardeinstellungen; Permalink rastet ein."""

import pytest

import nfl_constants as C
import nfl_presets as P


def test_jedes_preset_hat_hilfe_und_alle_schluessel():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) == set(P.PRESET_KEYS), name
        assert C.PRESET_HELP[name]


def test_preset_werte_sind_erlaubt():
    for preset in C.PRESETS.values():
        assert preset["bonus"] in C.BONI and preset["beta"] in C.BETA_STUFEN and 0 <= preset["seed"] <= C.SEED_MAX


def test_das_erste_preset_ist_der_standard():
    erstes = next(iter(C.PRESETS.values()))
    assert all(erstes[k] == P.SETTING_SPECS[sk].default for k, sk in P.PRESET_KEYS.items())


def test_presets_sind_paarweise_verschieden():
    assert len({tuple(sorted(p.items())) for p in C.PRESETS.values()}) == len(C.PRESETS)


@pytest.mark.parametrize("state_key,eingabe,soll", [
    ("w", "7", 5), ("w", "8", 10), ("w", "1000", 200), ("w", "-3", 2), ("seed", "-5", 0), ("seed", "10000000", C.SEED_MAX),
])
def test_permalink_werte_werden_eingerastet(state_key, eingabe, soll):
    assert P.SETTING_SPECS[state_key].caster(eingabe) == soll


@pytest.mark.parametrize("state_key,eingabe", [("bonus", "nix"), ("beta", "0.5"), ("start", "3"), ("dauer", "x"), ("seed", "abc"), ("w", "nan")])
def test_permalink_unlesbares_wird_abgelehnt(state_key, eingabe):
    with pytest.raises((ValueError, TypeError)):
        P.SETTING_SPECS[state_key].caster(eingabe)
