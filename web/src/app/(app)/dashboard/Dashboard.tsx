"use client";

import Link from "next/link";

import { useAuth } from "@/components/AuthProvider";
import { ArrowIcon, CheckIcon, UploadIcon } from "@/components/icons";
import { Card } from "@/components/ui";
import { type DocumentOut, type EmissionsOut, type LedgerCheck, type ReadinessOut, TYPE_LABEL } from "@/lib/api";
import { useApi } from "@/lib/useApi";
import { useDocuments } from "@/lib/useDocuments";

import { EmissionsChart, monthName } from "./EmissionsChart";
import { Readiness } from "./Readiness";

export function Dashboard() {
  const { user } = useAuth();
  const canUpload = user?.role !== "buyer_viewer";
  // Suppliers only see their own uploads, not the factory's figures
  const seesFactory = user?.role !== "supplier";
  const { docs, error: docsError } = useDocuments();
  const emissions = useApi<EmissionsOut>(seesFactory ? "/emissions" : null);
  const readiness = useApi<ReadinessOut>(seesFactory ? "/readiness" : null);
  const ledger = useApi<LedgerCheck>(seesFactory ? "/ledger/verify" : null);

  const error = docsError ?? emissions.error ?? readiness.error ?? ledger.error;
  const review = docs?.filter((d) => d.status === "needs_review" || d.status === "failed") ?? [];
  const latest = emissions.data?.months.at(-1);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-semibold tracking-tight">Dashboard</h1>
          <p className="mt-1 text-muted">{user?.tenant.name}</p>
        </div>
        {canUpload && (
          <Link
            href="/documents"
            className="inline-flex h-11 items-center gap-2 rounded-full bg-forest px-5 text-sm font-medium text-volt hover:bg-ink"
          >
            <UploadIcon />
            Upload document
          </Link>
        )}
      </div>

      {error && (
        <p role="alert" className="rounded-2xl border border-red-200 bg-red-50 px-5 py-4 text-sm text-red-800">
          Could not load everything: {error}
        </p>
      )}

      <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        {seesFactory && <Kpi label="Buyer readiness" value={readiness.data?.score} unit="%" highlight />}
        {seesFactory && (
          <Kpi
            label={latest ? `Emissions in ${monthName(latest.month)}` : "Emissions"}
            value={emissions.data ? (latest ? (latest.scope2 + latest.scope3).toFixed(1) : "0") : undefined}
            unit="t CO₂e"
          />
        )}
        <Kpi label="Needs review" value={docs && review.length} />
        <Kpi label="Documents" value={docs?.length} />
      </div>

      {seesFactory && (
        <div className="grid gap-4 lg:grid-cols-5">
          <Card className="lg:col-span-3">
            {emissions.data ? <EmissionsChart {...emissions.data} /> : <p className="text-muted">Loading…</p>}
          </Card>
          <Card className="lg:col-span-2">
            {readiness.data ? <Readiness {...readiness.data} /> : <p className="text-muted">Loading…</p>}
          </Card>
        </div>
      )}

      <div className="grid items-start gap-4 lg:grid-cols-5">
        <Card className={seesFactory ? "lg:col-span-3" : "lg:col-span-5"}>
          <ReviewQueue docs={docs && review} />
        </Card>
        {seesFactory && (
          <Card className="lg:col-span-2">
            <h2 className="text-lg font-semibold">Audit trail</h2>
            {ledger.data && (
              <div className="mt-4 flex gap-3 text-sm">
                <CheckIcon passed={ledger.data.valid} />
                <div>
                  <p className="font-medium">
                    {ledger.data.valid ? "Every record checks out" : "A record was changed"}
                  </p>
                  <p className="text-muted">
                    {ledger.data.problem ??
                      `${ledger.data.entries} linked ${ledger.data.entries === 1 ? "entry" : "entries"}, rechecked just now.`}
                  </p>
                </div>
              </div>
            )}
          </Card>
        )}
      </div>
    </div>
  );
}

function Kpi(props: { label: string; value?: string | number | null; unit?: string; highlight?: boolean }) {
  return (
    <div
      className={`rounded-2xl border p-5 ${props.highlight ? "border-forest bg-forest text-white" : "border-line bg-white"}`}
    >
      <p className={`text-sm ${props.highlight ? "text-white/85" : "text-muted"}`}>{props.label}</p>
      <p className={`mt-2 text-3xl font-semibold tracking-tight ${props.highlight ? "text-volt" : ""}`}>
        {props.value ?? "–"}
        {props.unit && (
          <span className={`ml-1 text-base font-medium ${props.highlight ? "" : "text-muted"}`}>{props.unit}</span>
        )}
      </p>
    </div>
  );
}

function ReviewQueue({ docs }: { docs: DocumentOut[] | null }) {
  return (
    <>
      <div className="flex items-center justify-between gap-4">
        <h2 className="text-lg font-semibold">Needs your review</h2>
        <Link
          href="/documents"
          className="inline-flex items-center gap-2 py-1 text-sm font-medium text-forest hover:underline"
        >
          All documents
          <ArrowIcon />
        </Link>
      </div>
      {docs === null && <p className="mt-4 text-muted">Loading…</p>}
      {docs?.length === 0 && <p className="mt-4 text-muted">Nothing to review. New uploads show up here.</p>}
      {docs && docs.length > 0 && (
        <ul className="mt-3 divide-y divide-line">
          {docs.slice(0, 5).map((doc) => (
            <li key={doc.id}>
              <Link
                href={`/documents/${doc.id}`}
                className="flex flex-wrap items-baseline justify-between gap-x-6 gap-y-1 py-3 text-sm hover:text-scope2"
              >
                <span className="min-w-0 font-medium break-words underline underline-offset-4">
                  {doc.original_filename}
                </span>
                <span className="text-muted">{TYPE_LABEL[doc.doc_type]}</span>
              </Link>
            </li>
          ))}
        </ul>
      )}
    </>
  );
}
