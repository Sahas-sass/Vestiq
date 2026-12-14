"use client";

import { useEffect, useState } from "react";

import { apiBlob, type DocumentOut } from "@/lib/api";

export function FilePreview({ doc }: { doc: DocumentOut }) {
  const [url, setUrl] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let objectUrl: string | null = null;
    let cancelled = false;
    apiBlob(`/documents/${doc.id}/file`)
      .then((blob) => {
        if (cancelled) return;
        objectUrl = URL.createObjectURL(blob);
        setUrl(objectUrl);
      })
      .catch((err: Error) => !cancelled && setError(err.message));
    return () => {
      cancelled = true;
      if (objectUrl) URL.revokeObjectURL(objectUrl);
    };
  }, [doc.id]);

  if (error) return <p className="text-sm text-red-700">Could not load the file: {error}</p>;
  if (!url) return <p className="text-muted">Loading file…</p>;

  return (
    <>
      {doc.content_type === "application/pdf" && (
        <iframe
          src={`${url}#toolbar=0&navpanes=0&view=FitH`}
          title={doc.original_filename}
          className="h-[70vh] w-full rounded-xl border border-line lg:h-[760px]"
        />
      )}
      {doc.content_type.startsWith("image/") && (
        // A private file held in memory, so next/image cannot optimise it
        // eslint-disable-next-line @next/next/no-img-element
        <img src={url} alt={doc.original_filename} className="w-full rounded-xl border border-line" />
      )}
      <a
        href={url}
        download={doc.original_filename}
        className="mt-3 inline-block py-1 text-sm font-medium text-forest underline underline-offset-4"
      >
        Download original
      </a>
    </>
  );
}
