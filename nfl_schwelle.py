"""Die Schwelle: ab welcher Bonusstärke lohnt sich das Flackerlicht mehr als der Weg?

Wer für Überraschung beta * ln W bekommt, sammelt an der Lampe dauerhaft den Wert beta * ln W / (1 - gamma). Das übertrifft die beste
Alternative, die der Lerner sieht, sobald beta > (1 - gamma) * min(Startwert, V*(Lampe)) / ln W. Die Alternative ist höchstens so viel
wert wie V* an der Lampe und höchstens so viel wie der Startwert (mit dem der Lerner sie zu Anfang bewertet)."""

import math

from ek_welt import GAMMA


def beta_stern(v_lampe, werte, startwert=None):
    """Schwelle beta*; `startwert=None` heißt: der Startwert liegt nicht unter V* (optimistischer Start)."""
    g = v_lampe if startwert is None else min(startwert, v_lampe)
    return (1.0 - GAMMA) * g / math.log(werte)


def startwert_optimistisch(bonus, beta, zustaende):
    """Startwert: beta*ln S/(1-gamma) (Vorhersagefehler, Lernfortschritt), beim Zählbonus beta/(1-gamma). beta*ln S ist der Vorhersagefehler
    eines noch nie probierten Paars, nicht der größtmögliche (ein neuer Nachfolger nach n Versuchen gibt ln(n + S))."""
    groesste = beta * (math.log(zustaende) if bonus != "zahl" else 1.0)
    return groesste / (1.0 - GAMMA)
