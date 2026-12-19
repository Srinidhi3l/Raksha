import os, requests
from dotenv import load_dotenv

load_dotenv()
ORS_KEY = os.getenv("ORS_KEY")
ORS_BASE = "https://api.heigit.org/openrouteservice"

def geocode(place):
    r = requests.get(
        "https://nominatim.openstreetmap.org/search",
        params={"q": place, "format": "json", "limit": 1},
        headers={"User-Agent": "SafeRouteHackathon/1.0"},
        timeout=10,
    )
    results = r.json()
    if not results:
        raise Exception(f"Place not found: {place}")
    return float(results[0]["lon"]), float(results[0]["lat"])

def get_routes(start, end):          # start, end = (lon, lat)
    url = ORS_BASE + "/v2/directions/foot-walking/geojson"
    body = {
        "coordinates": [list(start), list(end)],
        "alternative_routes": {"target_count": 3, "weight_factor": 1.6, "share_factor": 0.6},
    }
    r = requests.post(url, json=body, headers={"Authorization": ORS_KEY}, timeout=20)
    if r.status_code != 200:
        raise Exception(f"ORS {r.status_code}: {r.text[:300]}")
    data = r.json()
    routes = []
    for i, f in enumerate(data["features"], start=1):
        s = f["properties"]["summary"]
        routes.append({
            "route_id": i,
            "distance": round(s["distance"] / 1000, 2),
            "duration": round(s["duration"] / 60),
            "coords": [[lat, lon] for lon, lat in f["geometry"]["coordinates"]],
        })
    return routes