"use client";

import { useCallback, useEffect, useState } from "react";

import { apiFetch, type DocumentOut, type DocumentStatus } from "@/lib/api";

const IN_FLIGHT: DocumentStatus[] = ["uploaded", "processing"];

/** The factory's documents, refreshed every 3s while any of them is still being processed. */
export function useDocuments() {
  const [docs, setDocs] = useState<DocumentOut[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  const refresh = useCallback(async () => {
    try {
      setDocs(await apiFetch<DocumentOut[]>("/documents"));
      setError(null);
    } catch (err) {
      setError((err as Error).message);
    }
  }, []);

  useEffect(() => {
    // Initial load; setState happens after the await, not synchronously.
    // eslint-disable-next-line react-hooks/set-state-in-effect
    refresh();
  }, [refresh]);

  const pending = docs?.some((d) => IN_FLIGHT.includes(d.status)) ?? false;
  useEffect(() => {
    if (!pending) return;
    const id = setInterval(refresh, 3000);
    return () => clearInterval(id);
  }, [pending, refresh]);

  return { docs, error, refresh };
}
