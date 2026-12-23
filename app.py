"""Neugier und das Flackerlicht: wann ein Bonus hängen bleibt - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Teil der Reihe „Erkunden bei seltener Belohnung“. Ein Lernender bekommt für Überraschung eine Zusatzbelohnung. Was passiert, wenn etwas jedes Mal
überrascht und trotzdem nichts lehrt, wie eine zufällig flackernde Lampe?

Lauffähig mit: streamlit run app.py
"""

# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)
import os

# BLAS auf einen Thread: muss vor dem ersten numpy-Import stehen (np.linalg.solve ist bei überbuchten Kernen sehr langsam).
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"

import streamlit as st

import modul_frisch

modul_frisch.aktualisieren(__file__)      # vor den Hilfsimporten: nach einem Update neu laden, bevor einzelne Namen importiert werden

import nfl_auswertung as A
import nfl_constants as C
import nfl_lerner as L
import nfl_plots as P
import nfl_schwelle as S
import nfl_texte as T
import nfl_vorrechnung as V
import nfl_welt as W
from nfl_layout import dunkles_design, kopf_css
from nfl_presets import (
    init_session_state_defaults,
    load_permalink_settings,
    randomize_seed,
    sidebar_presets,
    sync_query_params,
)

modul_frisch.aktualisieren(__file__)      # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title="Neugier und das Flackerlicht – Sebastian Hanisch", layout="wide")


@st.cache_data(show_spinner=False, max_entries=60)
def _lauf(seed, bonus, beta):
    """Ein Lauf über 100 000 Schritte (unter einer halben Sekunde); bonus 'ohne' ist die Vergleichslinie mit Startwert 1."""
    return L.lauf(seed, bonus, beta, werte=C.WERTE_LIVE, spur=True)


@st.cache_data(show_spinner=False, max_entries=60)
def _welt_werte(seed):
    """Karte, Zustandszahl und die exakten Werte V* an der Lampe und am Start."""
    w = W.welt(seed, werte=C.WERTE_LIVE)
    v_lampe, v_start = W.werte_exakt(seed)
    return W.karte(w), w.S, v_lampe, v_start


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in nfl_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("💡 " + C.APP_TITLE)
st.markdown(T.INTRO)

# erklaerseite:einfach:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/neugier-flackerlicht-erklaert.json, nicht von Hand ändern)
with st.expander("💬 In einfachen Worten"):
    st.markdown(
        """
Ein Lernprogramm sucht in einem kleinen Lager das Ziel. Weil es selten belohnt wird, bekommt es zusätzlich einen Bonus, wenn etwas Unerwartetes passiert.

Eine Lampe, die zufällig flackert, überrascht jedes Mal und lehrt nichts. Bewertet das Programm Unbekanntes anfangs hoch und ist der Bonus stark genug, bleibt es davor sitzen und geht nicht mehr zum Ziel.

Ein Bonus, der mit jedem Mal kleiner wird, lässt es wieder los. In diesen Versuchen half keiner der Boni beim Suchen deutlich.

[Ausführlich und verständlich erklärt, mit Fachteil](https://sebastianhanisch.net/neugier-flackerlicht-erklaert.html)
        """
    )
# erklaerseite:einfach:end

with st.expander("So funktioniert die Demo", expanded=True):
    st.markdown(T.AUFBAU)

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Beispiel zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()
    st.caption("Die Regler stehen in den drei Reitern.")

tab1, tab2, tab3 = st.tabs(["1 · Vor der Lampe", "2 · Die Schwelle", "3 · Vorübergehend oder für immer"])

