export const API_URL = (process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000").replace(/\/$/, "");
export const API_BASE = `${API_URL}/api/v1`;

export class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message);
  }
}

/** Fetch JSON from the Vestiq API. Throws ApiError on non-2xx responses. */
export async function apiFetch<T>(path: string, init: RequestInit = {}): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, init);
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const body = await res.json();
      if (typeof body?.detail === "string") detail = body.detail;
    } catch {
      // non-JSON error body
    }
    throw new ApiError(res.status, detail);
  }
  return res.status === 204 ? (undefined as T) : res.json();
}

export type HealthResponse = {
  status: "ok" | "degraded";
  service: string;
  checks: Record<string, "ok" | "unavailable">;
};

export const DOCUMENT_TYPES = [
  { value: "utility_bill", label: "Utility bill (electricity / water)" },
  { value: "fuel_receipt", label: "Fuel receipt" },
  { value: "fabric_invoice", label: "Fabric invoice" },
  { value: "certificate", label: "Certificate (GRS, OEKO-TEX…)" },
  { value: "water_report", label: "Water / wastewater report" },
  { value: "spreadsheet", label: "Spreadsheet" },
  { value: "other", label: "Other" },
] as const;

export type DocumentType = (typeof DOCUMENT_TYPES)[number]["value"];
export type DocumentStatus = "uploaded" | "processing" | "needs_review" | "verified" | "failed";

export type DocumentOut = {
  id: string;
  original_filename: string;
  content_type: string;
  size_bytes: number;
  sha256: string;
  doc_type: DocumentType;
  status: DocumentStatus;
  error_message: string | null;
  created_at: string;
};
