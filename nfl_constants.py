"""Feste Werte der Demo: Titel, Regler, Schnellstart, Messaufbau und Farben."""

APP_TITLE = "Neugier und das Flackerlicht: wann ein Bonus hängen bleibt"
KURZ_TITEL = "Neugier und das Flackerlicht"

BONI = ("fehler", "zahl", "fortschritt")
BONUS_NAMEN = {"fehler": "Vorhersagefehler", "zahl": "Zählbonus", "fortschritt": "Lernfortschritt"}
BONUS_KURZ = {
    "fehler": "Bonus für Überraschung: je unwahrscheinlicher der Nachfolger nach dem bisher Gesehenen war, desto mehr.",
    "zahl": "Bonus für Seltenes: beta geteilt durch die Wurzel der Zahl der bisherigen Versuche.",
    "fortschritt": "Bonus für Gelerntes: wie sehr diese Beobachtung die Vorhersage verbessert hat.",
}

# Stufen der Bonusstärke beta in Reiter 1. "u" und "o" heißen: knapp unter bzw. knapp über der Schwelle dieses Lagers.
BETA_STUFEN = ("0.001", "0.003", "0.005", "0.008", "0.01", "0.012", "0.015", "0.02", "0.05", "0.1", "0.3", "u", "o")
FAKTOR_UNTER, FAKTOR_UEBER = 0.85, 1.15
BETA_RELATIV = {"u": FAKTOR_UNTER, "o": FAKTOR_UEBER}

WERTE_LIVE = 50                       # Zahl der Anzeigen W in Reiter 1 und 3
W_STUFEN = (2, 5, 10, 20, 50, 100, 200)
STARTS = ("opt", "2", "10")           # Regler "Startwert" in Reiter 2
START_NAMEN = {"opt": "optimistisch", "2": "2", "10": "10"}
SEED_MAX = 999_999
DEFAULT_SEED = 3000
BUDGET = 100_000
SITZT_AB = 0.5                        # Anteil am Flackerfeld in den letzten 10 %, ab dem ein Lauf "sitzt"
FREI_UNTER = 0.1

# Fall je Bonus in Reiter 3 (Name in daten/nfl_dauer.csv)
DAUER_FALL = {"fehler": "fehler_002", "zahl": "zahl_03", "fortschritt": "fortschritt_005"}
DAUER_NAMEN = {
    "fehler_002": "Vorhersagefehler, β = 0,02 (W = 50)",
    "fehler_knapp": "Vorhersagefehler, β = 1,15 × Schwelle (W = 50)",
    "fehler_w200_05": "Vorhersagefehler, β = 0,5 × Schwelle (W = 200)",
    "zahl_03": "Zählbonus, β = 0,3 (W = 50)",
    "zahl_1": "Zählbonus, β = 1 (W = 50)",
    "zahl_w200_5": "Zählbonus, β = 5 × Schwelle (W = 200)",
    "fortschritt_005": "Lernfortschritt, β = 0,05 (W = 50)",
    "fortschritt_1": "Lernfortschritt, β = 1 (W = 50)",
    "fortschritt_w200_5": "Lernfortschritt, β = 5 × Schwelle (W = 200)",
}

DEFAULT_BONUS = "fehler"
DEFAULT_BETA = "0.02"
PRESETS = {
    "Die Falle: Vorhersagefehler": {"bonus": "fehler", "beta": "0.02", "seed": DEFAULT_SEED},
    "Knapp unter der Schwelle": {"bonus": "fehler", "beta": "u", "seed": DEFAULT_SEED},
    "Knapp über der Schwelle": {"bonus": "fehler", "beta": "o", "seed": DEFAULT_SEED},
    "Zählbonus gleicher Stärke": {"bonus": "zahl", "beta": "0.02", "seed": DEFAULT_SEED},
    "Lernfortschritt gleicher Stärke": {"bonus": "fortschritt", "beta": "0.02", "seed": DEFAULT_SEED},
}
PRESET_HELP = {
    "Die Falle: Vorhersagefehler": "β = 0,02, das 1,8-Fache der Schwelle dieses Lagers: der Lernende bleibt vor der Lampe.",
    "Knapp unter der Schwelle": "β = 0,85 × Schwelle: er bleibt nicht hängen.",
    "Knapp über der Schwelle": "β = 1,15 × Schwelle: er bleibt hängen.",
    "Zählbonus gleicher Stärke": "Gleiche Zahl β = 0,02 beim Zählbonus (dieselbe Zahl bedeutet dort etwas anderes): er bleibt nicht hängen.",
    "Lernfortschritt gleicher Stärke": "Gleiche Zahl β = 0,02 beim Lernfortschritt: er bleibt nicht hängen.",
}

FARBE_LAMPE = "#D55E00"
FARBE_ZIEL = "#009E73"
FARBE_START = "#0072B2"
FARBE_HAUPT = "#0072B2"
FARBE_BLASS = "rgba(130,130,130,0.45)"
FARBEN_BUDGET = {30_000: "#CC79A7", 100_000: "#E69F00", 300_000: "#009E73", 1_000_000: "#0072B2"}
BUDGETS = (30_000, 100_000, 300_000, 1_000_000)
