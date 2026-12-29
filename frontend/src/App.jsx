import { Navigate, Route, Routes } from "react-router-dom";
import Layout from "./components/Layout.jsx";
import ProtectedRoute from "./components/ProtectedRoute.jsx";
import AlertsPage from "./pages/AlertsPage.jsx";
import DashboardPage from "./pages/DashboardPage.jsx";
import ForecastPage from "./pages/ForecastPage.jsx";
import LoginPage from "./pages/LoginPage.jsx";
import MovementsPage from "./pages/MovementsPage.jsx";
import ProductsPage from "./pages/ProductsPage.jsx";

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route
        path="/"
        element={
          <ProtectedRoute>
            <Layout />
          </ProtectedRoute>
        }
      >
        <Route index element={<DashboardPage />} />
        <Route path="produits" element={<ProductsPage />} />
        <Route path="mouvements" element={<MovementsPage />} />
        <Route path="alertes" element={<AlertsPage />} />
        <Route
          path="previsions"
          element={
            <ProtectedRoute roles={["ADMIN", "GESTIONNAIRE"]}>
              <ForecastPage />
            </ProtectedRoute>
          }
        />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
