"""Fahrzeugkatalog aus den beiden NRCan-Dateien und optionale eigene Profile.
OpenAI ChatGPT (Codex), 07.12.2026. Auftrag: «Mehr Dokumentation, ein besseres Layout der Website und mehr auf die Theorie des Kurses eingehen».
"""

import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd
from projektpfade import PROJEKTORDNER

FILES = ("my1995-2014-fuel-consumption-ratings-5-cycle.csv", "my2015-2024-fuel-consumption-ratings.csv")
COLS = {
    "Model year": "jahr",
    "Make": "marke",
    "Model": "modell",
    "Vehicle class": "klasse",
    "Engine size (L)": "hubraum",
    "Cylinders": "zylinder",
    "Transmission": "getriebe",
    "Fuel type": "sorte",
    "Combined (L/100 km)": "verbrauch",
}
FUELS = {"e10": "Super E10", "e5": "Super E5", "diesel": "Diesel"}
GRADES = {"X": "Benzin (Regular)", "Z": "Benzin (Premium)", "D": "Diesel"}


def read_ratings(data_dir=PROJEKTORDNER):
    """Überführe die kompatiblen Originalspalten in eine Tabelle mit eindeutigen Varianten."""
    rows = pd.concat([pd.read_csv(data_dir / fn, usecols=list(COLS)) for fn in FILES], ignore_index=True)
    rows = rows.rename(columns=COLS)[list(COLS.values())]
    return (
        rows[rows.sorte.isin(GRADES) & rows.verbrauch.gt(0)]
        .dropna()
        .drop_duplicates()
        .reset_index(drop=True)
    )


def build_catalog(data_dir=PROJEKTORDNER):
    """Erzeuge die lokale Katalogdatei aus den CSVs und tausche sie nach dem Aufbau aus."""
    from tempfile import NamedTemporaryFile

    with NamedTemporaryFile(dir=data_dir, suffix=".sqlite", delete=False) as tmp:
        tmp_path = Path(tmp.name)
    try:
        with closing(sqlite3.connect(tmp_path)) as db:
            read_ratings(data_dir).to_sql("fahrzeug", db, index=False, if_exists="replace")
            db.execute("CREATE INDEX idx_modell ON fahrzeug(marke, modell, jahr)")
            db.commit()
        tmp_path.replace(data_dir / "fahrzeuge.sqlite")
    finally:
        tmp_path.unlink(missing_ok=True)


def catalog(sql, params=()):
    """Lese den mitgelieferten Katalog über eine kurzlebige, schreibgeschützte Verbindung."""
    uri = (PROJEKTORDNER / "fahrzeuge.sqlite").as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as db:
        return pd.read_sql_query(sql, db, params=params)


def profiles(save=None, path=None):
    """Eigene Profile dieser Installation. Parameterbindung schützt auch Namen mit Apostroph."""
    path = path or PROJEKTORDNER / "data" / "eigene_profile.sqlite"
    if save is None and not path.is_file():
        return []
    if save is not None:
        path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path, timeout=10)) as db, db:
        db.execute("""CREATE TABLE IF NOT EXISTS profil
                      (name TEXT PRIMARY KEY, verbrauch REAL NOT NULL, tank REAL NOT NULL, fuel TEXT NOT NULL)""")
        if save is not None:
            name, rate, capacity, fuel = save
            if not name.strip() or not 0 < rate <= 60 or not 0 < capacity <= 200 or fuel not in FUELS:
                raise ValueError("Bitte Bezeichnung, Verbrauch, Tankgrösse und Sorte prüfen.")
            db.execute("INSERT INTO profil VALUES (?, ?, ?, ?)", (name.strip(), rate, capacity, fuel))
        return db.execute(
            "SELECT name, verbrauch, tank, fuel FROM profil ORDER BY name COLLATE NOCASE"
        ).fetchall()


if __name__ == "__main__":
    build_catalog()
