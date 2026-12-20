
import { useEffect } from "react";
import {
  MapContainer,
  TileLayer,
  Polyline,
  CircleMarker,
  Popup,
  useMap
} from "react-leaflet";

function FitToRoute({ coordinates }) {
  const map = useMap();

  useEffect(() => {
    if (coordinates && coordinates.length > 1) {
      map.fitBounds(coordinates, { padding: [30, 30] });
    }
  }, [coordinates, map]);

  return null;
}

function FlyToUser({ userLocation }) {
  const map = useMap();

  useEffect(() => {
    if (userLocation) {
      map.flyTo(userLocation, 16);
    }
  }, [userLocation, map]);

  return null;
}

export default function MapView({ routes, selectedRouteId, userLocation }) {
  const selected =
    routes.find((route) => route.id === selectedRouteId) || routes[0];

  const center =
    selected?.coordinates?.[0] || userLocation || [17.4477, 78.3554];

  return (
    <div className="map-shell">

      <div className="map-topline">
        <div>
          <span className="eyebrow">ROUTE VIEW</span>
          <h3>Your journey map</h3>
        </div>

        <span className="map-status">
          <span />
          {routes.length > 0 ? "ROAD ROUTES" : "NO ROUTE YET"}
        </span>
      </div>

      <MapContainer
        center={center}
        zoom={15}
        scrollWheelZoom={true}
        className="route-map"
      >
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />

        <FitToRoute coordinates={selected?.coordinates} />

        <FlyToUser userLocation={userLocation} />

        {routes.map((route) => (
          <Polyline
            key={route.id}
            positions={route.coordinates}
            pathOptions={{
              color: route.id === selectedRouteId ? "#B0E454" : "#55764A",
              weight: route.id === selectedRouteId ? 7 : 4,
              opacity: route.id === selectedRouteId ? 0.95 : 0.55,
              dashArray:
                route.id === selectedRouteId ? undefined : "7 8",
            }}
          />
        ))}

        {selected?.coordinates?.length > 0 && (
          <>
            <CircleMarker
              center={selected.coordinates[0]}
              radius={8}
              pathOptions={{
                color: "#0D0D0D",
                fillColor: "#B0E454",
                fillOpacity: 1,
                weight: 3
              }}
            >
              <Popup>Starting point</Popup>
            </CircleMarker>

            <CircleMarker
              center={selected.coordinates[selected.coordinates.length - 1]}
              radius={8}
              pathOptions={{
                color: "#0D0D0D",
                fillColor: "#EAFFDA",
                fillOpacity: 1,
                weight: 3
              }}
            >
              <Popup>Destination</Popup>
            </CircleMarker>
          </>
        )}

        {userLocation && (
          <CircleMarker
            center={userLocation}
            radius={9}
            pathOptions={{
              color: "#FFFFFF",
              fillColor: "#2F7BFF",
              fillOpacity: 1,
              weight: 3
            }}
          >
            <Popup>Your current location (GPS)</Popup>
          </CircleMarker>
        )}

      </MapContainer>

      <p className="map-disclaimer">
        Routes follow real roads (OpenRouteService). Safety scores are estimates from sample data for the DLF Cyber City area.
      </p>

    </div>
  );
}
