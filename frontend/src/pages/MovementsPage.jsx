import { useState } from "react";
import { EmptyState, ErrorState, LoadingState } from "../components/StateViews.jsx";
import { useApi } from "../hooks/useApi";
import { extractError } from "../services/api";
import { listProducts } from "../services/productService";
import { createMovement, listMovements } from "../services/stockService";

const INITIAL_FORM = { produit: "", type: "SORTIE", quantite: 1, commentaire: "" };

export default function MovementsPage() {
  const [form, setForm] = useState(INITIAL_FORM);
  const [filter, setFilter] = useState("TOUS");
  const [formError, setFormError] = useState("");
  const [success, setSuccess] = useState("");
  const movementsApi = useApi(() => listMovements(), []);
  const productsApi = useApi(() => listProducts(), []);

  async function handleSubmit(event) {
    event.preventDefault();
    setFormError("");
    setSuccess("");
    try {
      await createMovement({
        ...form,
        produit: Number(form.produit),
        quantite: Number(form.quantite),
      });
      setSuccess("Mouvement enregistré.");
      setForm(INITIAL_FORM);
      movementsApi.reload();
      productsApi.reload();
    } catch (err) {
      const message = extractError(err, "Impossible d'enregistrer le mouvement.");
      setFormError(
        message.includes("RG1") || message.toLowerCase().includes("stock insuffisant")
          ? `RG1 — ${message}`
          : message
      );
    }
  }

  return (
    <section>
      <header className="page-header">
        <div>
          <p className="eyebrow">Traçabilité</p>
          <h1>Mouvements de stock</h1>
          <p>Filtrez le journal et ajustez la quantité avec les boutons + et −.</p>
        </div>
      </header>

      <form className="panel form-grid" onSubmit={handleSubmit}>
        <label>
          Produit
          <select
            value={form.produit}
            onChange={(event) => setForm({ ...form, produit: event.target.value })}
            required
          >
            <option value="">Sélectionner</option>
            {(productsApi.data || []).map((product) => (
              <option key={product.id} value={product.id}>
                {product.reference} — {product.nom} ({product.quantite})
              </option>
            ))}
          </select>
        </label>
        <label>
          Type
          <select value={form.type} onChange={(event) => setForm({ ...form, type: event.target.value })}>
            <option value="ENTREE">Entrée</option>
            <option value="SORTIE">Sortie</option>
            <option value="TRANSFERT">Transfert</option>
          </select>
        </label>
        <label>
          Quantité
          <span className="stepper">
            <button type="button" onClick={() => setForm({ ...form, quantite: Math.max(1, Number(form.quantite) - 1) })}>−</button>
            <input
              type="number"
              min="1"
              value={form.quantite}
              onChange={(event) => setForm({ ...form, quantite: event.target.value })}
              required
            />
            <button type="button" onClick={() => setForm({ ...form, quantite: Number(form.quantite) + 1 })}>+</button>
          </span>
        </label>
        <label>
          Commentaire
          <input
            value={form.commentaire}
            onChange={(event) => setForm({ ...form, commentaire: event.target.value })}
          />
        </label>
        <button type="submit" className="btn">Enregistrer</button>
      </form>

      <div className="role-pills">
        {["TOUS", "ENTREE", "SORTIE", "TRANSFERT"].map((type) => (
          <button key={type} type="button" className={filter === type ? "pill active" : "pill"} onClick={() => setFilter(type)}>
            {type === "TOUS" ? "Tous" : type}
          </button>
        ))}
      </div>

      {formError ? <div className="banner error">{formError}</div> : null}
      {success ? <div className="banner success">{success}</div> : null}

      {movementsApi.loading ? <LoadingState /> : null}
      {movementsApi.error ? <ErrorState message={movementsApi.error} onRetry={movementsApi.reload} /> : null}
      {!movementsApi.loading && !movementsApi.error && movementsApi.data?.length === 0 ? (
        <EmptyState title="Aucun mouvement" />
      ) : null}

      {!movementsApi.loading && !movementsApi.error && movementsApi.data?.length > 0 ? (
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Date</th>
                <th>Produit</th>
                <th>Type</th>
                <th>Quantité</th>
                <th>Utilisateur</th>
              </tr>
            </thead>
            <tbody>
              {movementsApi.data.filter((movement) => filter === "TOUS" || movement.type === filter).map((movement) => (
                <tr key={movement.id}>
                  <td>{new Date(movement.date).toLocaleString("fr-FR")}</td>
                  <td>{movement.produit_reference}</td>
                  <td>{movement.type}</td>
                  <td>{movement.quantite}</td>
                  <td>{movement.utilisateur_email}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : null}
    </section>
  );
}
