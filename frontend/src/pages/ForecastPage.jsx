import { Fragment, useState } from "react";
import ForecastChart from "../components/charts/ForecastChart.jsx";
import { EmptyState, ErrorState, LoadingState } from "../components/StateViews.jsx";
import { useApi } from "../hooks/useApi";
import { getRecommendations } from "../services/forecastService";

export default function ForecastPage() {
  const [frequence, setFrequence] = useState("W");
  const [openRef, setOpenRef] = useState(null);
  const { data, loading, error, reload } = useApi(() => getRecommendations(frequence), [frequence]);

  if (loading) return <LoadingState label="Calcul des prévisions IA..." />;
  if (error) return <ErrorState message={error} onRetry={reload} />;
  if (!data?.results?.length) return <EmptyState title="Aucune prévision" />;

  const chartData = data.results.map((item) => ({
    label: item.reference,
    historique: item.stock_actuel,
    prevision: item.demande_prevue,
  }));

  return (
    <section>
      <header className="page-header">
        <div>
          <p className="eyebrow">RG7</p>
          <h1>Prévisions IA</h1>
          <p>{data.rg7}</p>
        </div>
        <div className="role-pills">
          <button type="button" className={frequence === "W" ? "pill active" : "pill"} onClick={() => setFrequence("W")}>
            Semaine
          </button>
          <button type="button" className={frequence === "M" ? "pill active" : "pill"} onClick={() => setFrequence("M")}>
            Mois
          </button>
        </div>
      </header>

      <ForecastChart data={chartData} />

      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Produit</th>
              <th>Stock</th>
              <th>Demande prévue</th>
              <th>Qté recommandée</th>
              <th>Modèle</th>
              <th>MAPE / RMSE</th>
            </tr>
          </thead>
          <tbody>
            {data.results.map((item) => {
              const best = item.metriques?.[item.meilleur_modele] || {};
              const open = openRef === item.reference;
              return (
                <Fragment key={item.reference}>
                  <tr className="clickable" onClick={() => setOpenRef(open ? null : item.reference)}>
                    <td>{item.reference}</td>
                    <td>{item.stock_actuel}</td>
                    <td>{item.demande_prevue}</td>
                    <td>{item.quantite_recommandee}</td>
                    <td>{item.meilleur_modele}</td>
                    <td>
                      {best.mape ?? "n/a"} / {best.rmse ?? "n/a"}
                    </td>
                  </tr>
                  {open ? (
                    <tr>
                      <td colSpan="6">
                        {Object.entries(item.metriques || {}).map(([name, scores]) => (
                          <span key={name} className="metric-chip">
                            {name} · MAPE {scores.mape ?? "n/a"} · RMSE {scores.rmse ?? "n/a"}
                          </span>
                        ))}
                      </td>
                    </tr>
                  ) : null}
                </Fragment>
              );
            })}
          </tbody>
        </table>
      </div>
    </section>
  );
}
