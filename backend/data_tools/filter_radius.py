
import json
import os
import math
import shutil

DATA_DIR = "data"

CENTER_LAT = 17.447654786938216
CENTER_LON = 78.35542670528429
RADIUS = 1500

FILES = [
    "streetlights.json",
    "shops.json",
    "activity.json"
]


def calculate_distance(lat1, lon1, lat2, lon2):

    earth_radius = 6371000

    lat1 = math.radians(lat1)
    lon1 = math.radians(lon1)
    lat2 = math.radians(lat2)
    lon2 = math.radians(lon2)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2)
        * math.sin(dlon / 2) ** 2
    )

    return 2 * earth_radius * math.asin(math.sqrt(a))


print("\n===== FILTERING DATA TO 1500 METRES =====")

for filename in FILES:

    path = os.path.join(DATA_DIR, filename)

    with open(path, "r", encoding="utf-8") as file:
        records = json.load(file)

    filtered_records = []

    for record in records:

        distance = calculate_distance(
            CENTER_LAT,
            CENTER_LON,
            float(record["lat"]),
            float(record["lon"])
        )

        if distance <= RADIUS:
            filtered_records.append(record)

    # Create backup before changing original file
    backup_path = path + ".backup"

    shutil.copy2(path, backup_path)

    # Save filtered records
    with open(path, "w", encoding="utf-8") as file:
        json.dump(
            filtered_records,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nFile:", filename)
    print("Original records:", len(records))
    print("Records kept:", len(filtered_records))
    print("Records removed:", len(records) - len(filtered_records))

print("\n===== FILTERING COMPLETED =====")
