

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


def get_routes(start, end):

    # start and end are (longitude, latitude)

    if not ORS_KEY:
        raise Exception("ORS_KEY is missing from the .env file.")

    url = ORS_BASE + "/v2/directions/foot-walking/geojson"

    body = {
        "coordinates": [
            list(start),
            list(end)
        ],
        "alternative_routes": {
            "target_count": 3,
            "weight_factor": 1.6,
            "share_factor": 0.6
        }
    }

    r = requests.post(
        url,
        json=body,
        headers={
            "Authorization": ORS_KEY
        },
        timeout=30
    )

    if r.status_code != 200:
        raise Exception(
            f"ORS {r.status_code}: {r.text[:300]}"
        )

    data = r.json()
    routes = []

    for i, f in enumerate(data["features"], start=1):

        s = f["properties"]["summary"]

        routes.append({
            "route_id": i,
            "distance": round(s["distance"] / 1000, 2),
            "duration": round(s["duration"] / 60),
            "coords": [
                [lat, lon]
                for lon, lat in f["geometry"]["coordinates"]
            ]
        })

    return routes
