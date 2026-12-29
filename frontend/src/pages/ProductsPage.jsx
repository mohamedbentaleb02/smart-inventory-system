import { useState } from "react";
import { EmptyState, ErrorState, LoadingState } from "../components/StateViews.jsx";
import { useApi } from "../hooks/useApi";
import { useAuth } from "../hooks/useAuth";
import { extractError } from "../services/api";
import { importProductsCsv, listProducts } from "../services/productService";

export default function ProductsPage() {
  const { hasRole } = useAuth();
  const canWrite = hasRole("ADMIN", "GESTIONNAIRE");
  const [search, setSearch] = useState("");
  const [view, setView] = useState("cards");
  const [selectedId, setSelectedId] = useState(null);
  const [importMessage, setImportMessage] = useState("");
  const [importError, setImportError] = useState("");
  const { data, loading, error, reload } = useApi(() => listProducts({ search }), [search]);

  async function handleImport(event) {
    const file = event.target.files?.[0];
    if (!file) return;
    setImportError("");
    setImportMessage("");
    try {
      const result = await importProductsCsv(file);
      setImportMessage(`Import terminé : ${result.created} créés, ${result.updated} mis à jour.`);
      reload();
    } catch (err) {
      setImportError(extractError(err, "Import CSV impossible."));
    } finally {
      event.target.value = "";
    }
  }

  return (
    <section>
      <header className="page-header">
        <div>
          <p className="eyebrow">Référentiel</p>
          <h1>Catalogue produits</h1>
          <p>Cliquez un article pour voir son niveau de stock.</p>
        </div>
        {canWrite ? (
          <label className="btn">
            Importer CSV
            <input type="file" accept=".csv" hidden onChange={handleImport} />
          </label>
        ) : null}
      </header>

      <div className="toolbar">
        <input
          type="search"
          placeholder="Rechercher par nom ou référence"
          value={search}
          onChange={(event) => setSearch(event.target.value)}
        />
        <div className="role-pills">
          <button type="button" className={view === "cards" ? "pill active" : "pill"} onClick={() => setView("cards")}>
            Cartes
          </button>
          <button type="button" className={view === "table" ? "pill active" : "pill"} onClick={() => setView("table")}>
            Tableau
          </button>
        </div>
      </div>

      {importMessage ? <div className="banner success">{importMessage}</div> : null}
      {importError ? <div className="banner error">{importError}</div> : null}
      {loading ? <LoadingState /> : null}
      {error ? <ErrorState message={error} onRetry={reload} /> : null}
      {!loading && !error && data?.length === 0 ? <EmptyState title="Aucun produit" /> : null}

      {!loading && !error && data?.length > 0 && view === "cards" ? (
        <div className="product-grid">
          {data.map((product) => {
            const selected = selectedId === product.id;
            const ratio = Math.min(100, (product.quantite / Math.max(product.seuil_min * 2, 1)) * 100);
            return (
              <button
                key={product.id}
                type="button"
                className={`product-card ${selected ? "is-open" : ""} ${product.est_sous_seuil ? "is-low" : ""}`}
                onClick={() => setSelectedId(selected ? null : product.id)}
              >
                <span className="ref">{product.reference}</span>
                <strong>{product.nom}</strong>
                <span className="stock-bar"><span style={{ width: `${ratio}%` }} /></span>
                <small>{product.quantite} en stock · seuil {product.seuil_min}</small>
                {selected ? (
                  <span className="product-detail">
                    {product.categorie_detail?.nom} · {product.prix} MAD
                    <br />
                    {product.fournisseur_detail?.nom || "Fournisseur non renseigné"}
                  </span>
                ) : null}
              </button>
            );
          })}
        </div>
      ) : null}

      {!loading && !error && data?.length > 0 && view === "table" ? (
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Référence</th>
                <th>Nom</th>
                <th>Prix</th>
                <th>Stock</th>
                <th>Seuil</th>
                <th>Catégorie</th>
              </tr>
            </thead>
            <tbody>
              {data.map((product) => (
                <tr key={product.id} className={product.est_sous_seuil ? "row-alert" : ""}>
                  <td>{product.reference}</td>
                  <td>{product.nom}</td>
                  <td>{product.prix}</td>
                  <td>{product.quantite}</td>
                  <td>{product.seuil_min}</td>
                  <td>{product.categorie_detail?.nom}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : null}
    </section>
  );
}
