
from datetime import datetime

from flask import Flask, request, jsonify
from flask_cors import CORS
from routing import geocode, get_routes

try:
    from safety import score_route as get_safety
    print("Using REAL safety scoring from safety.py")

except ImportError as e:
    print("WARNING: safety.py not loaded, using FAKE random scores:", e)
    import random

    def get_safety(coords):
        return {
            "safety_score": random.randint(55, 95),
            "lighting_score": random.randint(50, 95),
            "activity_score": random.randint(50, 95),
            "shop_score": random.randint(50, 95),
        }


try:
    from safety import save_feedback

except ImportError:
    save_feedback = None


app = Flask(__name__)
CORS(app)


@app.route("/api/health")
def health():
    return jsonify({"status": "ok"})


def get_point(body, names):
    # names like ("start", "source", "origin", "from")

    for name in names:
        v = body.get(name)

        if isinstance(v, dict):
            lat = next(
                (v[k] for k in ("lat", "latitude") if k in v),
                None
            )
            lon = next(
                (v[k] for k in ("lon", "lng", "longitude") if k in v),
                None
            )

            if lat is not None and lon is not None:
                return (float(lon), float(lat))

        elif isinstance(v, str) and v.strip():
            return geocode(v)

    for name in names:
        lat = body.get(name + "_lat")
        lon = body.get(
            name + "_lon",
            body.get(name + "_lng")
        )

        if lat is not None and lon is not None:
            return (float(lon), float(lat))

    return None


@app.route("/api/routes", methods=["POST"])
def routes():
    try:
        body = request.get_json(silent=True) or {}
        print("ROUTES REQUEST BODY:", body)

        start = get_point(
            body,
            ("start", "source", "origin", "from")
        )

        end = get_point(
            body,
            ("end", "destination", "dest", "to")
        )

        if start is None or end is None:
            return jsonify({
                "error": "Could not read start/end. Keys received: "
                + ", ".join(body.keys())
            }), 400

        # Check whether start and destination are identical
        if start == end:
            return jsonify({
                "error": "Start and destination are the same place."
            }), 400

        result = get_routes(start, end)

        if not result:
            return jsonify({
                "error": "No routes found between these points"
            }), 404

        for r in result:
            r.update(get_safety(r["coords"]))

        best = max(
            result,
            key=lambda r: r["safety_score"]
        )

        for r in result:
            r["recommended"] = (r is best)

        return jsonify({"routes": result})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/feedback", methods=["POST"])
def feedback():
    body = request.get_json(silent=True) or {}

    try:
        rating = int(body.get("rating"))

    except (TypeError, ValueError):
        return jsonify({
            "error": "rating must be a number from 1 to 5"
        }), 400

    if not 1 <= rating <= 5:
        return jsonify({
            "error": "rating must be a number from 1 to 5"
        }), 400

    if save_feedback is None:
        return jsonify({
            "error": "feedback module not available"
        }), 500

    ok = save_feedback(
        body.get("route_id"),
        rating,
        body.get("note", "")
    )

    if not ok:
        return jsonify({
            "error": "could not save feedback"
        }), 500

    return jsonify({"status": "saved"})


@app.route("/api/sos", methods=["POST"])
def sos():
    body = request.get_json(silent=True) or {}

    try:
        lat = float(body.get("lat"))
        lon = float(body.get("lon"))

    except (TypeError, ValueError):
        return jsonify({
            "error": "lat and lon are required"
        }), 400

    return jsonify({
        "status": "demo_alert",
        "message": "DEMO: SOS alert simulated. No real emergency service was contacted.",
        "lat": lat,
        "lon": lon,
        "time": datetime.now().isoformat(timespec="seconds"),
    })


if __name__ == "__main__":
    app.run(debug=True, port=5000)
