
import { useState } from "react";
import {
  ShieldCheck,
  Menu,
  Sparkles,
  Navigation2,
  Users,
  Sun,
  Info,
  Leaf,
  MapPin
} from "lucide-react";

import SearchBar from "./components/SearchBar.jsx";
import MapView from "./components/Map.jsx";
import RouteCard from "./components/RouteCard.jsx";
import SOSButton from "./components/SOSButton.jsx";
import FeedbackForm from "./components/FeedbackForm.jsx";
import { getRoutes, sendFeedback } from "./api.js";
import "./App.css";

export default function App() {
  const [source, setSource] = useState("DLF Cyber City");
  const [destination, setDestination] = useState("");

  const [routes, setRoutes] = useState([]);
  const [selectedRouteId, setSelectedRouteId] = useState(null);
  const [userLocation, setUserLocation] = useState(null);

  const [loading, setLoading] = useState(false);
  const [notice, setNotice] = useState(
    "Enter your starting point and destination to find routes."
  );

  const [feedbackMessage, setFeedbackMessage] = useState("");

  async function handleSearch(from, to) {
    setLoading(true);
    setNotice("");

    try {
      const data = await getRoutes(from, to);

      if (!Array.isArray(data.routes) || data.routes.length === 0) {
        throw new Error("The backend returned no routes.");
      }

      const best = data.routes.find((r) => r.recommended) || data.routes[0];

      setRoutes(data.routes);
      setSelectedRouteId(best.route_id);
      setNotice("Routes loaded from the backend.");

    } catch (error) {
      setRoutes([]);
      setSelectedRouteId(null);
      setNotice(`Route search failed: ${error.message}`);

    } finally {
      setLoading(false);
    }
  }

  function handleUseLocation() {
    if (!navigator.geolocation) {
      setNotice("Your browser does not support GPS location.");
      return;
    }

    setNotice("Getting your location...");

    navigator.geolocation.getCurrentPosition(
      (position) => {
        const lat = position.coords.latitude;
        const lon = position.coords.longitude;

        setUserLocation([lat, lon]);
        setSource(`${lat.toFixed(5)}, ${lon.toFixed(5)}`);

        setNotice(
          "Using your current location as the start. Safety scores are only meaningful near DLF Cyber City, where our sample data is."
        );
      },
      (error) => {
        setNotice(`Could not get your location: ${error.message}`);
      },
      { enableHighAccuracy: true, timeout: 10000 }
    );
  }

  async function handleFeedback(data) {
    try {
      const result = await sendFeedback(data);

      setFeedbackMessage(
        result.status === "saved"
          ? "Thanks — your feedback was saved."
          : "Feedback submitted successfully."
      );

    } catch (error) {
      setFeedbackMessage(
        `Feedback could not be sent: ${error.message}`
      );
    }

    window.setTimeout(() => setFeedbackMessage(""), 4000);
  }

  return (
    <div className="app-shell">

      <header className="site-header">
        <a className="brand" href="#home" aria-label="Raksha home">
          <img
            className="brand-logo"
            src="/raksha-logo.webp"
            alt="Raksha logo"
          />

          <span>
            raksha
            <small>MOVE WITH MORE CONFIDENCE</small>
          </span>
        </a>

        <nav className="desktop-nav">
          <a className="nav-active" href="#home">Explore</a>
          <a href="#routes">Routes</a>
          <a href="#community">Community</a>
        </nav>

        <div className="header-right">
          <span className="prototype-pill">
            <span /> HACKATHON PROTOTYPE
          </span>

          <button className="menu-button" aria-label="Open menu">
            <Menu size={21} />
          </button>
        </div>
      </header>

      <main id="home">

        <section className="hero">

          <div className="hero-copy">
            <span className="hero-label">
              <Sparkles size={14} />
              A MORE THOUGHTFUL WAY TO GET THERE
            </span>

            <h1>
              Take the route
              <br />
              that <em>feels</em> safer.
            </h1>

            <p>
              Compare journeys with more than distance in mind.
              Explore route options using safety-related signals
              and community observations.
            </p>

            <div className="hero-trust">
              <span>
                <ShieldCheck size={17} />
                Safety-aware choices
              </span>

              <span>
                <Users size={17} />
                Community insights
              </span>
            </div>
          </div>

          <div className="hero-art" aria-hidden="true">
            <div className="orbit orbit-one" />
            <div className="orbit orbit-two" />

            <div className="hero-leaf">
              <Leaf size={108} strokeWidth={1.1} />
            </div>

            <div className="floating-note">
              <span className="floating-dot" />
              A little more peace of mind
            </div>

            <div className="floating-sun">
              <Sun size={25} />
            </div>
          </div>

        </section>

        <section className="workspace-grid">

          <div className="left-column">

            <SearchBar
              source={source}
              destination={destination}
              setSource={setSource}
              setDestination={setDestination}
              onSearch={handleSearch}
              loading={loading}
            />

            <button
              type="button"
              className="locate-button"
              onClick={handleUseLocation}
              style={{
                display: "inline-flex",
                alignItems: "center",
                gap: "8px",
                margin: "10px 0",
                padding: "10px 14px",
                borderRadius: "999px",
                border: "1px solid #B0E454",
                background: "transparent",
                color: "inherit",
                cursor: "pointer",
              }}
            >
              <MapPin size={16} />
              Use my current location
            </button>

            <div className="safety-note">
              <Info size={17} />

              <p>
                <strong>How Raksha thinks:</strong> route comparisons
                can consider street activity, lighting and nearby
                public places when verified data is available.
              </p>
            </div>

            <SOSButton />

          </div>

          <div className="right-column">
            <MapView
              routes={routes}
              selectedRouteId={selectedRouteId}
              userLocation={userLocation}
            />
          </div>

        </section>

        <section id="routes" className="routes-section">

          <div className="section-heading">

            <div>
              <span className="eyebrow">YOUR OPTIONS</span>
              <h2>Choose your way</h2>
              <p>Compare the trade-offs before you set off.</p>
            </div>

            <span className="route-count">
              {routes.length} ROUTES FOUND
            </span>

          </div>

          {notice && (
            <div className="notice-bar">
              <Info size={15} />
              {notice}
            </div>
          )}

          <div className="routes-grid">

            {routes.map((route) => (
              <RouteCard
                key={route.route_id}
                route={route}
                selected={selectedRouteId === route.route_id}
                onSelect={() =>
                  setSelectedRouteId(route.route_id)
                }
              />
            ))}

          </div>

        </section>

        <section id="community" className="community-section">

          <div className="community-copy">
            <span className="eyebrow">SAFER TOGETHER</span>

            <h2>
              Small observations
              <br />
              can make a difference.
            </h2>

            <p>
              Share what you noticed along the way. Community
              reports are part of the concept; reports in this
              prototype are not independently verified.
            </p>
          </div>

          <FeedbackForm
            onSubmit={handleFeedback}
            routeId={selectedRouteId}
          />

        </section>

        {feedbackMessage && (
          <div className="toast-message">
            {feedbackMessage}
          </div>
        )}

      </main>

      <footer className="site-footer">

        <span className="footer-brand">
          <img src="/raksha-logo.webp" alt="" />
          raksha
        </span>

        <span>
          Built for a safer-journey concept · Hackathon prototype
        </span>

        <a href="#home">
          <Navigation2 size={15} />
          Back to top
        </a>

      </footer>

    </div>
  );
}
