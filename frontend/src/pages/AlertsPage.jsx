import { EmptyState, ErrorState, LoadingState } from "../components/StateViews.jsx";
import { useApi } from "../hooks/useApi";
import { useAuth } from "../hooks/useAuth";
import { listAlerts, treatAlert } from "../services/alertService";
import { extractError } from "../services/api";
import { useState } from "react";

export default function AlertsPage() {
  const { hasRole } = useAuth();
  const canTreat = hasRole("ADMIN", "GESTIONNAIRE");
  const [filter, setFilter] = useState("ACTIVE");
  const [actionError, setActionError] = useState("");
  const { data, loading, error, reload } = useApi(() => listAlerts(), []);

  async function handleTreat(id) {
    setActionError("");
    try {
      await treatAlert(id);
      reload();
    } catch (err) {
      setActionError(extractError(err, "Impossible de traiter l'alerte."));
    }
  }

  return (
    <section>
      <header className="page-header">
        <div>
          <p className="eyebrow">RG2</p>
          <h1>Alertes</h1>
          <p>Filtrez les alertes actives ou déjà traitées.</p>
        </div>
      </header>

      <div className="role-pills">
        {["ACTIVE", "TRAITEE", "TOUTES"].map((statut) => (
          <button key={statut} type="button" className={filter === statut ? "pill active" : "pill"} onClick={() => setFilter(statut)}>
            {statut === "TOUTES" ? "Toutes" : statut === "ACTIVE" ? "Actives" : "Traitées"}
          </button>
        ))}
      </div>

      {actionError ? <div className="banner error">{actionError}</div> : null}
      {loading ? <LoadingState /> : null}
      {error ? <ErrorState message={error} onRetry={reload} /> : null}
      {!loading && !error && data?.length === 0 ? <EmptyState title="Aucune alerte" /> : null}

      {!loading && !error && data?.length > 0 ? (
        <div className="card-list">
          {data.filter((alert) => filter === "TOUTES" || alert.statut === filter).map((alert) => (
            <article key={alert.id} className={`panel ${alert.statut === "ACTIVE" ? "alert-active" : ""}`}>
              <div>
                <strong>{alert.produit_reference}</strong> — {alert.produit_nom}
                <p>{alert.message}</p>
                <small>
                  Stock {alert.quantite} / seuil {alert.seuil_min} · {alert.statut}
                </small>
              </div>
              {canTreat && alert.statut === "ACTIVE" ? (
                <button type="button" className="btn" onClick={() => handleTreat(alert.id)}>
                  Marquer traitée
                </button>
              ) : null}
            </article>
          ))}
        </div>
      ) : null}
    </section>
  );
}
