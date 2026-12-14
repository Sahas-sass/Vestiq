"use client";

import { useCallback, useEffect, useState } from "react";

import { apiFetch } from "@/lib/api";

/** Load JSON from the API when the component mounts. Pass null to skip. */
export function useApi<T>(path: string | null) {
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState<string | null>(null);

  const refresh = useCallback(async () => {
    if (path === null) return;
    try {
      setData(await apiFetch<T>(path));
      setError(null);
    } catch (err) {
      setError((err as Error).message);
    }
  }, [path]);

  useEffect(() => {
    // Initial load; setState happens after the await, not synchronously.
    // eslint-disable-next-line react-hooks/set-state-in-effect
    refresh();
  }, [refresh]);

  return { data, setData, error, refresh };
}
