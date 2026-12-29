import { useState } from "react";
import { NavLink, Outlet } from "react-router-dom";
import { useAuth } from "../hooks/useAuth";
import Logo from "./Logo.jsx";

const LINKS = [
  { to: "/", label: "Tableau de bord", icon: "▣", roles: ["ADMIN", "MAGASINIER", "GESTIONNAIRE"] },
  { to: "/produits", label: "Catalogue", icon: "▦", roles: ["ADMIN", "MAGASINIER", "GESTIONNAIRE"] },
  { to: "/mouvements", label: "Mouvements", icon: "⇄", roles: ["ADMIN", "MAGASINIER", "GESTIONNAIRE"] },
  { to: "/alertes", label: "Alertes", icon: "!", roles: ["ADMIN", "MAGASINIER", "GESTIONNAIRE"] },
  { to: "/previsions", label: "Prévisions IA", icon: "✧", roles: ["ADMIN", "GESTIONNAIRE"] },
];

export default function Layout() {
  const { user, logout } = useAuth();
  const [collapsed, setCollapsed] = useState(false);
  const [menuOpen, setMenuOpen] = useState(false);
  const links = LINKS.filter((link) => link.roles.includes(user.role));
  const initials = (user.full_name || user.email || "?").slice(0, 1).toUpperCase();

  return (
    <div className={`app-shell ${collapsed ? "is-collapsed" : ""} ${menuOpen ? "menu-open" : ""}`}>
      <aside className="sidebar">
        <div className="brand">
          <Logo />
          <div className="brand-text">
            <strong>Smart Inventory</strong>
            <span>Entrepôt intelligent</span>
          </div>
          <button
            type="button"
            className="icon-btn menu-toggle"
            aria-label="Ouvrir le menu"
            onClick={() => setMenuOpen((open) => !open)}
          >
            ☰
          </button>
        </div>
        <nav>
          {links.map((link) => (
            <NavLink
              key={link.to}
              to={link.to}
              end={link.to === "/"}
              title={link.label}
              onClick={() => setMenuOpen(false)}
            >
              <span className="nav-icon">{link.icon}</span>
              <span className="nav-label">{link.label}</span>
            </NavLink>
          ))}
        </nav>
        <div className="sidebar-footer">
          <div className="user-chip">
            <span className="avatar">{initials}</span>
            <div>
              <strong>{user.full_name || user.email}</strong>
              <span>{user.role}</span>
            </div>
          </div>
          <button type="button" className="btn ghost" onClick={logout}>
            Déconnexion
          </button>
          <button
            type="button"
            className="icon-btn collapse-btn"
            onClick={() => setCollapsed((value) => !value)}
          >
            {collapsed ? "»" : "« Réduire"}
          </button>
        </div>
      </aside>
      <main className="content">
        <Outlet />
      </main>
    </div>
  );
}
