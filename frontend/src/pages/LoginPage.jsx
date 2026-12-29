import { useState } from "react";
import { Navigate, useLocation, useNavigate } from "react-router-dom";
import Logo from "../components/Logo.jsx";
import { useAuth } from "../hooks/useAuth";
import { extractError } from "../services/api";

const DEMOS = [
  { role: "ADMIN", email: "admin@smartinventory.ma" },
  { role: "MAGASINIER", email: "magasinier@smartinventory.ma" },
  { role: "GESTIONNAIRE", email: "gestionnaire@smartinventory.ma" },
];

export default function LoginPage() {
  const { login, isAuthenticated } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [email, setEmail] = useState("admin@smartinventory.ma");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  if (isAuthenticated) {
    return <Navigate to="/" replace />;
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setLoading(true);
    setError("");
    try {
      await login(email, password);
      navigate(location.state?.from?.pathname || "/", { replace: true });
    } catch (err) {
      setError(extractError(err, "Identifiants invalides."));
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="login-page">
      <section className="login-hero">
        <Logo size={64} />
        <h1>Smart Inventory</h1>
        <img className="login-hero-photo" src="/entrepot.jpg" alt="Entrepôt Smart Inventory" />
        <p>Suivez le stock, les alertes et les prévisions depuis un seul écran.</p>
        <ul>
          <li>Seuils et alertes en temps réel</li>
          <li>Mouvements tracés par utilisateur</li>
          <li>Recommandations de réapprovisionnement</li>
        </ul>
      </section>
      <form className="login-card" onSubmit={handleSubmit}>
        <h2>Connexion</h2>
        <p>Choisissez un profil de démonstration, puis saisissez le mot de passe.</p>
        <div className="role-pills">
          {DEMOS.map((demo) => (
            <button
              key={demo.role}
              type="button"
              className={email === demo.email ? "pill active" : "pill"}
              onClick={() => setEmail(demo.email)}
            >
              {demo.role}
            </button>
          ))}
        </div>
        <label>
          Email
          <input
            type="email"
            value={email}
            onChange={(event) => setEmail(event.target.value)}
            required
          />
        </label>
        <label>
          Mot de passe
          <span className="password-row">
            <input
              type={showPassword ? "text" : "password"}
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              required
            />
            <button type="button" className="text-btn" onClick={() => setShowPassword((value) => !value)}>
              {showPassword ? "Masquer" : "Voir"}
            </button>
          </span>
        </label>
        {error ? <div className="banner error">{error}</div> : null}
        <button type="submit" className="btn" disabled={loading}>
          {loading ? "Connexion..." : "Entrer dans l'entrepôt"}
        </button>
      </form>
    </div>
  );
}
