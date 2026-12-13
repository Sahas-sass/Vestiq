import type { Metadata } from "next";

import { DocumentsManager } from "./DocumentsManager";

export const metadata: Metadata = { title: "Documents · Vestiq" };

export default function DocumentsPage() {
  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight">Documents</h1>
        <p className="mt-1 text-stone-600">
          Upload electricity bills, fuel receipts, fabric invoices and certificates. Each file is
          fingerprinted (SHA-256) and queued for data extraction.
        </p>
      </div>
      <DocumentsManager />
    </div>
  );
}
