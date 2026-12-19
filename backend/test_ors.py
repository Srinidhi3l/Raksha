import os, requests
from dotenv import load_dotenv

load_dotenv()
key = os.getenv("ORS_KEY")
print("Key loaded:", bool(key))

body = {"coordinates": [[78.4347, 17.4156], [78.4071, 17.4326]]}

for base in ["https://api.openrouteservice.org", "https://api.heigit.org/openrouteservice"]:
    r = requests.post(
        base + "/v2/directions/driving-car/geojson",
        json=body,
        headers={"Authorization": key},
        timeout=60,
    )
    print(base, "->", r.status_code)
    print(r.text[:300])
    print("-----")