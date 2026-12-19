
import os
import json
import math
from datetime import datetime, timezone

# ==========================================
# SAFEROUTE - SAFETY INTELLIGENCE ENGINE
# ==========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
FEEDBACK_FILE = os.path.join(DATA_DIR, "feedback.json")

# Demo setting: simulated incidents influence demo scores.
# Set to False before using real-world safety scores.
USE_SIMULATED_INCIDENTS = True

SAMPLE_DISTANCE = 50
LIGHTING_RADIUS = 100
ACTIVITY_RADIUS = 100
SHOP_RADIUS = 100
INCIDENT_RADIUS = 100

INCIDENT_PENALTY_CAP = 8
FEEDBACK_ADJUSTMENT_CAP = 4


# ==========================================
# DATA LOADING
# ==========================================

def load_data(filename):
    path = os.path.join(DATA_DIR, filename)

    if not os.path.exists(path):
        return []

    try:
        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)

        return data if isinstance(data, list) else []

    except (json.JSONDecodeError, OSError):
        print("Warning: Could not load", filename)
        return []


streetlights = load_data("streetlights.json")
shops = load_data("shops.json")
activity = load_data("activity.json")
incidents = load_data("incidents.json")


def valid_records(records):
    result = []

    for record in records:
        if not isinstance(record, dict):
            continue

        try:
            lat = float(record["lat"])
            lon = float(record["lon"])

            if -90 <= lat <= 90 and -180 <= lon <= 180:
                result.append(record)

        except (KeyError, TypeError, ValueError):
            continue

    return result


streetlights = valid_records(streetlights)
shops = valid_records(shops)
activity = valid_records(activity)
incidents = valid_records(incidents)


# ==========================================
# DISTANCE CALCULATION
# ==========================================

def calculate_distance(lat1, lon1, lat2, lon2):
    earth_radius = 6371000

    lat1 = math.radians(lat1)
    lat2 = math.radians(lat2)

    dlat = lat2 - lat1
    dlon = math.radians(lon2 - lon1)

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2)
        * math.sin(dlon / 2) ** 2
    )

    return earth_radius * 2 * math.atan2(
        math.sqrt(a),
        math.sqrt(1 - a)
    )


# ==========================================
# ROUTE VALIDATION
# ==========================================

def validate_coords(coords):
    if not isinstance(coords, (list, tuple)) or len(coords) < 2:
        raise ValueError("Route must contain at least two coordinates.")

    for point in coords:
        if not isinstance(point, (list, tuple)) or len(point) != 2:
            raise ValueError("Each coordinate must be [latitude, longitude].")

        try:
            lat = float(point[0])
            lon = float(point[1])
        except (TypeError, ValueError):
            raise ValueError("Coordinates must be numeric.")

        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            raise ValueError("Invalid latitude or longitude.")


# ==========================================
# ROUTE SAMPLING
# ==========================================

def sample_route(coords):
    validate_coords(coords)

    samples = [coords[0]]
    distance_since_sample = 0

    for i in range(1, len(coords)):
        previous = coords[i - 1]
        current = coords[i]

        distance = calculate_distance(
            float(previous[0]), float(previous[1]),
            float(current[0]), float(current[1])
        )

        distance_since_sample += distance

        if distance_since_sample >= SAMPLE_DISTANCE:
            samples.append(current)
            distance_since_sample = 0

    if samples[-1] != coords[-1]:
        samples.append(coords[-1])

    return samples


# ==========================================
# NEAREST FEATURE DISTANCE
# ==========================================

def nearest_distance(lat, lon, records, max_radius):
    nearest = None

    for record in records:
        distance = calculate_distance(
            lat, lon,
            float(record["lat"]),
            float(record["lon"])
        )

        if distance <= max_radius:
            if nearest is None or distance < nearest:
                nearest = distance

    return nearest


# ==========================================
# LIGHTING SCORE
# ==========================================

def calculate_lighting(lat, lon):
    if not streetlights:
        return 50

    distance = nearest_distance(
        lat, lon, streetlights, LIGHTING_RADIUS
    )

    if distance is None:
        return 50

    if distance <= 20:
        return 95
    elif distance <= 40:
        return 80
    elif distance <= 70:
        return 65
    else:
        return 50


# ==========================================
# ACTIVITY SCORE
# ==========================================

def calculate_activity(lat, lon):
    count = 0

    for record in activity:
        distance = calculate_distance(
            lat, lon,
            float(record["lat"]),
            float(record["lon"])
        )

        if distance <= ACTIVITY_RADIUS:
            count += 1

    return min(88, 40 + count * 8)


# ==========================================
# SHOP / COMMERCIAL PROXIMITY SCORE
# ==========================================

def calculate_shop_score(lat, lon):
    count = 0

    for record in shops:
        distance = calculate_distance(
            lat, lon,
            float(record["lat"]),
            float(record["lon"])
        )

        if distance <= SHOP_RADIUS:
            count += 1

    return min(90, 40 + count * 12.5)