# --- Reiter 1 ---------------------------------------------------------------------------------------------------------------------------------
with tab1:
    st.subheader("Bleibt der Lernende vor der Lampe sitzen?")
    c1, c2, c3 = st.columns([2, 2, 1])
    bonus = c1.selectbox("Bonus", list(C.BONI), format_func=C.BONUS_NAMEN.get, key="bonus",
                         help="Wofür es die Zusatzbelohnung gibt. Die drei Arten stehen oben in „So funktioniert die Demo“.")
    stufe = c2.selectbox("Bonusstärke β", list(C.BETA_STUFEN), format_func=T.beta_name, key="beta",
                         help="Mal wie stark der Bonus zählt. Die Schwelle β* dieses Lagers steht darunter. Die Zahlen der drei Boni sind nicht "
                              "vergleichbar: es sind verschiedene Größen.")
    c3.button("🎲 Neuer Zufalls-Seed", on_click=randomize_seed, width="stretch", help="Neues Lager: Türen und Lampenfeld werden neu gezogen.")

    seed = int(st.session_state["seed"])
    karte, zustaende, v_lampe, v_start = _welt_werte(seed)
    bstern = S.beta_stern(v_lampe, C.WERTE_LIVE)
    beta = C.BETA_RELATIV[stufe] * bstern if stufe in C.BETA_RELATIV else float(stufe)
    lauf = _lauf(seed, bonus, beta)
    ohne = _lauf(seed, "ohne", 0.0)

    st.caption(T.lager_satz(seed, v_lampe, bstern, beta, bonus, L.startwert(bonus, beta, zustaende)))
    m1, m2, m3 = st.columns(3)
    m1.metric("Am Flackerfeld (letzte 10 %)", A.prozent(lauf.anteil_ende, 1),
              help="Anteil der letzten 10 000 Schritte, in denen er auf dem Lampenfeld stand (mit oder ohne Anzeige). Ab 50 % heißt das „sitzt“.")
    m2.metric("Erste Belohnung nach", A.schritte(lauf.treffer, C.BUDGET), help="Erst dann weiß er, dass es ein Ziel gibt.")
    m3.metric("Lager gelöst nach", A.schritte(lauf.geloest_nach, C.BUDGET),
              help="Erstes Mal, dass der gierige Weg mindestens 95 % des bestmöglichen Werts erreicht, nachdem er die Belohnung schon gesehen hat. "
                   "Geprüft wird etwa alle 1 % der bisherigen Schritte.")
    st.plotly_chart(P.lagerkarte(karte, lauf.besuche), width="stretch", key="bild_karte", config={"displayModeBar": False})
    st.caption("Je dunkler ein Feld, desto öfter stand er in den letzten 10 % der Schritte darauf (Wurzel-Skala; Zahlen ab 10 %). "
               "Stern: Lampe, Kreis: Start, Quadrat: Ziel, grau: Wand.")
    art, text = A.verdict_lauf(lauf.anteil_ende, lauf.geloest_nach, C.BUDGET)
    getattr(st, art)(text)
    st.caption(T.vergleich_satz(ohne))

# --- Reiter 2 ---------------------------------------------------------------------------------------------------------------------------------
with tab2:
    st.subheader("Ab welcher Bonusstärke schnappt die Falle zu?")
    st.markdown(T.SCHWELLE_EINLEITUNG)
    c1, c2 = st.columns(2)
    w_wahl = c1.select_slider("Zahl der Anzeigen W", options=list(C.W_STUFEN), key="w",
                              help="Wie viele verschiedene Werte die Lampe zeigen kann, alle gleich wahrscheinlich.")
    start = c2.radio("Startwert", list(C.STARTS), format_func=C.START_NAMEN.get, key="start", horizontal=True,
                     help="Womit er jede Aktion anfangs bewertet. „Optimistisch“: β · ln S / (1 − γ) mit S Zuständen. Er wächst mit der "
                          "Bonusstärke und liegt nicht immer über V*.")
    kurven = {w: V.sprungkurve(w, start) for w in C.W_STUFEN}
    st.plotly_chart(P.sprungbild(kurven, w_wahl), width="stretch", key="bild_sprung", config={"displayModeBar": False})
    st.caption("Nur der Vorhersagefehler. Vorgerechnet: 30 Läufe je Punkt (Zufalls-Seeds 3000 bis 3029), 100 000 Schritte. "
               "Die senkrechte Linie ist die Formel, ohne freie Größe.")
    kurve = {f: (s, n) for f, s, n in kurven[w_wahl]}
    art, text = A.verdict_schwelle(V.erster_faktor_mit_mehrheit(kurven[w_wahl]), kurve[C.FAKTOR_UNTER][0], kurve[C.FAKTOR_UEBER][0],
                                   kurve[C.FAKTOR_UEBER][1], w_wahl)
    getattr(st, art)(text)
    st.markdown(T.formel_mit_zahlen(w_wahl, start))

