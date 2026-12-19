import { useState } from "react";
import { ShieldCheck, Menu, Sparkles, Navigation2, Users, Sun, Info, Leaf } from "lucide-react";
import SearchBar from "./components/SearchBar.jsx";
import MapView from "./components/Map.jsx";
import RouteCard from "./components/RouteCard.jsx";
import SOSButton from "./components/SOSButton.jsx";
import FeedbackForm from "./components/FeedbackForm.jsx";
import { getRoutes, sendFeedback } from "./api.js";
import "./App.css";

const demoRoutes = [
  {
    id: 1, name: "The brighter way", tag: "RECOMMENDED",
    safety_score: 91, distance_km: 4.2, duration_min: 16,
    factors: ["More active streets", "Near public places"],
    coordinates: [[17.4458, 78.3538], [17.4470, 78.3550], [17.4485, 78.3560], [17.4500, 78.3572]],
  },
  {
    id: 2, name: "Main road route", tag: "ALTERNATIVE",
    safety_score: 78, distance_km: 3.8, duration_min: 14,
    factors: ["Main-road segments", "Moderate activity"],
    coordinates: [[17.4458, 78.3538], [17.4465, 78.3570], [17.4485, 78.3580], [17.4500, 78.3572]],
  },
  {
    id: 3, name: "Shorter route", tag: "SHORTEST",
    safety_score: 62, distance_km: 3.1, duration_min: 12,
    factors: ["Some quieter stretches", "Fewer nearby public places"],
    coordinates: [[17.4458, 78.3538], [17.4490, 78.3530], [17.4495, 78.3550], [17.4500, 78.3572]],
  },
];

export default function App() {
  const [source, setSource] = useState("DLF Cyber City, Hyderabad");
  const [destination, setDestination] = useState("Near DLF Cyber City, Hyderabad");
  const [routes, setRoutes] = useState(demoRoutes);
  const [selectedRouteId, setSelectedRouteId] = useState(1);
  const [loading, setLoading] = useState(false);
  const [notice, setNotice] = useState("Showing illustrative demo routes near DLF Cyber City. Safety scores are not verified measurements.");
  const [feedbackMessage, setFeedbackMessage] = useState("");

  async function handleSearch(from, to) {
    setLoading(true);
    setNotice("");
    try {
      const data = await getRoutes(from, to);
      if (!Array.isArray(data.routes) || data.routes.length === 0) throw new Error("The backend returned no routes.");
      setRoutes(data.routes);
      setSelectedRouteId(data.routes[0].id);
      setNotice("Routes loaded from the backend.");
    } catch (error) {
      setRoutes(demoRoutes);
      setSelectedRouteId(demoRoutes[0].id);
      setNotice(`${error.message} Showing illustrative demo routes instead.`);
    } finally {
      setLoading(false);
    }
  }

  async function handleFeedback(data) {
    try {
      const result = await sendFeedback(data);
      setFeedbackMessage(result.status === "saved" ? "Thanks — your feedback was saved." : "Feedback submitted successfully.");
    } catch (error) {
      setFeedbackMessage(`Feedback could not be sent: ${error.message}`);
    }
    window.setTimeout(() => setFeedbackMessage(""), 4000);
  }

  return (
    <div className="app-shell">
      <header className="site-header">
        <a className="brand" href="#home" aria-label="Raksha home">
          <img className="brand-logo" src="/raksha-logo.webp" alt="Raksha logo" />
          <span>raksha<small>MOVE WITH MORE CONFIDENCE</small></span>
        </a>
        <nav className="desktop-nav">
          <a className="nav-active" href="#home">Explore</a>
          <a href="#routes">Routes</a>
          <a href="#community">Community</a>
        </nav>
        <div className="header-right"><span className="prototype-pill"><span /> HACKATHON PROTOTYPE</span><button className="menu-button" aria-label="Open menu"><Menu size={21} /></button></div>
      </header>

      <main id="home">
        <section className="hero">
          <div className="hero-copy">
            <span className="hero-label"><Sparkles size={14} /> A MORE THOUGHTFUL WAY TO GET THERE</span>
            <h1>Take the route<br />that <em>feels</em> safer.</h1>
            <p>Compare journeys with more than distance in mind. Explore route options using safety-related signals and community observations.</p>
            <div className="hero-trust"><span><ShieldCheck size={17} /> Safety-aware choices</span><span><Users size={17} /> Community insights</span></div>
          </div>
          <div className="hero-art" aria-hidden="true">
            <div className="orbit orbit-one" /><div className="orbit orbit-two" />
            <div className="hero-leaf"><Leaf size={108} strokeWidth={1.1} /></div>
            <div className="floating-note"><span className="floating-dot" /> A little more peace of mind</div>
            <div className="floating-sun"><Sun size={25} /></div>
          </div>
        </section>

        <section className="workspace-grid">
          <div className="left-column">
            <SearchBar source={source} destination={destination} setSource={setSource} setDestination={setDestination} onSearch={handleSearch} loading={loading} />
            <div className="safety-note"><Info size={17} /><p><strong>How Raksha thinks:</strong> route comparisons can consider street activity, lighting and nearby public places when verified data is available.</p></div>
            <SOSButton />
          </div>
          <div className="right-column"><MapView routes={routes} selectedRouteId={selectedRouteId} /></div>
        </section>

        <section id="routes" className="routes-section">
          <div className="section-heading">
            <div><span className="eyebrow">YOUR OPTIONS</span><h2>Choose your way</h2><p>Compare the trade-offs before you set off.</p></div>
            <span className="route-count">{routes.length} ROUTES FOUND</span>
          </div>
          {notice && <div className="notice-bar"><Info size={15} /> {notice}</div>}
          <div className="routes-grid">
            {routes.map((route) => <RouteCard key={route.id} route={route} selected={selectedRouteId === route.id} onSelect={() => setSelectedRouteId(route.id)} />)}
          </div>
        </section>

        <section id="community" className="community-section">
          <div className="community-copy"><span className="eyebrow">SAFER TOGETHER</span><h2>Small observations<br />can make a difference.</h2><p>Share what you noticed along the way. Community reports are part of the concept; reports in this prototype are not independently verified.</p></div>
          <FeedbackForm onSubmit={handleFeedback} routeId={selectedRouteId} />
        </section>
        {feedbackMessage && <div className="toast-message">{feedbackMessage}</div>}
      </main>

      <footer className="site-footer"><span className="footer-brand"><img src="/raksha-logo.webp" alt="" /> raksha</span><span>Built for a safer-journey concept · Hackathon prototype</span><a href="#home"><Navigation2 size={15} /> Back to top</a></footer>
    </div>
  );
}