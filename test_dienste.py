"""API-Vertrag mit kleinen lokalen Antworten und beiden Fahrtrichtungen.
OpenAI ChatGPT (Codex), 07.12.2026. Auftrag: «ich möchte dies verbessern».
"""

import unittest
from unittest.mock import Mock, patch

from tankkompass.dienste import (
    DIRECTIONS,
    GEO,
    MATRIX,
    TANK,
    ServiceError,
    centres,
    fetch_snapshot,
    station_rows,
)


def reply(obj):
    response = Mock(ok=True)
    response.json.return_value = obj
    return response


class ServicesTest(unittest.TestCase):
    def test_station_filter(self):
        good = {"id": "a", "name": "Nord", "lat": 47.6, "lng": 9.1, "e10": 2.05, "isOpen": True}
        data = {
            "ok": True,
            "stations": [
                good,
                dict(good, id="b", isOpen=False),
                dict(good, id="c", e10=None),
                dict(good, id="d", e10=float("nan")),
            ],
        }
        self.assertEqual([uid for uid, _ in station_rows(data, "e10")], ["a"])
        with self.assertRaises(ServiceError):
            list(station_rows({"ok": False}, "e10"))

    def test_long_route_reports_sampling_gaps(self):
        pts, gaps = centres([(48, 8), (49, 9)], 2)
        self.assertEqual((pts[0], pts[-1], len(pts), gaps), ((48, 8), (49, 9), 8, True))
        self.assertEqual(centres([(48, 8), (48, 8)], 4), ([(48, 8)], False))

    def test_full_live_search_with_local_responses(self):
        station = {"id": "a", "name": "Nord", "lat": 47.61, "lng": 9.11, "e10": 2.05, "isOpen": True}
        for planned in (False, True):
            with self.subTest(planned=planned), patch("tankkompass.dienste.requests.Session") as client:
                session = client.return_value.__enter__.return_value

                def answer(method, url, planned=planned, **kw):
                    if url == GEO:
                        lon = 9.12 if kw["params"]["text"] == "Ziel" else 9.10
                        return reply(
                            {
                                "features": [
                                    {
                                        "geometry": {"coordinates": [lon, 47.60]},
                                        "properties": {"label": kw["params"]["text"]},
                                    }
                                ]
                            }
                        )
                    if url == DIRECTIONS:
                        return reply(
                            {"features": [{"geometry": {"coordinates": [[9.1, 47.6], [9.12, 47.6]]}}]}
                        )
                    if url == TANK:
                        return reply(
                            {"ok": True, "stations": [station, dict(station, id="x", isOpen=False)]}
                        )
                    self.assertEqual(url, MATRIX)
                    self.assertEqual(kw["json"]["locations"][0], [9.1, 47.6])
                    if kw["json"]["sources"] == ["0"]:
                        return reply(
                            {
                                "distances": [[5, 3] if planned else [3]],
                                "durations": [[500, 240] if planned else [240]],
                            }
                        )
                    return reply({"distances": [[4.5]], "durations": [[330]]})

                session.request.side_effect = answer
                snap = fetch_snapshot("Start", "Ziel" if planned else "", 5, "e10", 0, "ors", "tank")
                self.assertEqual(len(snap.stations), 1)
                s = snap.stations[0]
                self.assertEqual((s.outward, s.eta, s.charge_km), (3, 4, 2.5 if planned else 7.5))
