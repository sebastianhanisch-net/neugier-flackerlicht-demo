"""Sichtbare Texte: keine Gerüstreste, keine Planungswörter, echte Umlaute, alle Textfunktionen liefern Text ohne Platzhalter."""

import re
from pathlib import Path

import pytest

import nfl_constants as C
import nfl_texte as T

ROOT = Path(__file__).resolve().parent.parent
DATEIEN = [ROOT / "README.md", ROOT / "app.py"] + sorted(ROOT.glob("nfl_*.py"))


def _alle_texte():
    funktionen = [T.dauer_tabelle(), T.bonus_tabelle(), T.fachteil_boni(), T.fachteil_schwelle(), T.fachteil_vergleich(),
                  T.fachteil_nebenbefunde(), T.grenzen()]
    for w in C.W_STUFEN:
        for start in C.STARTS:
            funktionen.append(T.formel_mit_zahlen(w, start))
    return [T.INTRO, T.AUFBAU, T.SCHWELLE_EINLEITUNG, T.MATHE, T.LITERATUR] + funktionen


@pytest.mark.parametrize("pfad", DATEIEN, ids=lambda p: p.name)
def test_keine_gerueste_oder_planungswoerter(pfad):
    text = pfad.read_text(encoding="utf-8")
    for wort in ("TODO", "Vormessung", "PLAN-", "Planprüfung", "planung", "Saatwert", "C:\\Users", "C:/Users", "server.port"):
        assert wort not in text, wort
    assert not re.search(r"\bStück\b", text), "Stück"


def test_texte_sind_nicht_leer_und_ohne_platzhalter():
    for text in _alle_texte():
        ohne_formeln = re.sub(r"\$[^$]*\$", "", text)
        assert text.strip() and not re.search(r"\{[A-Za-z_]", ohne_formeln) and "None" not in text and "nan" not in text.split()


@pytest.mark.parametrize("ascii_wort", ["ueber", "fuer", "waehl", "koenn", "Loesung", "moeglich", "haeng", "naechst", "zurueck"])
def test_echte_umlaute_in_app_und_readme(ascii_wort):
    for text in [(ROOT / "README.md").read_text(encoding="utf-8")] + _alle_texte():
        assert ascii_wort.lower() not in re.sub(r"https?://[^\s)]+", "", text).lower(), ascii_wort


def test_readme_nennt_die_geschwister_und_den_live_link():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for repo in ("wuerfeln-reicht-nicht-demo", "zaehler-oder-optimismus-demo", "rmax-demo", "vorwissen-beim-erkunden-demo",
                 "erkunden-verfahrenswahl-demo", "neugier-flackerlicht-demo"):
        assert f"https://github.com/sebastianhanisch-net/{repo}" in readme, repo
    assert "https://sebastianhanisch-neugier-flackerlicht-demo.streamlit.app/" in readme
    assert "Erkunden bei seltener Belohnung" in readme and "Zufalls-Seed" in readme
