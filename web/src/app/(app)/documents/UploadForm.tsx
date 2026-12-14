"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";

import { UploadIcon } from "@/components/icons";
import { Card } from "@/components/ui";
import { ApiError, apiFetch, DOCUMENT_TYPES, type DocumentOut, type DocumentType } from "@/lib/api";

const ACCEPT = ".pdf,.png,.jpg,.jpeg,.webp,.csv,.xls,.xlsx";

export function UploadForm() {
  const router = useRouter();
  const [file, setFile] = useState<File | null>(null);
  const [docType, setDocType] = useState<DocumentType>("utility_bill");
  const [dragging, setDragging] = useState(false);
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState<string | null>(null);

  function choose(next: File | undefined) {
    if (!next) return;
    setFile(next);
    setMessage(null);
  }

  async function handleSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const form = e.currentTarget;
    if (!file) return;
    setBusy(true);
    setMessage(null);
    const body = new FormData();
    body.append("file", file);
    body.append("doc_type", docType);
    try {
      const doc = await apiFetch<DocumentOut>("/documents", { method: "POST", body });
      // This page stays alive in the background, so leave a clean form behind
      form.reset();
      setFile(null);
      setDocType("utility_bill");
      router.push(`/documents/${doc.id}`);
    } catch (err) {
      const text = err instanceof ApiError ? err.message : "Upload failed. Check your connection and try again.";
      setMessage(text);
    } finally {
      setBusy(false);
    }
  }

  return (
    <Card>
      <form onSubmit={handleSubmit}>
        <label
          onDragOver={(e) => {
            e.preventDefault();
            setDragging(true);
          }}
          onDragLeave={() => setDragging(false)}
          onDrop={(e) => {
            e.preventDefault();
            setDragging(false);
            if (!busy) choose(e.dataTransfer.files[0]);
          }}
          className={`flex cursor-pointer flex-col items-center rounded-xl border-2 border-dashed px-4 py-8 text-center focus-within:border-scope2 hover:border-scope2 ${
            dragging ? "border-scope2 bg-volt/15" : "border-stone-300"
          }`}
        >
          <span className="flex size-11 items-center justify-center rounded-full bg-volt text-forest">
            <UploadIcon />
          </span>
          <span className="mt-3 font-medium [overflow-wrap:anywhere]">
            {file ? file.name : "Drop a file here, or click to choose"}
          </span>
          <span className="mt-1 text-sm text-muted">
            {file ? "Click to choose a different file" : "PDF, photo, CSV or Excel, up to 20 MB"}
          </span>
          <input
            type="file"
            accept={ACCEPT}
            disabled={busy}
            onChange={(e) => choose(e.target.files?.[0])}
            className="sr-only"
          />
        </label>

        <div className="mt-4 flex flex-col gap-3 sm:flex-row sm:items-end">
          <label className="flex flex-1 flex-col gap-1 text-sm">
            <span className="font-medium">Document type</span>
            <select
              value={docType}
              onChange={(e) => setDocType(e.target.value as DocumentType)}
              className="h-11 rounded-lg border border-stone-300 bg-white px-3 text-base sm:text-sm"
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
            className="h-11 rounded-full bg-forest px-8 text-sm font-medium text-volt hover:bg-ink disabled:cursor-not-allowed disabled:bg-stone-200 disabled:text-stone-500"
          >
            {busy ? "Uploading…" : "Upload"}
          </button>
        </div>
        <p role="alert" className={`text-sm text-red-700 ${message ? "mt-3" : ""}`}>
          {message}
        </p>
      </form>
    </Card>
  );
}
