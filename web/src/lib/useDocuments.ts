"use client";

import { useEffect } from "react";

import type { DocumentOut, DocumentStatus } from "@/lib/api";
import { useApi } from "@/lib/useApi";

const IN_FLIGHT: DocumentStatus[] = ["uploaded", "processing"];

/** Call `refresh` every 1.5s while a document is still being read. */
export function usePolling(docs: DocumentOut[], refresh: () => void) {
  const pending = docs.some((d) => IN_FLIGHT.includes(d.status));
  useEffect(() => {
    if (!pending) return;
    const id = setInterval(refresh, 1500);
    return () => clearInterval(id);
  }, [pending, refresh]);
}

export function useDocuments() {
  const { data: docs, error, refresh } = useApi<DocumentOut[]>("/documents");
  usePolling(docs ?? [], refresh);
  return { docs, error, refresh };
}
