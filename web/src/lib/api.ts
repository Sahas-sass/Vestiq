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

const TOKEN_KEY = "vestiq.token";

export const tokenStore = {
  get: (): string | null =>
    typeof window === "undefined" ? null : window.localStorage.getItem(TOKEN_KEY),
  set: (token: string) => window.localStorage.setItem(TOKEN_KEY, token),
  clear: () => window.localStorage.removeItem(TOKEN_KEY),
};

/** Called when the API rejects the stored token (set by AuthProvider). */
let onUnauthorized: (() => void) | null = null;
export function setUnauthorizedHandler(handler: (() => void) | null) {
  onUnauthorized = handler;
}

/** Fetch JSON from the Vestiq API, sending the stored token. Throws ApiError on non-2xx. */
export async function apiFetch<T>(path: string, init: RequestInit = {}): Promise<T> {
  const headers = new Headers(init.headers);
  const token = tokenStore.get();
  if (token && !headers.has("Authorization")) headers.set("Authorization", `Bearer ${token}`);

  const res = await fetch(`${API_BASE}${path}`, { ...init, headers });
  if (res.status === 401 && token && !path.startsWith("/auth/login")) {
    tokenStore.clear();
    onUnauthorized?.();
  }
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
export const TYPE_LABEL = Object.fromEntries(
  DOCUMENT_TYPES.map((t) => [t.value, t.label]),
) as Record<DocumentType, string>;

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

export type TokenOut = { access_token: string; token_type: "bearer" };

export type UserOut = {
  id: string;
  email: string;
  full_name: string;
  role: "owner" | "manager" | "supplier" | "buyer_viewer";
  tenant: { id: string; name: string; country: string; city: string | null; tier: string };
};

export type RegisterIn = {
  company_name: string;
  full_name: string;
  email: string;
  password: string;
  city?: string;
};
