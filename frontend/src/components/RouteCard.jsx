
import { ArrowUpRight, Clock3, Route as RouteIcon, ShieldCheck } from "lucide-react";

export default function RouteCard({ route, selected, onSelect }) {
  return (
    <article className={`route-card ${selected ? "route-card-selected" : ""}`}>
      <div className="route-card-head">
        <div>
          <span className="route-kicker">{route.tag}</span>
          <h3>{route.name}</h3>
        </div>
        <div className="score-ring"><strong>{route.safety_score}</strong><span>/100</span></div>
      </div>
      <div className="score-track"><span style={{ width: `${route.safety_score}%` }} /></div>
      <div className="route-metrics">
        <span><RouteIcon size={15} /> {route.distance_km} km</span>
        <span><Clock3 size={15} /> {route.duration_min} min</span>
        <span><ShieldCheck size={15} /> Safety score</span>
      </div>
      <ul className="factor-list">
        {(route.factors || []).map((factor) => <li key={factor}>{factor}</li>)}
      </ul>
      <button className={selected ? "secondary-button selected-button" : "secondary-button"} onClick={onSelect} type="button">
        {selected ? "Selected route" : "Choose this route"} <ArrowUpRight size={16} />
      </button>
    </article>
  );
}
