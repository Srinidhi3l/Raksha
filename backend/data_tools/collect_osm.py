
import json
import os

import osmnx as ox
import pandas as pd

# -----------------------------------------
# SAFEROUTE - DEVELOPER 3
# GACHIBOWLI DATA COLLECTION
# -----------------------------------------

DATA_DIR = "data"

FILES = {
    "streetlights": os.path.join(DATA_DIR, "streetlights.json"),
    "shops": os.path.join(DATA_DIR, "shops.json"),
    "activity": os.path.join(DATA_DIR, "activity.json"),
}

RADIUS_METRES = 1500

# Confirmed DLF Cyber City coordinates
LATITUDE = 17.447654786938216
LONGITUDE = 78.35542670528429

ox.settings.timeout = 180
ox.settings.log_console = True
ox.settings.use_cache = True


def clean_value(value):
    if value is None:
        return None

    try:
        if pd.isna(value):
            return None
    except (TypeError, ValueError):
        pass

    if hasattr(value, "item"):
        value = value.item()

    return value


def save_json(filename, records):
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(records, file, indent=4, ensure_ascii=False)


def main():

    print("\n===== SAFEROUTE DATA COLLECTION =====")
    print("Reference: DLF Cyber City, Gachibowli")
    print("Latitude:", LATITUDE)
    print("Longitude:", LONGITUDE)
    print("Radius:", RADIUS_METRES, "metres")

    confirm = input(
        "\nAre these coordinates correct? Type YES to continue: "
    )

    if confirm.strip().upper() != "YES":
        print("Collection cancelled.")
        return

    tags = {
        "highway": ["street_lamp", "bus_stop"],
        "shop": True,
        "amenity": True,
        "office": True,
        "leisure": True,
        "public_transport": True,
    }

    print("\nDownloading OpenStreetMap data...")
    print("Please wait. This can take a few minutes.")

    try:
        features = ox.features_from_point(
            (LATITUDE, LONGITUDE),
            tags=tags,
            dist=RADIUS_METRES
        )

    except Exception as error:
        print("\nDATA DOWNLOAD FAILED")
        print("Error:", error)
        print("Your existing JSON files have not been overwritten.")
        return

    print("\nTotal mapped features:", len(features))

    streetlights = []
    shops = []
    activity = []

    for index, row in features.iterrows():

        geometry = row.geometry

        if geometry is None or geometry.is_empty:
            continue

        location = geometry.representative_point()

        lat = location.y
        lon = location.x

        osm_type, osm_id = index

        record = {
            "id": str(osm_type) + "/" + str(osm_id),
            "lat": lat,
            "lon": lon,
            "source": "OpenStreetMap",
            "osm_type": str(osm_type),
            "osm_id": int(osm_id),
        }

        highway_type = clean_value(row.get("highway"))
        shop_type = clean_value(row.get("shop"))
        amenity_type = clean_value(row.get("amenity"))

        # Streetlights
        if highway_type == "street_lamp":
            streetlights.append(record)

        # Shops and commercial places
        commercial_amenities = [
            "restaurant", "cafe", "fast_food",
            "bar", "pub", "pharmacy", "fuel",
            "bank", "marketplace"
        ]

        if shop_type is not None or amenity_type in commercial_amenities:

            shop_record = record.copy()
            shop_record["name"] = clean_value(row.get("name"))
            shop_record["shop_type"] = shop_type
            shop_record["amenity_type"] = amenity_type
            shop_record["opening_hours"] = clean_value(
                row.get("opening_hours")
            )

            shops.append(shop_record)

        # Human activity proxies, NOT actual pedestrian counts
        proxy_types = [
            "amenity", "office", "leisure",
            "public_transport"
        ]

        proxy_values = {}

        for key in proxy_types:
            value = clean_value(row.get(key))
            if value is not None:
                proxy_values[key] = value

        if highway_type == "bus_stop":
            proxy_values["highway"] = "bus_stop"

        if proxy_values:

            activity_record = record.copy()
            activity_record["name"] = clean_value(row.get("name"))
            activity_record["proxy_types"] = proxy_values
            activity_record["data_type"] = "mapped_activity_proxy"

            activity.append(activity_record)

    # Save downloaded datasets
    save_json(FILES["streetlights"], streetlights)
    save_json(FILES["shops"], shops)
    save_json(FILES["activity"], activity)

    print("\n===== COLLECTION COMPLETED =====")
    print("Streetlights:", len(streetlights))
    print("Shops:", len(shops))
    print("Activity proxies:", len(activity))

    print("\nIncidents were not collected.")
    print("Feedback file was not changed.")

    print("\nDataset files saved successfully.")


if __name__ == "__main__":
    main()
