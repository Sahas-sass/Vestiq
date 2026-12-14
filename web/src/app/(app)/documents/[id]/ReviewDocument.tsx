"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useMemo, useState } from "react";

import { useAuth } from "@/components/AuthProvider";
import { Card, StatusLabel } from "@/components/ui";
import {
  apiFetch,
  apiPost,
  DOCUMENT_TYPES,
  type DocumentDetail,
  type DocumentType,
  type FieldOut,
  type ReadinessOut,
  TYPE_LABEL,
} from "@/lib/api";
import { useApi } from "@/lib/useApi";
import { usePolling } from "@/lib/useDocuments";

import { FilePreview } from "./FilePreview";

const METHOD_LABEL = { ai: "Read by AI", offline: "Read by the built-in PDF reader" };

export function ReviewDocument() {
  const { id } = useParams<{ id: string }>();
  const { user } = useAuth();
  const { data: doc, setData: setDoc, error, refresh } = useApi<DocumentDetail>(`/documents/${id}`);
  usePolling(useMemo(() => (doc ? [doc] : []), [doc]), refresh);

  if (error) return <p className="text-red-700">Could not load this document: {error}</p>;
  if (!doc) return <p className="text-muted">Loading…</p>;

  const isStaff = user?.role === "owner" || user?.role === "manager";
  const reading = doc.status === "uploaded" || doc.status === "processing";
  const editable = isStaff && (doc.status === "needs_review" || doc.status === "failed");

  return (
    <div className="space-y-6">
      <div>
        <Link href="/documents" className="text-sm font-medium text-forest underline underline-offset-4">
          All documents
        </Link>
        <h1 className="mt-3 text-2xl font-semibold tracking-tight [overflow-wrap:anywhere]">
          {doc.original_filename}
        </h1>
        <p className="mt-2 flex flex-wrap gap-x-5 gap-y-1 text-sm text-muted">
          <StatusLabel status={doc.status} />
          <span>{TYPE_LABEL[doc.doc_type]}</span>
          {doc.extraction_method && <span>{METHOD_LABEL[doc.extraction_method]}</span>}
        </p>
      </div>

      <div className="grid items-start gap-4 lg:grid-cols-2">
        <Card className="order-last lg:order-first">
          <FilePreview doc={doc} />
        </Card>
        <div className="space-y-4">
          <Card>
            {reading && <p className="text-muted">Reading the document…</p>}
            {!reading && editable && (
              <ReviewForm key={`${doc.doc_type}-${doc.status}`} doc={doc} onVerified={setDoc} />
            )}
            {!reading && !editable && <ReadOnly doc={doc} showReadiness={isStaff} />}
          </Card>
          {editable && (
            <Card>
              <ReadAgain doc={doc} onStarted={setDoc} />
            </Card>
          )}
        </div>
      </div>
    </div>
  );
}

function ReviewForm({ doc, onVerified }: { doc: DocumentDetail; onVerified: (doc: DocumentDetail) => void }) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const toCheck = doc.fields.filter((f) => f.low_confidence && (f.required || f.value)).length;

  async function handleSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const form = new FormData(e.currentTarget);
    const fields = Object.fromEntries(doc.fields.map((f) => [f.name, String(form.get(f.name) ?? "")]));
    setBusy(true);
    setError(null);
    try {
      onVerified(await apiPost<DocumentDetail>(`/documents/${doc.id}/verify`, { fields }));
    } catch (err) {
      setError((err as Error).message);
      setBusy(false);
    }
  }

  return (
    <form onSubmit={handleSubmit}>
      <h2 className="text-lg font-semibold">Check the values</h2>
      <p className="mt-1 text-sm text-muted">
        {doc.error_message ??
          (doc.fields.length === 0
            ? "We do not read this type automatically. Confirm that the file is correct."
            : toCheck > 0
              ? `${toCheck} highlighted ${toCheck === 1 ? "value needs" : "values need"} a closer look.`
              : "Compare them with the document, then confirm.")}
      </p>
      <div className="mt-5 space-y-4">
        {doc.fields.map((field) => (
          <FieldInput key={field.name} field={field} />
        ))}
      </div>
      {error && (
        <p role="alert" className="mt-4 text-sm text-red-700">
          {error}
        </p>
      )}
      <button
        type="submit"
        disabled={busy}
        className="mt-6 h-11 w-full rounded-full bg-forest px-5 text-sm font-medium text-volt hover:bg-ink disabled:opacity-50"
      >
        {busy ? "Saving…" : "Confirm and lock"}
      </button>
      <p className="mt-3 text-sm text-muted">Once confirmed, the values go into the audit trail and cannot be changed.</p>
    </form>
  );
}

