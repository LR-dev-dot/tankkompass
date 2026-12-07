"""Serverseitige Datenbeschaffung über Tankerkönig, Pelias und openrouteservice.
OpenAI ChatGPT (Codex), 07.12.2026. Auftrag: «Mehr Dokumentation, ein besseres Layout der Website und mehr auf die Theorie des Kurses eingehen».
Das Gruppenprojekt lieferte Endpunkte, Koordinatenkonvention und die Suche entlang der Strecke.
"""

from datetime import datetime
from itertools import pairwise
from math import asin, ceil, cos, isfinite, radians, sin, sqrt

import requests

from .planung import BERLIN, Snapshot, Station

ROOT = "https://api.heigit.org"
GEO = ROOT + "/pelias/v1/search"
DIRECTIONS = ROOT + "/openrouteservice/v2/directions/driving-car/geojson"
MATRIX = ROOT + "/openrouteservice/v2/matrix/driving-car"
TANK = "https://creativecommons.tankerkoenig.de/json/list.php"


class ServiceError(Exception):
    """Lesbare API-Fehlermeldung ohne Zugangsdaten oder vollständige Request-URL."""

    def __init__(self, message, status=None):
        super().__init__(message)
        self.status = status


def request(session, method, url, **kwargs):
    """Begrenze die Wartezeit und verberge Query-Parameter in Fehlermeldungen."""
    provider = "Tankerkönig" if url == TANK else "HeiGIT"
    try:
        reply = session.request(method, url, timeout=(4, 15), **kwargs)
        if not reply.ok:
            raise ServiceError(
                f"{provider} meldet HTTP {reply.status_code}. Schlüssel oder Kontingent prüfen.",
                reply.status_code,
            )
        data = reply.json()
        if not isinstance(data, dict):
            raise ServiceError(f"{provider} lieferte eine unerwartete Datenstruktur.")
        return data
    except (requests.RequestException, ValueError):
        raise ServiceError(
            f"{provider} ist nicht erreichbar oder lieferte keine lesbare Antwort."
        ) from None


def geocode(session, address, key):
    """Suche die eingegebene Adresse in Deutschland und erhalte (lat, lon) mit Ortsbezeichnung."""
    data = request(
        session,
        "GET",
        GEO,
        headers={"Authorization": key},
        params={"text": address, "size": 1, "boundary.country": "DEU"},
    )
    try:
        match = data["features"][0]
        lon, lat = match["geometry"]["coordinates"][:2]
        return (lat, lon), match["properties"].get("label", address)
    except (KeyError, IndexError, TypeError, ValueError):
        raise ServiceError("Adresse nicht gefunden. Ort, Strasse und Postleitzahl prüfen.") from None


def air(a, b):
    """Luftlinie in km für die Verteilung der Suchkreise entlang einer Route."""
    lat, lon = map(radians, a)
    lat2, lon2 = map(radians, b)
    h = sin((lat2 - lat) / 2) ** 2 + cos(lat) * cos(lat2) * sin((lon2 - lon) / 2) ** 2
    return 12742 * asin(sqrt(min(1, h)))


def centres(line, radius):
    """Verteile maximal acht Suchkreise nach zurückgelegter Weglänge, inklusive Endpunkten."""
    lengths = [air(a, b) for a, b in pairwise(line)]
    length = sum(lengths)
    if length < 0.001:
        return [line[0]], False
    wanted = max(2, ceil(length / (1.5 * radius)) + 1)
    n = min(8, wanted)
    points, j, before = [line[0]], 0, 0.0
    for i in range(1, n - 1):
        target = i * length / (n - 1)
        while j < len(lengths) - 1 and before + lengths[j] < target:
            before += lengths[j]
            j += 1
        ratio = (target - before) / lengths[j]
        points.append(tuple(a + ratio * (b - a) for a, b in zip(line[j], line[j + 1])))
    return points + [line[-1]], wanted > n


def station_rows(data, fuel):
    """Fasse überlappende Suchkreise später per ID zusammen. Nur offene Stationen mit Preis zählen."""
    if data.get("ok") is not True:
        raise ServiceError(
            "Tankerkönig hat die Abfrage abgewiesen. Bitte den persönlichen Schlüssel prüfen."
        )
    if not isinstance(data.get("stations"), list):
        raise ServiceError("Tankerkönig lieferte keine lesbare Stationsliste.")
    for row in data["stations"]:
        try:
            price = float(row[fuel])
            point = (float(row["lat"]), float(row["lng"]))
            if row.get("isOpen") is not True or not (
                isfinite(price) and price > 0 and all(map(isfinite, point))
            ):
                continue
            address = " ".join(str(row[k]) for k in ("street", "houseNumber", "place") if row.get(k))
            yield row["id"], (row.get("name") or row.get("brand") or "Tankstelle", address, point, price)
        except (KeyError, TypeError, ValueError):
            continue


