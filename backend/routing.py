
import os
import re
import requests
from dotenv import load_dotenv

load_dotenv()

ORS_KEY = os.getenv("ORS_KEY")
ORS_BASE = "https://api.heigit.org/openrouteservice"


KNOWN_PLACES = {
    "dlf cyber city": (78.35543, 17.44765),
    "cyber city": (78.35543, 17.44765),
    "dlf": (78.35543, 17.44765),

    # Add more demo places here.
    # Format: "name in lowercase": (longitude, latitude)
}


def geocode(place):

    # Accept coordinates typed as "latitude, longitude"
    m = re.match(
        r"^\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*$",
        place
    )

    if m:
        lat = float(m.group(1))
        lon = float(m.group(2))

        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            raise Exception("Invalid latitude or longitude.")

        return lon, lat

    key = place.lower().replace(
        ", hyderabad", ""
    ).replace(
        ",hyderabad", ""
    ).strip()

    for name, coords in KNOWN_PLACES.items():
        if name in key:
            return coords

    for query in (place, key + " Hyderabad", key):

        r = requests.get(
            "https://nominatim.openstreetmap.org/search",
            params={
                "q": query,
                "format": "json",
                "limit": 1,
                "countrycodes": "in",
                "viewbox": "78.25,17.55,78.50,17.35",
                "bounded": 0
            },
            headers={
                "User-Agent": "RakshaHackathon/1.0"
            },
            timeout=10
        )

        r.raise_for_status()
        results = r.json()

        if results:
            return (
                float(results[0]["lon"]),
                float(results[0]["lat"])
            )

    raise Exception(f"Place not found: {place}")


def _ors_post(coordinates, alternatives=False):
    url = ORS_BASE + "/v2/directions/foot-walking/geojson"
    body = {"coordinates": [list(c) for c in coordinates]}

    if alternatives:
        body["alternative_routes"] = {
            "target_count": 3,
            "weight_factor": 2.0,
            "share_factor": 0.8
        }

    r = requests.post(
        url,
        json=body,
        headers={"Authorization": ORS_KEY},
        timeout=25
    )

    if r.status_code != 200:
        return None, f"ORS {r.status_code}: {r.text[:200]}"

    return r.json().get("features", []), None


def _to_route(feature):
    s = feature["properties"]["summary"]

    return {
        "distance": round(s["distance"] / 1000, 2),
        "duration": round(s["duration"] / 60),
        "coords": [
            [lat, lon]
            for lon, lat in feature["geometry"]["coordinates"]
        ],
    }


def _overlap(a, b):
    sa = {
        (round(p[0], 4), round(p[1], 4))
        for p in a["coords"]
    }

    sb = {
        (round(p[0], 4), round(p[1], 4))
        for p in b["coords"]
    }

    return len(sa & sb) / max(1, min(len(sa), len(sb)))


def get_routes(start, end):          # start, end = (lon, lat)
    routes = []

    # 1) ORS alternatives with looser settings
    features, error = _ors_post([start, end], alternatives=True)

    if features is None:
        # Some setups reject alternatives, so try a plain route
        features, error = _ors_post([start, end])

    if features is None:
        raise Exception(error)

    routes = [_to_route(f) for f in features]

    # 2) If fewer than 3, add detour routes through a point left and right of the middle
    if len(routes) < 3:
        dx, dy = end[0] - start[0], end[1] - start[1]
        length = (dx ** 2 + dy ** 2) ** 0.5 or 1e-9
        mid = (
            (start[0] + end[0]) / 2,
            (start[1] + end[1]) / 2
        )

        for side in (1, -1):
            if len(routes) >= 3:
                break

            offset = 0.3 * length

            via = (
                mid[0] + side * (-dy / length) * offset,
                mid[1] + side * (dx / length) * offset
            )

            feats, _ = _ors_post([start, via, end])

            if not feats:
                continue

            cand = _to_route(feats[0])
            shortest = min(r["distance"] for r in routes)

            too_long = cand["distance"] > 2.0 * shortest
            too_similar = any(
                _overlap(cand, r) > 0.8
                for r in routes
            )

            if not too_long and not too_similar:
                routes.append(cand)

    routes.sort(key=lambda r: r["distance"])

    for i, r in enumerate(routes, start=1):
        r["route_id"] = i

    return routes
