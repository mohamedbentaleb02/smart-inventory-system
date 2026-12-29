import { useMemo } from "react";
import { useNavigate } from "react-router-dom";
import DormantStockChart from "../components/charts/DormantStockChart.jsx";
import ForecastChart from "../components/charts/ForecastChart.jsx";
import MovementsChart from "../components/charts/MovementsChart.jsx";
import KpiCard from "../components/KpiCard.jsx";
import { EmptyState, ErrorState, LoadingState } from "../components/StateViews.jsx";
import { useApi } from "../hooks/useApi";
import { useAuth } from "../hooks/useAuth";
import { listAlerts } from "../services/alertService";
import { getRecommendations } from "../services/forecastService";
import { listProducts } from "../services/productService";
import { listMovements } from "../services/stockService";

function buildMovementSeries(movements) {
  const buckets = {};
  movements.forEach((movement) => {
    const date = movement.date.slice(0, 10);
    if (!buckets[date]) buckets[date] = { date, entrees: 0, sorties: 0 };
    if (movement.type === "ENTREE") buckets[date].entrees += movement.quantite;
    if (movement.type === "SORTIE") buckets[date].sorties += movement.quantite;
  });
  return Object.values(buckets).sort((a, b) => a.date.localeCompare(b.date));
}

function buildDormantStock(products, movements) {
  const cutoff = Date.now() - 30 * 24 * 60 * 60 * 1000;
  const recentSorties = new Set(
    movements
      .filter((movement) => movement.type === "SORTIE" && new Date(movement.date).getTime() >= cutoff)
      .map((movement) => movement.produit)
  );
  return products
    .filter((product) => product.quantite > 0 && !recentSorties.has(product.id))
    .slice(0, 8)
    .map((product) => ({ reference: product.reference, quantite: product.quantite }));
}

export default function DashboardPage() {
  const navigate = useNavigate();
  const { hasRole } = useAuth();
  const { data, loading, error, reload } = useApi(async () => {
    const [products, movements, alerts] = await Promise.all([
      listProducts(),
      listMovements(),
      listAlerts({ statut: "ACTIVE" }),
    ]);
    let recommendations = { results: [] };
    if (hasRole("ADMIN", "GESTIONNAIRE")) {
      try {
        recommendations = await getRecommendations();
      } catch {
        recommendations = { results: [] };
      }
    }
    return { products, movements, alerts, recommendations };
  }, [hasRole]);

  const charts = useMemo(() => {
    if (!data) return null;
    const movementSeries = buildMovementSeries(data.movements);
    const dormant = buildDormantStock(data.products, data.movements);
    const historyVsForecast = (data.recommendations.results || []).slice(0, 8).map((item) => ({
      label: item.reference,
      historique: item.stock_actuel,
      prevision: item.demande_prevue,
    }));
    return { movementSeries, dormant, historyVsForecast };
  }, [data]);

  if (loading) return <LoadingState label="Chargement du tableau de bord..." />;
  if (error) return <ErrorState message={error} onRetry={reload} />;
  if (!data || data.products.length === 0) {
    return <EmptyState title="Catalogue vide" message="Ajoutez des produits pour alimenter le tableau de bord." />;
  }

  const critical = data.products.filter((product) => product.quantite <= product.seuil_min).length;

  return (
    <section>
      <header className="page-header">
        <div>
          <p className="eyebrow">Pilotage</p>
          <h1>Tableau de bord</h1>
          <p>Cliquez une carte pour ouvrir le détail correspondant.</p>
        </div>
      </header>

      <div className="kpi-grid">
        <KpiCard icon="▦" tone="teal" label="Produits" value={data.products.length} hint="Ouvrir le catalogue" onClick={() => navigate("/produits")} />
        <KpiCard icon="!" tone="amber" label="Alertes actives" value={data.alerts.length} hint="Traiter les alertes" onClick={() => navigate("/alertes")} />
        <KpiCard icon="↓" tone="rose" label="Sous le seuil" value={critical} hint="RG2" onClick={() => navigate("/produits")} />
        <KpiCard icon="⇄" tone="ink" label="Mouvements" value={data.movements.length} hint="Voir l'historique" onClick={() => navigate("/mouvements")} />
      </div>

      <div className="chart-grid">
        {charts.movementSeries.length ? <MovementsChart data={charts.movementSeries} /> : <EmptyState title="Pas encore de mouvements" />}
        {charts.dormant.length ? <DormantStockChart data={charts.dormant} /> : <EmptyState title="Aucun stock dormant" />}
        {charts.historyVsForecast.length ? (
          <ForecastChart data={charts.historyVsForecast} />
        ) : (
          <EmptyState title="Prévisions indisponibles" message="Les prévisions IA sont réservées au gestionnaire." />
        )}
      </div>
    </section>
  );
}
