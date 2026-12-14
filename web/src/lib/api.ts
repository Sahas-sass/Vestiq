/** Empty means "this site": next.config.ts forwards /api/v1 to the API. */
const API_URL = (process.env.NEXT_PUBLIC_API_URL ?? "").replace(/\/$/, "");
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

/** Call the Vestiq API, sending the stored token. Throws ApiError on non-2xx. */
async function request(path: string, init: RequestInit = {}): Promise<Response> {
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
      else if (body?.detail?.[0]?.msg) detail = body.detail[0].msg.replace(/^Value error, /, "");
    } catch {
      // non-JSON error body
    }
    throw new ApiError(res.status, detail);
  }
  return res;
}

export async function apiFetch<T>(path: string, init?: RequestInit): Promise<T> {
  return (await request(path, init)).json();
}

export async function apiPost<T>(path: string, body: unknown): Promise<T> {
  return apiFetch<T>(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
}

/** Download a protected file. A plain link cannot send the token. */
export async function apiBlob(path: string): Promise<Blob> {
  return (await request(path)).blob();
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
  extraction_method: "ai" | "offline" | null;
  verified_at: string | null;
  created_at: string;
};

export type FieldOut = {
  name: string;
  label: string;
  kind: "text" | "number" | "date";
  unit: string | null;
  required: boolean;
  value: string | null;
  confidence: number;
  low_confidence: boolean;
};

export type DocumentDetail = DocumentOut & { fields: FieldOut[] };

export type EmissionFactor = {
  id: string;
  label: string;
  unit: string;
  kg_co2e_per_unit: string;
  source: string;
  url: string;
};

/** Tonnes CO2e. `month` is the first day of the month, e.g. "2026-11-01". */
export type MonthlyEmissions = { month: string; scope2: number; scope3: number };

export type EmissionsOut = {
  months: MonthlyEmissions[];
  factors: { version: string; notes: string; factors: EmissionFactor[] };
};

export type ReadinessCheck = {
  id: string;
  title: string;
  reference: string;
  severity: "critical" | "high" | "medium" | "low";
  passed: boolean;
  detail: string;
  fix: string | null;
};

export type ReadinessOut = { score: number; checks: ReadinessCheck[] };

export type LedgerCheck = { valid: boolean; entries: number; problem: string | null };

export type PassportOut = {
  id: string;
  product_name: string;
  sku: string;
  gtin: string | null;
  batch_number: string;
  quantity: number;
  created_at: string;
};

export type PublicPassport = {
  id: string;
  data_hash: string;
  verified: boolean;
  ledger_entries: number;
  data: {
    issued_at: string;
    product: { name: string; sku: string; gtin: string | null; batch: string; quantity: number };
    factory: { name: string; city: string | null; country: string };
    materials: { name: string; percent: number; recycled: boolean }[];
    fabric_origin: string | null;
    certificate: { number: string; standard: string; holder: string; valid_until: string } | null;
    emissions: {
      scope2_kg: number;
      scope3_kg: number;
      per_item_kg: number;
      month: string;
      electricity_share_percent: number;
      coverage: string;
      factors: { label: string; kg_co2e: string; unit: string; source: string; url: string }[];
    };
    evidence: { type: DocumentType; sha256: string; ledger_hash: string }[];
  };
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