function FieldInput({ field }: { field: FieldOut }) {
  const flagged = field.low_confidence && (field.required || field.value !== null);
  return (
    <label className="block text-sm">
      <span className="flex justify-between gap-3">
        <span className="font-medium">
          {field.label}
          {field.unit && <span className="font-normal text-muted"> ({field.unit})</span>}
          {!field.required && <span className="font-normal text-muted"> optional</span>}
        </span>
        <span className={flagged ? "font-medium text-amber-800" : "text-muted"}>
          {field.value === null ? "Not found" : `${Math.round(field.confidence * 100)}% sure`}
        </span>
      </span>
      <input
        name={field.name}
        defaultValue={field.value ?? ""}
        type={field.kind === "date" ? "date" : "text"}
        inputMode={field.kind === "number" ? "decimal" : undefined}
        required={field.required}
        className={`mt-1 h-11 w-full rounded-lg border px-3 text-base sm:text-sm ${
          flagged ? "border-amber-500 bg-amber-50" : "border-stone-300 bg-white"
        }`}
      />
    </label>
  );
}

function ReadOnly({ doc, showReadiness }: { doc: DocumentDetail; showReadiness: boolean }) {
  const verified = doc.status === "verified";
  const { data: readiness } = useApi<ReadinessOut>(verified && showReadiness ? "/readiness" : null);
  return (
    <>
      <h2 className="text-lg font-semibold">{verified ? "Verified and locked" : "Values"}</h2>
      {verified && doc.verified_at && (
        <p className="mt-1 text-sm text-muted">
          Confirmed on{" "}
          {new Date(doc.verified_at).toLocaleString(undefined, { dateStyle: "medium", timeStyle: "short" })}
        </p>
      )}
      {!verified && <p className="mt-1 text-sm text-muted">The factory will check and confirm these values.</p>}
      <dl className="mt-4 divide-y divide-line text-sm">
        {doc.fields.map((f) => (
          <div key={f.name} className="flex justify-between gap-6 py-3">
            <dt className="text-muted">{f.label}</dt>
            <dd className="text-right font-medium [overflow-wrap:anywhere]">
              {f.value === null
                ? "Not stated"
                : f.kind === "number"
                  ? `${Number(f.value).toLocaleString()} ${f.unit ?? ""}`
                  : f.value}
            </dd>
          </div>
        ))}
      </dl>
      <p className="mt-4 font-mono text-xs break-all text-muted">SHA-256 {doc.sha256}</p>
      {readiness && (
        <div className="mt-5 flex flex-wrap items-center justify-between gap-3 rounded-xl bg-forest px-5 py-4 text-white">
          <p>
            Buyer readiness is now <span className="text-xl font-semibold text-volt">{readiness.score}%</span>
          </p>
          <Link href="/dashboard" className="text-sm font-medium underline underline-offset-4">
            See dashboard
          </Link>
        </div>
      )}
    </>
  );
}

function ReadAgain({ doc, onStarted }: { doc: DocumentDetail; onStarted: (doc: DocumentDetail) => void }) {
  const [docType, setDocType] = useState<DocumentType>(doc.doc_type);
  const [error, setError] = useState<string | null>(null);

  async function handleClick() {
    setError(null);
    try {
      await apiPost(`/documents/${doc.id}/retry`, { doc_type: docType });
      onStarted(await apiFetch<DocumentDetail>(`/documents/${doc.id}`));
    } catch (err) {
      setError((err as Error).message);
    }
  }

  return (
    <>
      <label className="block text-sm">
        <span className="font-medium">Wrong document type?</span>
        <span className="mt-2 flex flex-wrap gap-3">
          <select
            value={docType}
            onChange={(e) => setDocType(e.target.value as DocumentType)}
            className="h-11 min-w-0 flex-1 rounded-lg border border-stone-300 bg-white px-3 text-base sm:text-sm"
          >
            {DOCUMENT_TYPES.map((t) => (
              <option key={t.value} value={t.value}>
                {t.label}
              </option>
            ))}
          </select>
          <button
            type="button"
            onClick={handleClick}
            className="h-11 rounded-full border border-line px-5 font-medium hover:border-forest"
          >
            Read again
          </button>
        </span>
      </label>
      {error && <p className="mt-3 text-sm text-red-700">{error}</p>}
    </>
  );
}
