"""Plotly-Bilder: Lagerkarte mit Besuchsdichte, Sprungkurve, Verlauf über die Zeit. Alle Achsen fest (kein Ziehen oder Zoomen)."""

import math

import plotly.graph_objects as go

import nfl_auswertung as A
import nfl_constants as C
import nfl_welt as W


def besuchsdichte(karte, besuche):
    """Anteil je Feld: {(x, y): Anteil}, aus {Zustand: Besuche}; Anzeigezustände zählen zum Feld der Lampe."""
    gesamt = sum(besuche.values())
    out = {f: 0.0 for f in karte.frei}
    for s, n in besuche.items():
        out[karte.positionen[s]] += n / gesamt
    return out


def lagerkarte(karte, besuche):
    """Besuchsdichte in den letzten 10 % des Laufs; Wurzel-Skala, damit seltene Felder sichtbar bleiben."""
    dichte = besuchsdichte(karte, besuche)
    z, text, hover = [], [], []
    for y in range(W.HOEHE):
        zz, tt, hh = [], [], []
        for x in range(W.BREITE):
            if (x, y) in karte.waende:
                zz.append(None)
                tt.append("")
                hh.append("Wand")
                continue
            a = dichte.get((x, y), 0.0)
            zz.append(math.sqrt(a))
            tt.append(A.prozent(a) if a >= 0.1 else "")
            hh.append(f"Feld ({x + 1}, {y + 1}): {A.prozent(a, 1)} der letzten 10 % der Schritte")
        z.append(zz)
        text.append(tt)
        hover.append(hh)
    fig = go.Figure(go.Heatmap(z=z, x=list(range(W.BREITE)), y=list(range(W.HOEHE)), text=text, texttemplate="%{text}", customdata=hover,
                               hovertemplate="%{customdata}<extra></extra>", colorscale="Blues", zmin=0.0, zmax=1.0, showscale=False,
                               xgap=1, ygap=1))
    for x, y in sorted(karte.waende):
        fig.add_shape(type="rect", x0=x - 0.5, x1=x + 0.5, y0=y - 0.5, y1=y + 0.5, fillcolor="rgb(90,90,90)", line={"width": 0})
    marken = [(karte.lampe, "Lampe", C.FARBE_LAMPE, "star"), (karte.start, "Start", C.FARBE_START, "circle"),
              (karte.ziel, "Ziel", C.FARBE_ZIEL, "square")]
    for punkt, name, farbe, symbol in marken:
        if punkt is None:
            continue
        fig.add_trace(go.Scatter(x=[punkt[0]], y=[punkt[1]], mode="markers", name=name,
                                 marker={"symbol": symbol, "size": 16, "color": farbe, "line": {"width": 2, "color": "white"}},
                                 hovertemplate=f"{name}<extra></extra>"))
    fig.update_xaxes(range=[-0.5, W.BREITE - 0.5], showticklabels=False, showgrid=False, zeroline=False, fixedrange=True, constrain="domain")
    fig.update_yaxes(range=[W.HOEHE - 0.5, -0.5], showticklabels=False, showgrid=False, zeroline=False, fixedrange=True, scaleanchor="x")
    fig.update_layout(height=300, margin={"l": 0, "r": 0, "t": 10, "b": 0}, legend={"orientation": "h", "y": -0.05},
                      plot_bgcolor="rgba(0,0,0,0)", separators=", ")
    return fig


def sprungbild(kurven, gewaehlt):
    """kurven: {W: [(f, sitzt, n)]}; das gewählte W ist hervorgehoben. Senkrechte Linie bei f = 1 (die Formel)."""
    fig = go.Figure()
    andere_gezeigt = False
    for w, kurve in kurven.items():
        if w == gewaehlt:
            continue
        fig.add_trace(go.Scatter(x=[f for f, _, _ in kurve], y=[100.0 * s / n for _, s, n in kurve], mode="lines",
                                 line={"color": C.FARBE_BLASS, "width": 1.5}, name="andere W", legendgroup="andere",
                                 showlegend=not andere_gezeigt, hovertemplate=f"W = {w}: %{{y:.0f}} % bei %{{x:.2f}} × Schwelle<extra></extra>"))
        andere_gezeigt = True
    kurve = kurven[gewaehlt]
    fig.add_trace(go.Scatter(x=[f for f, _, _ in kurve], y=[100.0 * s / n for _, s, n in kurve], mode="lines+markers",
                             line={"color": C.FARBE_HAUPT, "width": 3}, name=f"W = {gewaehlt}",
                             customdata=[[s, n] for _, s, n in kurve],
                             hovertemplate="%{customdata[0]} von %{customdata[1]} Läufen sitzen bei %{x:.2f} × Schwelle<extra></extra>"))
    fig.add_vline(x=1.0, line={"color": C.FARBE_LAMPE, "width": 2, "dash": "dash"}, annotation_text="Formel", annotation_position="top")
    fig.update_xaxes(title_text="Bonusstärke β geteilt durch die Schwelle β*", fixedrange=True, range=[0.4, 3.1])
    fig.update_yaxes(title_text="Läufe, die an der Lampe sitzen (%)", fixedrange=True, range=[-4, 108])
    fig.update_layout(height=380, margin={"l": 10, "r": 10, "t": 30, "b": 10}, legend={"orientation": "h", "y": -0.25}, separators=", ")
    return fig


def verlaufsbild(dezile_je_budget):
    """dezile_je_budget: {Budget: [10 Anteile]}; Punkt i liegt am Ende des i-ten Zehntels."""
    fig = go.Figure()
    for budget, dezile in dezile_je_budget.items():
        x = [(i + 1) * budget // 10 for i in range(10)]
        fig.add_trace(go.Scatter(x=x, y=[100.0 * d for d in dezile], mode="lines+markers", name=f"Lauf über {A.tausend(budget)} Schritte",
                                 line={"color": C.FARBEN_BUDGET[budget], "width": 2},
                                 hovertemplate="%{y:.1f} % am Flackerfeld<br>um Schritt %{x:,}<extra></extra>"))
    fig.update_xaxes(title_text="Schritt (Ende des Zehntels, logarithmisch)", type="log", fixedrange=True,
                     tickvals=[3000, 10_000, 30_000, 100_000, 300_000, 1_000_000],
                     ticktext=["3 000", "10 000", "30 000", "100 000", "300 000", "1 Mio"])
    fig.update_yaxes(title_text="Schritte am Flackerfeld (%)", fixedrange=True, range=[-4, 104])
    fig.update_layout(height=380, margin={"l": 10, "r": 10, "t": 10, "b": 10}, legend={"orientation": "h", "y": -0.25}, separators=", ")
    return fig
