"use client";

import Link from "next/link";
import { useState } from "react";

import { useAuth } from "@/components/AuthProvider";
import { Card, STATUS, StatusLabel } from "@/components/ui";
import { type DocumentOut, type DocumentStatus, TYPE_LABEL } from "@/lib/api";
import { useDocuments } from "@/lib/useDocuments";

import { UploadForm } from "./UploadForm";

type Filter = "all" | DocumentStatus;
const FILTERS: Filter[] = ["all", "needs_review", "verified", "failed"];

export function DocumentsManager() {
  const { user } = useAuth();
  const canUpload = user !== null && user.role !== "buyer_viewer";
  const { docs, error } = useDocuments();
  const [filter, setFilter] = useState<Filter>("all");
  const [query, setQuery] = useState("");

  const visible = docs?.filter(
    (d) =>
      (filter === "all" || d.status === filter) &&
      d.original_filename.toLowerCase().includes(query.trim().toLowerCase()),
  );

  return (
    <>
      {canUpload ? (
        <UploadForm />
      ) : (
        <Card>You can view documents for this factory, but not upload them.</Card>
      )}

      <Card>
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="flex flex-wrap gap-1" role="group" aria-label="Filter by status">
            {FILTERS.map((f) => {
              const count = docs?.filter((d) => f === "all" || d.status === f).length;
              return (
                <button
                  key={f}
                  onClick={() => setFilter(f)}
                  aria-pressed={filter === f}
                  className={`rounded-full px-4 py-2 text-sm font-medium ${
                    filter === f ? "bg-forest text-white" : "text-muted hover:bg-mist hover:text-ink"
                  }`}
                >
                  {f === "all" ? "All" : STATUS[f].label}
                  {count !== undefined && <span className="ml-2 tabular-nums">{count}</span>}
                </button>
              );
            })}
          </div>
          <input
            type="search"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search by file name"
            aria-label="Search by file name"
            className="h-10 w-full rounded-full border border-stone-300 px-4 text-base sm:w-60 sm:text-sm"
          />
        </div>

        <div className="mt-5">
          {error && (
            <p role="alert" className="text-sm text-red-700">
              Could not load documents: {error}
            </p>
          )}
          {!error && !docs && <p className="text-muted">Loading…</p>}
          {docs?.length === 0 && (
            <p className="py-8 text-center text-muted">
              {canUpload ? "No documents yet. Upload your first bill above." : "No documents yet."}
            </p>
          )}
          {docs && docs.length > 0 && visible?.length === 0 && (
            <p className="py-8 text-center text-muted">No documents match.</p>
          )}
          {visible && visible.length > 0 && <DocumentsTable docs={visible} />}
        </div>
      </Card>
    </>
  );
}

function DocumentsTable({ docs }: { docs: DocumentOut[] }) {
  return (
    <table className="w-full text-left text-sm">
      <thead className="border-b border-line text-muted">
        <tr>
          <th className="py-3 pr-4 font-medium">File</th>
          <th className="hidden py-3 pr-4 font-medium md:table-cell">Type</th>
          <th className="hidden py-3 pr-4 font-medium sm:table-cell">Uploaded</th>
          <th className="py-3 font-medium">Status</th>
        </tr>
      </thead>
      <tbody className="divide-y divide-line">
        {docs.map((d) => (
          <tr key={d.id} className="align-top">
            <td className="py-4 pr-4">
              <Link
                href={`/documents/${d.id}`}
                className="font-medium underline underline-offset-4 [overflow-wrap:anywhere] hover:text-scope2"
              >
                {d.original_filename}
              </Link>
              <p className="mt-0.5 text-muted" title={`SHA-256 ${d.sha256}`}>
                {formatSize(d.size_bytes)}, fingerprint <span className="font-mono text-xs">{d.sha256.slice(0, 8)}</span>
              </p>
              {d.status === "failed" && d.error_message && <p className="mt-1 text-red-700">{d.error_message}</p>}
            </td>
            <td className="hidden py-4 pr-4 text-muted md:table-cell">{TYPE_LABEL[d.doc_type]}</td>
            <td className="hidden py-4 pr-4 whitespace-nowrap text-muted sm:table-cell">
              {new Date(d.created_at).toLocaleString(undefined, { dateStyle: "medium", timeStyle: "short" })}
            </td>
            <td className="py-4">
              <StatusLabel status={d.status} />
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

function formatSize(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}
