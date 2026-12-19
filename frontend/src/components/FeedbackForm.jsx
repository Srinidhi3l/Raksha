import { useState } from "react";
import { MessageSquareText, Send } from "lucide-react";

export default function FeedbackForm({ onSubmit, routeId }) {
  const [rating, setRating] = useState("3");
  const [note, setNote] = useState("");

  function submit(event) {
    event.preventDefault();
    onSubmit({ route_id: Number(routeId), rating: Number(rating), note });
    setNote("");
  }

  return (
    <form className="feedback-panel" onSubmit={submit}>
      <div className="section-heading compact-heading">
        <span className="heading-icon"><MessageSquareText size={18} /></span>
        <div><span className="eyebrow">HELP THE COMMUNITY</span><h3>Share a route observation</h3></div>
      </div>
      <p className="form-label">Feedback for route #{routeId}</p>
      <label className="form-label" htmlFor="route-rating">How safe did this route feel?</label>
      <select id="route-rating" value={rating} onChange={(e) => setRating(e.target.value)}>
        <option value="5">5 — Very safe</option>
        <option value="4">4 — Safe</option>
        <option value="3">3 — Neutral</option>
        <option value="2">2 — Unsafe</option>
        <option value="1">1 — Very unsafe</option>
      </select>
      <label className="form-label" htmlFor="route-report">Anything others should know?</label>
      <textarea id="route-report" value={note} onChange={(e) => setNote(e.target.value)} placeholder="Describe lighting, crowds, road conditions or nearby public places..." rows="3" />
      <button className="primary-button feedback-submit" type="submit">Submit observation <Send size={16} /></button>
    </form>
  );
}