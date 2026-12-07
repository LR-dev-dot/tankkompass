"""Regressionstests für Rangwechsel, Reichweite, Zeitgrenzen und den übergebenen Modell-Export.
OpenAI ChatGPT (Codex), 07.12.2026. Auftrag: «ich möchte dies verbessern».
"""

import unittest
from datetime import datetime

import joblib
from tankkompass import MODELS
from tankkompass.demo import demo_snapshot
from tankkompass.planung import (
    BERLIN,
    Car,
    compare,
    forecast,
    horizon_time,
    time_comparison,
)


class PlanTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models = joblib.load(MODELS / "THE_MODEL.joblib")
        cls.snapshot = demo_snapshot("e10")

    def test_rank_changes_with_volume(self):
        for level, winner, expected in [(30, "Seerhein", 72.021558), (80, "Paradies", 20.863796)]:
            with self.subTest(level=level):
                offers, lost = compare(self.snapshot, Car(7, 50, level), "e10", self.models)
                self.assertEqual(lost, 0)
                self.assertEqual(offers[0].station.name, winner)
                self.assertAlmostEqual(offers[0].total, expected)

    def test_one_way_reachability_and_empty_full(self):
        # 1 km Reichweite reicht für 0,6 km Hinfahrt, obwohl der Rundweg 1,2 km beträgt.
        offers, lost = compare(self.snapshot, Car(10, 10, 1), "e10", self.models)
        self.assertEqual(([o.station.name for o in offers], lost), (["Paradies"], 3))
        self.assertEqual(compare(self.snapshot, Car(7, 50, 0), "e10", self.models), ([], 4))
        self.assertEqual(compare(self.snapshot, Car(7, 50, 100), "e10", self.models), ([], 0))

    def test_route_prices_only_extra_distance(self):
        snapshot = demo_snapshot("e10", planned=True)
        offers, _ = compare(snapshot, Car(7, 50, 30), "e10", self.models)
        rad = next(o for o in offers if o.station.name == "Radolfzell")
        self.assertAlmostEqual(rad.travel, 2.6 * 7 / 100 * 2.009)
        self.assertGreater(rad.station.outward, rad.station.charge_km)

    def test_horizon_limits_and_local_time(self):
        self.assertEqual(len(self.models), 288)
        now = self.snapshot.when
        for minutes, applied in [(44.9, None), (45, 45), (68, 60), (1440, 1440), (1440.1, None)]:
            self.assertEqual(forecast(self.models, "e10", 2.039, minutes, now)[1], applied)
        self.assertEqual(forecast(self.models, "diesel", 1.96, 60, now.replace(hour=5)), (1.96, None))
        # Die Uhr springt im Oktober zurück, der Horizont bleibt eine verstrichene Stunde.
        start = datetime(2026, 10, 25, 2, 30, tzinfo=BERLIN, fold=0)
        later = horizon_time(start, 60)
        self.assertEqual((later.hour, later.minute, later.fold), (2, 30, 1))

    def test_same_station_wait_rule(self):
        station = self.snapshot.stations[1]
        self.assertTrue(
            time_comparison(station, Car(7, 50, 30), "e10", self.models, self.snapshot.when, 120)[
                "warten"
            ]
        )
        self.assertFalse(
            time_comparison(station, Car(7, 50, 20), "e10", self.models, self.snapshot.when, 120)[
                "warten"
            ]
        )
        self.assertIsNone(
            time_comparison(station, Car(7, 50, 30), "e10", self.models, self.snapshot.when, 5)
        )