# --- Reiter 3 ---------------------------------------------------------------------------------------------------------------------------------
with tab3:
    st.subheader("Bleibt er für immer, oder kommt er wieder los?")
    dauer = st.radio("Bonus", list(C.BONI), format_func=C.BONUS_NAMEN.get, key="dauer", horizontal=True)
    fall = C.DAUER_FALL[dauer]
    st.caption(f"{C.DAUER_NAMEN[fall]}. Vorgerechnet: Mittel über 30 Läufe je Laufdauer.")
    st.plotly_chart(P.verlaufsbild({b: V.dauer_dezile(fall, b) for b in C.BUDGETS}), width="stretch", key="bild_verlauf",
                    config={"displayModeBar": False})
    art, text = A.verdict_dauer([(b, V.dauer_ende(fall, b)["mittel"]) for b in C.BUDGETS])
    getattr(st, art)(text)
    st.markdown("**Alle gemessenen Fälle** (Anteil am Flackerfeld in den letzten 10 %, Mittel über 30 Läufe):")
    st.markdown(T.dauer_tabelle())
    st.markdown("**Warum manche loskommen:** der Bonus eines Feldes nach n Versuchen (ohne β), in einer Welt ohne Zufall und in der Flackerwelt "
                "mit W = 50. Nur beim Vorhersagefehler bleibt unter Flackern ein Rest, der nicht verschwindet.")
    st.markdown(T.bonus_tabelle())

sync_query_params({"bonus": bonus, "beta": stufe, "seed": seed, "w": int(w_wahl), "start": start, "dauer": dauer})

st.markdown("---")

with st.expander("🔬 Fachteil: Boni, Herleitung der Schwelle, Vergleichsläufe, Literatur"):
    st.markdown(T.fachteil_boni())
    st.markdown(T.fachteil_schwelle())
    st.markdown(T.fachteil_vergleich())
    st.markdown(T.fachteil_nebenbefunde())
    st.markdown(T.LITERATUR)

with st.expander("🚧 Wo die Annahmen enden"):
    st.markdown(T.grenzen())

with st.expander("📐 Mathematische Formulierung"):
    # erklaerseite:lesehilfe:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/neugier-flackerlicht-erklaert.json, nicht von Hand ändern)
    st.markdown(
        r"""
**Lesehilfe.** Gegeben ist ein Lager aus Feldern mit einer flackernden Lampe. Gesucht ist, ab welcher Bonusstärke der Lerner vor der Lampe sitzen bleibt, und ob er wieder loskommt.

| Symbol | Bedeutung |
|---|---|
| $s, a$ | Zustand (mit der Anzeige) und Richtung |
| $W$ | Zahl der gleich wahrscheinlichen Anzeigen der Lampe |
| $\beta$ | Stärke des Bonus |
| $\hat p$ | geschätzte Wahrscheinlichkeit des Nachfolgers |
| $V^*$ | Wert besten Verhaltens vom Lampenfeld aus |

[Schritt für Schritt erklärt, mit Herleitung und Literatur](https://sebastianhanisch.net/neugier-flackerlicht-erklaert.html#fachleute)
        """
    )
    # erklaerseite:lesehilfe:end
    st.markdown(T.MATHE)

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zur Reihe: [Erkunden bei seltener Belohnung](https://sebastianhanisch.net/konzepte-erkunden.html)."
)
