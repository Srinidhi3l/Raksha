import { useState } from "react";
import { Siren } from "lucide-react";
import { sendSOS } from "../api.js";

export default function SOSButton() {
  const [loading, setLoading] = useState(false);

  async function activateDemo() {
    if (!navigator.geolocation) {
      window.alert("Location is not supported by this browser.");
      return;
    }

    setLoading(true);
    navigator.geolocation.getCurrentPosition(
      async ({ coords }) => {
        try {
          const result = await sendSOS({ lat: coords.latitude, lon: coords.longitude });
          const message = result.message || "Demo SOS alert received.";
          const lat = result.lat ?? coords.latitude;
          const lon = result.lon ?? coords.longitude;
          window.alert(`${message}\n\nLatitude: ${lat}\nLongitude: ${lon}\nTime: ${result.time || "Not provided"}\n\nDemo only — no emergency services were contacted.`);
        } catch (error) {
          window.alert(`SOS request failed: ${error.message}\n\nNo emergency services were contacted.`);
        } finally {
          setLoading(false);
        }
      },
      (error) => {
        setLoading(false);
        window.alert(`Could not get your location: ${error.message}. Please allow location access and try again.`);
      },
      { enableHighAccuracy: true, timeout: 10000, maximumAge: 0 }
    );
  }

  return (
    <button className="sos-button" onClick={activateDemo} type="button" disabled={loading}>
      <span className="sos-icon"><Siren size={19} /></span>
      <span><strong>{loading ? "Getting location..." : "SOS demo"}</strong><small>Prototype only · no emergency call is placed</small></span>
    </button>
  );
}