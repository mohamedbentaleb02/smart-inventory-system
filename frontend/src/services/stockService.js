import api, { unwrapList } from "./api";

export async function listMovements(params = {}) {
  const { data } = await api.get("/stock/movements/", { params });
  return unwrapList(data);
}

export async function createMovement(payload) {
  const { data } = await api.post("/stock/movements/", payload);
  return data;
}

export async function listOrders(params = {}) {
  const { data } = await api.get("/stock/orders/", { params });
  return unwrapList(data);
}

export async function validateOrder(orderId) {
  const { data } = await api.post(`/stock/orders/${orderId}/validate/`);
  return data;
}