def matrix(session, key, points, sources, destinations):
    """ORS erwartet (lon, lat). Distanzen werden in km angefordert, Zeiten kommen in Sekunden."""
    reply = request(
        session,
        "POST",
        MATRIX,
        headers={"Authorization": key},
        json={
            "locations": [[lon, lat] for lat, lon in points],
            "sources": list(map(str, sources)),
            "destinations": list(map(str, destinations)),
            "metrics": ["distance", "duration"],
            "units": "km",
        },
    )
    if not isinstance(reply.get("distances"), list) or not isinstance(reply.get("durations"), list):
        raise ServiceError("Die Routenmatrix enthält keine verwertbaren Entfernungen.")
    return reply


def finite_distance(value):
    return isinstance(value, (int, float)) and isfinite(value) and value >= 0


def route_batch(session, key, start, end, rows):
    """Zwei gerichtete Matrizen liefern Hinfahrt und Rückweg/Weiterfahrt für alle Stationen eines Blocks."""
    planned = end is not None
    anchors = [start, end] if planned else [start]
    ids = list(range(len(anchors), len(anchors) + len(rows)))
    points = anchors + [entry[1][2] for entry in rows]
    out = matrix(session, key, points, [0], ([1] if planned else []) + ids)
    back = matrix(session, key, points, ids, [1 if planned else 0])
    stops = []
    try:
        direct = out["distances"][0][0] if planned else 0
        if not finite_distance(direct):
            raise ServiceError("Keine durchgehende Direktverbindung verfügbar.")
        for i, (uid, (name, address, point, price)) in enumerate(rows):
            j = i + int(planned)
            outward, duration = out["distances"][0][j], out["durations"][0][j]
            onward = back["distances"][i][0]
            if all(finite_distance(v) for v in (outward, duration, onward)):
                stops.append(
                    Station(
                        uid,
                        name,
                        address,
                        point,
                        price,
                        outward,
                        max(0, outward + onward - direct),
                        duration / 60,
                    )
                )
    except (TypeError, IndexError, KeyError):
        raise ServiceError("Die Routenmatrix ist unvollständig.") from None
    return stops


def fetch_snapshot(address, destination, radius, fuel, limit, ors_key, tank_key):
    """On-Demand-Suche. Ein Teilausfall bleibt sichtbar; Demo- und Livewerte werden nie vermischt."""
    notes, line, end, end_name = [], [], None, ""
    with requests.Session() as session:
        start, start_name = geocode(session, address, ors_key)
        queries = [start]
        if destination:
            end, end_name = geocode(session, destination, ors_key)
            geo = request(
                session,
                "POST",
                DIRECTIONS,
                headers={"Authorization": ors_key},
                json={
                    "coordinates": [list(reversed(start)), list(reversed(end))],
                    "instructions": False,
                },
            )
            try:
                line = [(p[1], p[0]) for p in geo["features"][0]["geometry"]["coordinates"]]
                if len(line) < 2:
                    raise ValueError()
            except (ValueError, IndexError, TypeError, KeyError):
                raise ServiceError("Zwischen Start und Ziel wurde keine Fahrstrecke gefunden.") from None
            queries, gaps = centres(line, radius)
            notes.append(
                f"{len(queries)} Suchkreise entlang der Direktstrecke."
                + (" Bei dieser Streckenlänge bleiben Lücken zwischen den Suchkreisen." if gaps else "")
            )
        stations, failures = {}, []
        when = datetime.now(BERLIN)
        for lat, lon in queries:
            try:
                reply = request(
                    session,
                    "GET",
                    TANK,
                    params={
                        "lat": lat,
                        "lng": lon,
                        "rad": radius,
                        "sort": "dist",
                        "type": "all",
                        "apikey": tank_key,
                    },
                )
                stations.update(station_rows(reply, fuel))
            except ServiceError as err:
                if err.status in (401, 403, 429):
                    raise
                failures.append(err)
        if failures:
            if len(failures) == len(queries):
                raise failures[0]
            notes.append(f"{len(failures)} von {len(queries)} Suchkreisen ohne Preisantwort.")
        candidates = sorted(stations.items(), key=lambda x: (x[1][3], x[0]))
        if limit and len(candidates) > limit:
            notes.append(
                f"Wie gewählt werden {limit} von {len(candidates)} Stationen mit dem tiefsten Literpreis geroutet."
            )
            candidates = candidates[:limit]
        stops, failed_batches = [], 0
        for offset in range(0, len(candidates), 25):
            try:
                stops.extend(route_batch(session, ors_key, start, end, candidates[offset : offset + 25]))
            except ServiceError as err:
                if err.status in (401, 403, 429) or len(candidates) <= 25:
                    raise
                failed_batches += 1
        if candidates and failed_batches == ceil(len(candidates) / 25):
            raise ServiceError("Für die gefundenen Stationen ist der Routendienst fehlgeschlagen.")
        if len(candidates) != len(stops):
            notes.append(
                f"{len(candidates) - len(stops)} Station(en) ohne vollständige Strassenverbindung oder Matrixantwort."
            )
    return Snapshot(stops, when, start, end, start_name, end_name, line, notes, False)
