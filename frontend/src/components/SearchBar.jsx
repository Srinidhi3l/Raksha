import { ArrowRight, MapPin, Navigation } from "lucide-react";

export default function SearchBar({ source, destination, setSource, setDestination, onSearch, loading }) {
  function submit(event) {
    event.preventDefault();
    onSearch(source, destination);
  }

  return (
    <form className="search-panel" onSubmit={submit}>
      <div className="search-heading">
        <div>
          <span className="eyebrow">PLAN YOUR JOURNEY</span>
          <h2>Where are you headed?</h2>
        </div>
        <span className="search-icon"><Navigation size={19} /></span>
      </div>
      <label className="location-field">
        <span className="field-marker start-marker"><MapPin size={17} /></span>
        <span className="field-content">
          <span className="field-label">STARTING POINT</span>
          <input value={source} onChange={(e) => setSource(e.target.value)} placeholder="Enter starting location" required />
        </span>
      </label>
      <div className="field-connector" />
      <label className="location-field">
        <span className="field-marker end-marker"><MapPin size={17} /></span>
        <span className="field-content">
          <span className="field-label">DESTINATION</span>
          <input value={destination} onChange={(e) => setDestination(e.target.value)} placeholder="Where do you want to go?" required />
        </span>
      </label>
      <button className="primary-button search-submit" type="submit" disabled={loading}>
        {loading ? "Finding routes..." : "Find safer routes"} <ArrowRight size={18} />
      </button>
      <p className="privacy-note">Your journey, with safety in mind.</p>
    </form>
  );
}
