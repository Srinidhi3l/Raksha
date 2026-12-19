import { MapContainer, TileLayer, Polyline, CircleMarker, Popup } from "react-leaflet";

export default function MapView({ routes, selectedRouteId }) {
  const selected = routes.find((route) => route.id === selectedRouteId) || routes[0];
  const center = selected?.coordinates?.[0] || [17.4477, 78.3554];

  return (
    <div className="map-shell">
      <div className="map-topline">
        <div>
          <span className="eyebrow">LIVE ROUTE VIEW</span>
          <h3>Your journey map</h3>
        </div>
        <span className="map-status"><span /> DEMO MAP</span>
      </div>
      <MapContainer center={center} zoom={13} scrollWheelZoom={true} className="route-map">
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />
        {routes.map((route) => (
          <Polyline
            key={route.id}
            positions={route.coordinates}
            pathOptions={{
              color: route.id === selectedRouteId ? "#B0E454" : "#55764A",
              weight: route.id === selectedRouteId ? 7 : 4,
              opacity: route.id === selectedRouteId ? 0.95 : 0.55,
              dashArray: route.id === selectedRouteId ? undefined : "7 8",
            }}
          />
        ))}
        {selected?.coordinates?.length > 0 && (
          <>
            <CircleMarker center={selected.coordinates[0]} radius={8} pathOptions={{ color: "#0D0D0D", fillColor: "#B0E454", fillOpacity: 1, weight: 3 }}>
              <Popup>Starting point (illustrative)</Popup>
            </CircleMarker>
            <CircleMarker center={selected.coordinates[selected.coordinates.length - 1]} radius={8} pathOptions={{ color: "#0D0D0D", fillColor: "#EAFFDA", fillOpacity: 1, weight: 3 }}>
              <Popup>Destination (illustrative)</Popup>
            </CircleMarker>
          </>
        )}
      </MapContainer>
      <p className="map-disclaimer">Illustrative route geometry for the hackathon demo — not live navigation.</p>
    </div>
  );
}