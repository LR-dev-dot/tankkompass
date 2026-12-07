"""Vergleich einer Tankfahrt in Euro; Wege, Preise und Prognosen bleiben nachvollziehbar.
OpenAI ChatGPT (Codex), 07.12.2026. Auftrag: «Mehr Dokumentation, ein besseres Layout der Website und mehr auf die Theorie des Kurses eingehen».
"""

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from math import isfinite
from zoneinfo import ZoneInfo

BERLIN = ZoneInfo("Europe/Berlin")
HORIZONS = (45, 60, 120, 180, 240, 360, 720, 1440)
Point = tuple[float, float]  # Breitengrad, Längengrad innerhalb der Anwendung


@dataclass(frozen=True)
class Station:
    uid: str
    name: str
    address: str
    point: Point
    price: float
    outward: float  # km bis zur Säule; entscheidend für die Reichweite
    charge_km: float  # Hin- und Rückfahrt oder Mehrkilometer gegenüber der Direktverbindung
    eta: float  # Minuten vom Start bis zur Säule


@dataclass
class Snapshot:
    stations: list[Station]
    when: datetime
    start: Point
    end: Point | None
    start_name: str
    end_name: str
    line: list[Point]
    notes: list[str]
    demo: bool


@dataclass(frozen=True)
class Car:
    rate: float  # l/100 km
    capacity: float  # Liter
    level: float  # Prozent, 0 bis 100

    def __post_init__(self):
        if not (0 < self.rate <= 60 and 0 < self.capacity <= 200 and 0 <= self.level <= 100):
            raise ValueError("Fahrzeugwerte ausserhalb des zulässigen Bereichs.")

    @property
    def litres(self):
        return self.capacity * (1 - self.level / 100)

    @property
    def range_km(self):
        return self.capacity * self.level / self.rate  # Prozent und l/100 km kürzen sich


@dataclass(frozen=True)
class Offer:
    station: Station
    priced_at: float
    model_min: int | None
    purchase: float
    travel: float

    @property
    def total(self):
        return self.purchase + self.travel


def forecast(models, fuel, price, minutes, observed):
    """Liefere Preis und verwendeten Horizont; ausserhalb des Einsatzbereichs gilt der Ausgangspreis."""
    local = observed.astimezone(BERLIN)
    minute = local.hour * 60 + local.minute
    # Das Gruppennotebook zog Startzeiten von 07:00 bis einschliesslich 18:30.
    if not (420 <= minute <= 1110 and 45 <= minutes <= 1440):
        return price, None
    horizon = int(minutes // 15) * 15
    tree = models.get((fuel, horizon))
    if tree is None:
        return price, None
    estimate = price + float(tree.predict([[minute, price]])[0])
    return (estimate, horizon) if isfinite(estimate) and estimate > 0 else (price, None)


def compare(snapshot, car, fuel, models, use_arrival=True):
    """Prüfe die Hinfahrt auf Reichweite. Runde Eurobeträge erst bei der Darstellung."""
    offers, unreachable = [], 0
    if car.litres <= 0:
        return offers, unreachable
    for stn in snapshot.stations:
        if stn.outward > car.range_km + 1e-9:
            unreachable += 1
            continue
        price, horizon = (
            forecast(models, fuel, stn.price, stn.eta, snapshot.when)
            if use_arrival
            else (stn.price, None)
        )
        offers.append(
            Offer(stn, price, horizon, car.litres * price, stn.charge_km * car.rate / 100 * price)
        )
    return sorted(offers, key=lambda o: (o.total, o.station.charge_km, o.station.uid)), unreachable


def horizon_time(observed, minutes):
    """Addiere reale Fahr-/Warteminuten auf der UTC-Zeitachse, auch bei Zeitumstellungen."""
    return (observed.astimezone(UTC) + timedelta(minutes=minutes)).astimezone(BERLIN)


def time_comparison(stn, car, fuel, models, observed, horizon):
    """Vergleiche dieselbe Station bei sofortiger Abfahrt und bei späterer Ankunft."""
    immediate, _ = forecast(models, fuel, stn.price, stn.eta, observed)
    later, applied = forecast(models, fuel, stn.price, horizon, observed)
    if applied is None or horizon <= stn.eta:
        return None
    saving = (immediate - later) * (car.litres + stn.charge_km * car.rate / 100)
    return {"preis": later, "ersparnis": saving, "warten": car.level >= 25 and saving >= 1}
