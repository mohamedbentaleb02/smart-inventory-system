export default function KpiCard({ label, value, hint, tone = "teal", icon, onClick }) {
  return (
    <button type="button" className={`kpi-card tone-${tone}`} onClick={onClick}>
      <span className="kpi-icon" aria-hidden="true">{icon}</span>
      <span className="kpi-copy">
        <span>{label}</span>
        <strong>{value}</strong>
        {hint ? <small>{hint}</small> : null}
      </span>
    </button>
  );
}
