import api, { unwrapList } from "./api";

export async function listForecasts(params = {}) {
  const { data } = await api.get("/forecast/", { params });
  return unwrapList(data);
}

export async function getRecommendations(frequence = "W") {
  const { data } = await api.get("/forecast/recommendations/", {
    params: { frequence },
  });
  return data;
}
