import { useCallback, useEffect, useState } from "react";
import { extractError } from "../services/api";

export function useApi(loader, deps = []) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const reload = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const result = await loader();
      setData(result);
    } catch (err) {
      setError(extractError(err, "Impossible de charger les données."));
      setData(null);
    } finally {
      setLoading(false);
    }
  }, deps);

  useEffect(() => {
    reload();
  }, [reload]);

  const isEmpty = !loading && !error && (
    data == null ||
    (Array.isArray(data) && data.length === 0) ||
    (Array.isArray(data?.results) && data.results.length === 0)
  );

  return { data, loading, error, isEmpty, reload, setData };
}
