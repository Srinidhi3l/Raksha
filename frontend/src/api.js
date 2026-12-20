
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:5000";

async function postJSON(path, data) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });

  let result = {};
  try { result = await response.json(); } catch { /* response may have no JSON body */ }
  if (!response.ok) {
    throw new Error(result.error || result.message || `${path} request failed (${response.status}).`);
  }
  return result;
}

// "17.4477, 78.3554" -> {lat, lon}, otherwise null (treated as a place name)
function parseCoords(text) {
  const m = String(text).match(/^\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*$/);
  return m ? { lat: Number(m[1]), lon: Number(m[2]) } : null;
}

function normalizeRoute(r, index) {
  const id = r.route_id ?? r.id ?? index + 1;
  const lighting = Math.round(Number(r.lighting_score ?? 0));
  const activity = Math.round(Number(r.activity_score ?? 0));
  const shops = Math.round(Number(r.shop_score ?? 0));
  return {
    ...r,
    id,
    route_id: id,
    name: r.recommended ? "Recommended route" : `Route ${id}`,
    tag: r.recommended ? "SAFEST" : "ALTERNATIVE",
    score: Math.round(Number(r.safety_score ?? 0)),
    distance_km: r.distance,
    duration_min: r.duration,
    coordinates: r.coords || [],
    factors: [
      `Lighting ${lighting}/100`,
      `Street activity ${activity}/100`,
      `Nearby shops ${shops}/100`,
    ],
  };
}

export async function getRoutes(source, destination) {
  const body = {};

  const s = parseCoords(source);
  if (s) { body.source_lat = s.lat; body.source_lon = s.lon; } else { body.source = source; }

  const d = parseCoords(destination);
  if (d) { body.destination_lat = d.lat; body.destination_lon = d.lon; } else { body.destination = destination; }

  const data = await postJSON("/api/routes", body);
  return { ...data, routes: (data.routes || []).map(normalizeRoute) };
}

export async function sendFeedback({ route_id, rating, note }) {
  return postJSON("/api/feedback", { route_id: Number(route_id), rating: Number(rating), note: note || "" });
}

export async function sendSOS({ lat, lon }) {
  return postJSON("/api/sos", { lat: Number(lat), lon: Number(lon) });
}
