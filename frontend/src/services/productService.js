import api, { unwrapList } from "./api";

export async function listProducts(params = {}) {
  const { data } = await api.get("/products/", { params });
  return unwrapList(data);
}

export async function importProductsCsv(file) {
  const form = new FormData();
  form.append("file", file);
  const { data } = await api.post("/products/import-csv/", form, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return data;
}