# ==========================================
# SIMULATED INCIDENT-RISK PENALTY
# ==========================================

def calculate_incident_penalty(lat, lon):
    if not USE_SIMULATED_INCIDENTS:
        return 0

    penalty = 0

    severity_weights = {
        "low": 1,
        "medium": 2,
        "high": 3
    }

    for incident in incidents:

        # Only use explicitly labelled synthetic records.
        if incident.get("source") != "simulated sample data":
            continue

        if incident.get("verified") is not False:
            continue

        distance = calculate_distance(
            lat, lon,
            float(incident["lat"]),
            float(incident["lon"])
        )

        if distance <= INCIDENT_RADIUS:
            severity = str(
                incident.get("severity", "low")
            ).lower()

            weight = severity_weights.get(severity, 1)

            if distance <= 30:
                penalty += weight * 1.5
            elif distance <= 60:
                penalty += weight
            else:
                penalty += weight * 0.5

    return min(penalty, INCIDENT_PENALTY_CAP)


# ==========================================
# FEEDBACK-BASED SCORE ADJUSTMENT
# ==========================================

def get_feedback_adjustment(route_id):
    if route_id is None:
        return 0

    feedback_records = load_data("feedback.json")

    matching_ratings = []

    for record in feedback_records:
        if not isinstance(record, dict):
            continue

        if str(record.get("route_id")) == str(route_id):
            try:
                rating = int(record.get("rating"))

                if 1 <= rating <= 5:
                    matching_ratings.append(rating)

            except (TypeError, ValueError):
                continue

    if not matching_ratings:
        return 0

    average_rating = sum(matching_ratings) / len(matching_ratings)

    adjustment = (average_rating - 3) * 2

    return max(
        -FEEDBACK_ADJUSTMENT_CAP,
        min(FEEDBACK_ADJUSTMENT_CAP, adjustment)
    )


# ==========================================
# MAIN SAFETY SCORING FUNCTION
# ==========================================

def score_route(coords, route_id=None):
    validate_coords(coords)

    samples = sample_route(coords)

    lighting_scores = []
    activity_scores = []
    shop_scores = []
    incident_penalties = []

    for point in samples:
        lat = float(point[0])
        lon = float(point[1])

        lighting_scores.append(
            calculate_lighting(lat, lon)
        )

        activity_scores.append(
            calculate_activity(lat, lon)
        )

        shop_scores.append(
            calculate_shop_score(lat, lon)
        )

        incident_penalties.append(
            calculate_incident_penalty(lat, lon)
        )

    lighting_score = sum(lighting_scores) / len(lighting_scores)
    activity_score = sum(activity_scores) / len(activity_scores)
    shop_score = sum(shop_scores) / len(shop_scores)

    base_safety_score = (
        lighting_score * 0.40
        + activity_score * 0.30
        + shop_score * 0.30
    )

    incident_penalty = (
        sum(incident_penalties) / len(incident_penalties)
    )

    feedback_adjustment = get_feedback_adjustment(route_id)

    safety_score = (
        base_safety_score
        - incident_penalty
        + feedback_adjustment
    )

    safety_score = max(0, min(100, safety_score))

    return {
        "safety_score": round(safety_score, 2),
        "lighting_score": round(lighting_score, 2),
        "activity_score": round(activity_score, 2),
        "shop_score": round(shop_score, 2)
    }


# ==========================================
# SAVE USER FEEDBACK
# ==========================================

def save_feedback(route_id, rating, note=""):
    try:
        rating = int(rating)

        if rating < 1 or rating > 5:
            raise ValueError("Rating must be between 1 and 5.")

        if route_id is None:
            raise ValueError("Route ID is required.")

        path = os.path.join(DATA_DIR, "feedback.json")

        feedback_records = load_data("feedback.json")

        feedback = {
            "route_id": route_id,
            "rating": rating,
            "note": str(note),
            "timestamp": datetime.now(timezone.utc).isoformat()
        }

        feedback_records.append(feedback)

        with open(path, "w", encoding="utf-8") as file:
            json.dump(feedback_records, file, indent=4)

        return True

    except (ValueError, OSError) as error:
        print("Feedback could not be saved:", error)
        return False


# ==========================================
# TEST RUN
# ==========================================

if __name__ == "__main__":

    print("\n===== SAFEROUTE SAFETY ENGINE =====")

    print("Streetlights loaded:", len(streetlights))
    print("Shops loaded:", len(shops))
    print("Activity records loaded:", len(activity))
    print("Incident records loaded:", len(incidents))

    if USE_SIMULATED_INCIDENTS:
        print("WARNING: Demo scores include simulated, unverified incidents.")

    test_route = [
        [17.44765, 78.35542],
        [17.44780, 78.35560],
        [17.44795, 78.35580]
    ]

    try:
        result = score_route(test_route)

        print("\nRoute safety scores:")

        for key, value in result.items():
            print(key + ":", value)

        print("\nSAFETY ENGINE COMPLETED.")

    except ValueError as error:
        print("Route error:", error)
