export function LoadingState({ label = "Chargement..." }) {
  return (
    <div className="state-box">
      <div className="spinner" />
      <p>{label}</p>
    </div>
  );
}

export function ErrorState({ message, onRetry }) {
  return (
    <div className="state-box error">
      <h3>Erreur</h3>
      <p>{message}</p>
      {onRetry ? (
        <button type="button" className="btn" onClick={onRetry}>
          Réessayer
        </button>
      ) : null}
    </div>
  );
}

export function EmptyState({ title = "Aucune donnée", message }) {
  return (
    <div className="state-box empty">
      <h3>{title}</h3>
      <p>{message || "Aucun élément à afficher pour le moment."}</p>
    </div>
  );
}
