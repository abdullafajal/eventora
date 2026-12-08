"use client";

import { useCallback, useEffect, useState } from "react";
import { api, messageOf } from "@/lib/api";

/** Load data for a screen, with loading and error states and manual reload. */
export function useApi<T>(path: string) {
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const [version, setVersion] = useState(0);

  useEffect(() => {
    let current = true; // Ignore answers that arrive after a newer request.
    api
      .get<T>(path)
      .then((result) => {
        if (!current) return;
        setData(result);
        setError("");
      })
      .catch((reason) => current && setError(messageOf(reason)))
      .finally(() => current && setLoading(false));
    return () => {
      current = false;
    };
  }, [path, version]);

  const reload = useCallback(() => setVersion((value) => value + 1), []);
  return { data, error, loading, reload };
}
