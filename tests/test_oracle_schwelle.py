"""Unabhängige Rechenwege: V* aus Weglängen (eigene Breitensuche) gegen die Politikiteration, die Schwelle gegen eine eigene Wertiteration,
Boni und Q-Werte aus der mitgeschriebenen Spur neu berechnet."""

import math
from collections import deque

import pytest

import nfl_lerner as L
import nfl_schwelle as S
import nfl_welt as W
from ek_welt import GAMMA

SCHRITTE = ((0, -1), (0, 1), (-1, 0), (1, 0))


def _wege(karte, von):
    """Schrittzahl bis zum Zielfeld auf der Karte, eigene Breitensuche über die freien Felder."""
    offen, weite = deque([von]), {von: 0}
    while offen:
        x, y = offen.popleft()
        for dx, dy in SCHRITTE:
            z = (x + dx, y + dy)
            if z == karte.ziel:
                return weite[(x, y)] + 1
            if 0 <= z[0] < W.BREITE and 0 <= z[1] < W.HOEHE and z not in karte.waende and z not in weite:
                weite[z] = weite[(x, y)] + 1
                offen.append(z)
    raise AssertionError("Ziel nicht erreichbar")


@pytest.mark.parametrize("seed", list(range(3000, 3012)) + [0, 999999])
def test_vstern_aus_weglaengen(seed):
    w = W.welt(seed)
    karte = W.karte(w)
    d = _wege(karte, karte.start)
    v_start = GAMMA ** (d - 1) / (1 - GAMMA ** d)           # alle d Schritte wieder eine Belohnung 1
    d_lampe = _wege(karte, karte.lampe)
    v_lampe = GAMMA ** (d_lampe - 1) + GAMMA ** d_lampe * v_start
    soll_lampe, soll_start = W.werte_exakt(seed)
    assert soll_start == pytest.approx(v_start, abs=1e-8)
    assert soll_lampe == pytest.approx(v_lampe, abs=1e-8)


@pytest.mark.parametrize("seed", [3000, 3001, 3017])
def test_karte_passt_zur_bauvorschrift(seed):
    w = W.welt(seed)
    karte = W.karte(w)
    assert karte.ziel == (W.BREITE - 1, 0) and karte.start == (0, W.HOEHE - 1)
    for wand in (5, 11):                                    # zwei Wandspalten mit je genau einer Tür
        assert sum((wand, y) not in karte.waende for y in range(W.HOEHE)) == 1
    assert karte.lampe[1] == 0 and karte.lampe[0] < W.RAUM   # obere Zeile von Raum 1
    assert len(karte.frei) == 3 * 25 + 2                    # drei Räume, zwei Türen
    assert w.S == len(karte.frei) - 1 + 50                  # alle freien Felder außer dem Ziel, plus 50 Anzeigen


def _schleife(beta, werte, g):
    """Spielzeugwelt: am Lampenfeld 'flackern' (Überraschung ln W je Schritt, führt zu einer von W Anzeigen mit denselben Aktionen) oder
    'gehen' (Ertrag g, Ende). Wertiteration mit dem Bonus als Belohnung; gibt die beste Aktion zurück."""
    v = 0.0
    for _ in range(20_000):
        flackern = beta * math.log(werte) + GAMMA * v
        v_neu = max(flackern, g)
        if abs(v_neu - v) < 1e-13:
            break
        v = v_neu
    return "flackern" if beta * math.log(werte) + GAMMA * v > g else "gehen"


@pytest.mark.parametrize("werte", [2, 10, 50, 200])
@pytest.mark.parametrize("g", [1.0, 4.36])
def test_schwelle_in_der_spielzeugwelt(werte, g):
    b = S.beta_stern(g, werte)
    assert _schleife(0.99 * b, werte, g) == "gehen"
    assert _schleife(1.01 * b, werte, g) == "flackern"


@pytest.mark.parametrize("bonus", ["fehler", "fortschritt", "zahl"])
def test_boni_aus_der_spur_neu_berechnet(bonus):
    w = W.welt(3002)
    spur, beta, kappa = [], 0.05, 1.0
    L.lauf(3002, bonus, beta, budget=4000, verlauf=spur)
    nach, zahl = {}, {}
    for _, s, a, s2, r, _ in spur:
        n = zahl.get((s, a), 0)
        c = nach.get((s, a, s2), 0)
        fehler = -math.log((c + kappa) / (n + kappa * w.S))
        fortschritt = fehler + math.log((c + 1 + kappa) / (n + 1 + kappa * w.S))
        rest = {"zahl": beta / math.sqrt(n + 1), "fehler": beta * fehler, "fortschritt": beta * fortschritt}[bonus]
        ausgeloest = r - rest
        assert ausgeloest == pytest.approx(0.0, abs=1e-12) or ausgeloest == pytest.approx(1.0, abs=1e-12)
        zahl[(s, a)] = n + 1
        nach[(s, a, s2)] = c + 1


def test_q_werte_aus_der_spur_neu_berechnet():
    w = W.welt(3003)
    spur, beta = [], 0.02
    L.lauf(3003, "fehler", beta, budget=4000, verlauf=spur)
    start = L.startwert("fehler", beta, w.S)
    q = [[start] * w.A for _ in range(w.S)]
    for _, s, a, s2, r, neu in spur:
        q[s][a] = r + GAMMA * max(q[s2])                    # Lernrate 1
        assert q[s][a] == pytest.approx(neu, abs=1e-9)


def test_flackerzustaende_haben_dieselben_uebergaenge_wie_das_lampenfeld():
    w = W.welt(3004, werte=10)
    f0 = w.ist_flacker.index(True)
    assert sum(w.ist_flacker) == 11 and len(w.flacker) == 10
    for f in w.flacker:
        assert w.nxt[f] == w.nxt[f0] and w.rew[f] == w.rew[f0] and w.nxt[f][0] == -1
