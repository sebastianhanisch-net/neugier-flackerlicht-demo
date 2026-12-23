"""Das Lager mit der Flackerlampe: dünne Hülle um den Kern (`ek_welt.lager`), dazu Kartenpositionen und exakte Werte.

Drei Räume zu 5 x 5 in Reihe, je eine Tür (Zeile je Zufalls-Seed), Start links unten, Ziel rechts oben. Auf einem Feld der oberen Zeile des ersten
Raums zeigt die Aktion "oben" (Wandstoß) eine von W zufälligen Anzeigen; die Anzeige ist Teil des Zustands, jede andere Aktion löscht sie.
Die Kartenpositionen werden aus den Übergängen der Welt selbst abgeleitet (Breitensuche), nicht aus einer zweiten Kopie der Bauvorschrift."""

from dataclasses import dataclass

from ek_welt import ZUEGE, lager, politik_iteration

RAEUME = 3
RAUM = 5
BREITE = RAEUME * RAUM + (RAEUME - 1)
HOEHE = RAUM


def welt(seed, werte=50, flackern=True):
    """Die Welt eines Zufalls-Seeds; `werte` ist die Zahl W der Anzeigen, `flackern=False` das Lager ohne Lampe."""
    return lager(RAEUME, seed, p=0.0, schluessel=False, flackern=flackern, werte=werte)


@dataclass
class Karte:
    positionen: list        # Zustandsnummer -> (x, y); Flackerzustände haben die Position der Lampe
    frei: set               # begehbare Felder
    waende: set             # nicht begehbare Felder
    start: tuple
    ziel: tuple
    lampe: tuple | None


def karte(w):
    """Positionen aller Zustände: vom Start aus den Übergängen folgen; die Richtung der Aktion gibt den Nachbarn an."""
    start = (0, HOEHE - 1)
    pos = {w.start: start}
    offen = [w.start]
    ziel = None
    while offen:
        s = offen.pop()
        x, y = pos[s]
        for a, (dx, dy) in enumerate(ZUEGE):
            s2 = w.nxt[s][a]
            if w.rew[s][a] > 0:
                ziel = (x + dx, y + dy)
                continue
            if s2 < 0 or s2 == s or w.ist_flacker[s2] and w.ist_flacker[s]:
                continue
            if s2 not in pos:
                pos[s2] = (x + dx, y + dy)
                offen.append(s2)
    lampe = None
    if w.flacker:
        lampe = pos[w.ist_flacker.index(True)]
        for f in w.flacker:
            pos[f] = lampe
    positionen = [pos[s] for s in range(w.S)]
    frei = set(positionen) | {ziel}
    waende = {(x, y) for x in range(BREITE) for y in range(HOEHE)} - frei
    return Karte(positionen, frei, waende, start, ziel, lampe)


def werte_exakt(seed):
    """V* (wahres Modell, Politikiteration) an der Lampe und am Start; hängt nicht an der Zahl der Anzeigen."""
    w = welt(seed, werte=50)
    P, R = w.PR()
    V, _, _ = politik_iteration(P, R)
    return float(V[w.ist_flacker.index(True)]), float(V[w.start])
