"use client";

import { useCallback, useEffect, useRef, useState } from "react";

import { useAuth } from "@/components/AuthProvider";
import {
  API_BASE,
  ApiError,
  apiFetch,
  DOCUMENT_TYPES,
  type DocumentOut,
  type DocumentStatus,
  type DocumentType,
} from "@/lib/api";

const ACCEPT = ".pdf,.png,.jpg,.jpeg,.webp,.csv,.xls,.xlsx";
const IN_FLIGHT: DocumentStatus[] = ["uploaded", "processing"];

export function DocumentsManager() {
  const { user } = useAuth();
  const canUpload = user !== null && user.role !== "buyer_viewer";
  const [docs, setDocs] = useState<DocumentOut[] | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);

  const refresh = useCallback(async () => {
    try {
      setDocs(await apiFetch<DocumentOut[]>("/documents"));
      setLoadError(null);
    } catch (err) {
      setLoadError((err as Error).message);
    }
  }, []);

  useEffect(() => {
    // Initial load; setState happens after the await, not synchronously.
    // eslint-disable-next-line react-hooks/set-state-in-effect
    refresh();
  }, [refresh]);

  // Poll while any document is still being processed by the worker.
  const pending = docs?.some((d) => IN_FLIGHT.includes(d.status)) ?? false;
  useEffect(() => {
    if (!pending) return;
    const id = setInterval(refresh, 3000);
    return () => clearInterval(id);
  }, [pending, refresh]);

  return (
    <div className="space-y-8">
      {canUpload ? (
        <UploadForm onUploaded={refresh} />
      ) : (
        <p className="rounded-xl border border-stone-200 bg-white px-5 py-4 text-sm text-stone-600">
          You have read-only access to documents for this factory.
        </p>
      )}
      <section>
        <h2 className="mb-3 text-sm font-semibold tracking-wide text-stone-500 uppercase">
          Uploaded documents
        </h2>
        {loadError && <p className="text-red-700">Could not load documents: {loadError}</p>}
        {!loadError && docs === null && <p className="text-stone-500">Loading…</p>}
        {docs && docs.length === 0 && (
          <p className="text-stone-500">
            {canUpload ? "No documents yet. Upload your first bill above." : "No documents yet."}
          </p>
        )}
        {docs && docs.length > 0 && <DocumentsTable docs={docs} />}
      </section>
    </div>
  );
}

function UploadForm({ onUploaded }: { onUploaded: () => void }) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [file, setFile] = useState<File | null>(null);
  const [docType, setDocType] = useState<DocumentType>("utility_bill");
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState<{ ok: boolean; text: string } | null>(null);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!file) return;
    setBusy(true);
    setMessage(null);
    const body = new FormData();
    body.append("file", file);
    body.append("doc_type", docType);
    try {
      const doc = await apiFetch<DocumentOut>("/documents", { method: "POST", body });
      setMessage({ ok: true, text: `Uploaded ${doc.original_filename}.` });
      setFile(null);
      if (inputRef.current) inputRef.current.value = "";
      onUploaded();
    } catch (err) {
      const text = err instanceof ApiError ? err.message : `Upload failed (${API_BASE} unreachable).`;
      setMessage({ ok: false, text });
    } finally {
      setBusy(false);
    }
  }

  return (
    <form
      onSubmit={handleSubmit}
      className="flex flex-col gap-4 rounded-xl border border-stone-200 bg-white p-5 sm:flex-row sm:items-end"
    >
      <label className="flex flex-1 flex-col gap-1 text-sm">
        <span className="font-medium">File</span>
        <input
          ref={inputRef}
          type="file"
          accept={ACCEPT}
          onChange={(e) => setFile(e.target.files?.[0] ?? null)}
          className="rounded-md border border-stone-300 px-3 py-2 file:mr-3 file:rounded file:border-0 file:bg-stone-100 file:px-2 file:py-1"
        />
      </label>
      <label className="flex flex-col gap-1 text-sm">
        <span className="font-medium">Type</span>
        <select
          value={docType}
          onChange={(e) => setDocType(e.target.value as DocumentType)}
          className="rounded-md border border-stone-300 bg-white px-3 py-2"
        >
          {DOCUMENT_TYPES.map((t) => (
            <option key={t.value} value={t.value}>
              {t.label}
            </option>
          ))}
        </select>
      </label>
      <button
        type="submit"
        disabled={!file || busy}
        className="rounded-md bg-emerald-700 px-4 py-2 text-sm font-medium text-white hover:bg-emerald-800 disabled:cursor-not-allowed disabled:opacity-50"
      >
        {busy ? "Uploading…" : "Upload"}
      </button>
      {message && (
        <p className={`text-sm sm:basis-full ${message.ok ? "text-emerald-700" : "text-red-700"}`}>
          {message.text}
        </p>
      )}
    </form>
  );
}

const STATUS_STYLE: Record<DocumentStatus, string> = {
  uploaded: "bg-stone-100 text-stone-700",
  processing: "bg-amber-100 text-amber-800",
  needs_review: "bg-sky-100 text-sky-800",
  verified: "bg-emerald-100 text-emerald-800",
  failed: "bg-red-100 text-red-800",
};

const TYPE_LABEL = Object.fromEntries(DOCUMENT_TYPES.map((t) => [t.value, t.label]));

function DocumentsTable({ docs }: { docs: DocumentOut[] }) {
  return (
    <div className="overflow-x-auto rounded-xl border border-stone-200 bg-white">
      <table className="w-full text-left text-sm">
        <thead className="border-b border-stone-200 text-stone-500">
          <tr>
            <th className="px-4 py-3 font-medium">File</th>
            <th className="px-4 py-3 font-medium">Type</th>
            <th className="px-4 py-3 font-medium">Size</th>
            <th className="px-4 py-3 font-medium">SHA-256</th>
            <th className="px-4 py-3 font-medium">Status</th>
            <th className="px-4 py-3 font-medium">Uploaded</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-stone-100">
          {docs.map((d) => (
            <tr key={d.id}>
              <td className="px-4 py-3 font-medium">{d.original_filename}</td>
              <td className="px-4 py-3 text-stone-600">{TYPE_LABEL[d.doc_type] ?? d.doc_type}</td>
              <td className="px-4 py-3 text-stone-600 tabular-nums">{formatSize(d.size_bytes)}</td>
              <td className="px-4 py-3 font-mono text-xs text-stone-500" title={d.sha256}>
                {d.sha256.slice(0, 12)}…
              </td>
              <td className="px-4 py-3">
                <span className={`rounded-full px-2 py-0.5 text-xs font-medium ${STATUS_STYLE[d.status]}`}>
                  {d.status.replace("_", " ")}
                </span>
              </td>
              <td className="px-4 py-3 text-stone-600">
                {new Date(d.created_at).toLocaleString()}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function formatSize(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}
