"""Fiktives Rechenbeispiel für Konstanz mit zwei Sucharten. Keine API-Abfragen.
OpenAI ChatGPT (Codex), 07.12.2026. Auftrag: «ein besseres Layout der Website und mehr auf die Theorie des Kurses eingehen».
"""

from datetime import datetime

from .planung import BERLIN, Snapshot, Station

ORIGIN = (47.6631, 9.1726)
DEST = (47.7598, 8.8405)
# ID, Stationsname, Koordinaten, E10, E5, Diesel, Luftlinie im Ort/Korridor (km),
# sowie jeweils (Hinfahrt-km, abzurechnende km, Fahrminuten) in den beiden Sucharten.
ROWS = [
    ("par", "Paradies", (47.6617, 9.1650), 2.069, 2.129, 1.999, 0.6, 0.7, (0.6, 1.2, 3), (0.6, 1.1, 3)),
    ("see", "Seerhein", (47.6718, 9.1588), 2.039, 2.099, 1.969, 1.5, 0.2, (2.1, 4.6, 7), (2.1, 0.6, 7)),
    (
        "wol",
        "Wollmatingen",
        (47.6868, 9.1339),
        2.019,
        2.079,
        1.949,
        3.9,
        1.5,
        (5.7, 11.8, 15),
        (5.7, 4.1, 15),
    ),
    (
        "pet",
        "Petershausen",
        (47.6778, 9.1779),
        2.059,
        2.119,
        1.989,
        1.8,
        1.8,
        (2.9, 5.8, 9),
        (2.9, 4.7, 9),
    ),
    (
        "rad",
        "Radolfzell",
        (47.7421, 8.9725),
        2.009,
        2.069,
        1.939,
        17.4,
        1.0,
        (24, 48, 31),
        (24, 2.6, 31),
    ),
    (
        "sin",
        "Singen Süd",
        (47.7495, 8.8715),
        2.029,
        2.089,
        1.959,
        24.5,
        1.2,
        (33, 66, 46),
        (34, 3.8, 46),
    ),
]
LINE = [
    ORIGIN,
    (47.6740, 9.166),
    (47.6802, 9.1507),
    (47.7005, 9.12),
    (47.7419, 9.0602),
    (47.755, 8.979),
    (47.761, 8.919),
    DEST,
]


def demo_snapshot(fuel, planned=False, radius=5):
    """Filtere fiktive Stationen wie bei einer Radius-/Korridorsuche."""
    price_col = {"e10": 3, "e5": 4, "diesel": 5}[fuel]
    stops = []
    for row in ROWS:
        if row[7 if planned else 6] > radius:
            continue
        outward, billed, eta = row[9 if planned else 8]
        stops.append(
            Station(row[0], row[1], "Beispielstation", row[2], row[price_col], outward, billed, eta)
        )
    return Snapshot(
        stops,
        datetime(2026, 11, 18, 14, 0, tzinfo=BERLIN),
        ORIGIN,
        DEST if planned else None,
        "Konstanz",
        "Singen" if planned else "",
        LINE if planned else [],
        [],
        True,
    )
