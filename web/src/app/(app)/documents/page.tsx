import type { Metadata } from "next";

import { DocumentsManager } from "./DocumentsManager";

export const metadata: Metadata = { title: "Documents · Vestiq" };

// RequireAuth renders children only after the browser restores the session, so this page is
// never in the prerendered shell. Skip instant-navigation validation for it.
export const instant = false;

export default function DocumentsPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-semibold tracking-tight">Documents</h1>
        <p className="mt-1 text-muted">Upload bills, fabric invoices and certificates.</p>
      </div>
      <DocumentsManager />
    </div>
  );
}
