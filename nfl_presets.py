"""Permalink (Begrenzen, Einrasten), Schnellstart und der Knopf für einen neuen Zufalls-Seed. Ein Preset setzt die Werte von Reiter 1 (Bonus,
Bonusstärke, Zufalls-Seed); die Regler der Reiter 2 und 3 gehören nicht dazu."""

import math
import random
from dataclasses import dataclass
from typing import Callable

import streamlit as st

import nfl_constants as C


@dataclass(frozen=True)
class SettingSpec:
    url_param: str
    caster: Callable
    default: object
    lo: float | None = None
    hi: float | None = None


def _aus(werte):
    """Nur einer der erlaubten Werte; alles andere ist ungültig und wird ignoriert."""
    def cast(value):
        if value in werte:
            return value
        raise ValueError(value)
    return cast


def _naechster(werte):
    """Auf den nächsten erlaubten Wert einrasten (kleinerer Wert bei Gleichstand)."""
    def cast(value):
        x = float(value)
        if not math.isfinite(x):
            raise ValueError(value)
        return min(werte, key=lambda w: (abs(w - x), w))
    return cast


def _seed(value):
    return max(0, min(C.SEED_MAX, int(value)))


SETTING_SPECS = {
    "bonus": SettingSpec("bonus", _aus(C.BONI), C.DEFAULT_BONUS),
    "beta": SettingSpec("beta", _aus(C.BETA_STUFEN), C.DEFAULT_BETA),
    "seed": SettingSpec("seed", _seed, C.DEFAULT_SEED, 0, C.SEED_MAX),
    "w": SettingSpec("w", _naechster(C.W_STUFEN), C.WERTE_LIVE, C.W_STUFEN[0], C.W_STUFEN[-1]),
    "start": SettingSpec("start", _aus(C.STARTS), "opt"),
    "dauer": SettingSpec("dauer", _aus(C.BONI), "fehler"),
}
PRESET_KEYS = {"bonus": "bonus", "beta": "beta", "seed": "seed"}


def init_session_state_defaults():
    for state_key, spec in SETTING_SPECS.items():
        if state_key not in st.session_state:
            st.session_state[state_key] = spec.default


def load_permalink_settings():
    """Einmal je Sitzung: Werte aus der Adresszeile übernehmen, eingerastet; Unlesbares wird ignoriert."""
    if "permalink_loaded" in st.session_state:
        return
    qp = st.query_params
    for state_key, spec in SETTING_SPECS.items():
        if spec.url_param in qp:
            try:
                st.session_state[state_key] = spec.caster(qp[spec.url_param])
            except (ValueError, TypeError):
                continue
    st.session_state["permalink_loaded"] = True


def sync_query_params(values):
    """`values`: {state_key: aktueller Wert}; die Adresszeile spiegelt die Konfiguration."""
    try:
        for state_key, value in values.items():
            st.query_params[SETTING_SPECS[state_key].url_param] = str(value)
    except Exception:
        pass


def preset_wert(preset, state_key):
    """Wert, den ein Preset für diesen Regler meint (ohne Eintrag: der Standardwert)."""
    return preset.get(state_key, SETTING_SPECS[state_key].default)


def apply_preset(name):
    for key, state_key in PRESET_KEYS.items():
        st.session_state[state_key] = preset_wert(C.PRESETS[name], key)


def aktives_preset():
    """Name des Presets, dessen Werte genau den aktuellen Einstellungen von Reiter 1 entsprechen, sonst None."""
    for name, preset in C.PRESETS.items():
        if all(st.session_state.get(sk, SETTING_SPECS[sk].default) == preset_wert(preset, k) for k, sk in PRESET_KEYS.items()):
            return name
    return None


def sidebar_presets():
    st.header("🎯 Schnellstart")
    st.caption("Ein Beispiel für Reiter 1 laden:")
    aktiv = aktives_preset()
    for name in C.PRESETS:
        st.button(name, width="stretch", on_click=apply_preset, args=(name,), help=C.PRESET_HELP.get(name, ""), key=f"preset_{name}",
                  type="primary" if aktiv == name else "secondary")


def randomize_seed():
    st.session_state["seed"] = random.randint(0, C.SEED_MAX)
