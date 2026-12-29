import api, { unwrapList } from "./api";

export async function listAlerts(params = {}) {
  const { data } = await api.get("/alerts/", { params });
  return unwrapList(data);
}

export async function treatAlert(alertId) {
  const { data } = await api.post(`/alerts/${alertId}/traiter/`);
  return data;
}
