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
    throw new Error(result.message || `${path} request failed (${response.status}).`);
  }
  return result;
}

export async function getRoutes(source, destination) {
  return postJSON("/api/routes", { source, destination });
}

export async function sendFeedback({ route_id, rating, note }) {
  return postJSON("/api/feedback", { route_id: Number(route_id), rating: Number(rating), note: note || "" });
}

export async function sendSOS({ lat, lon }) {
  return postJSON("/api/sos", { lat: Number(lat), lon: Number(lon) });
}