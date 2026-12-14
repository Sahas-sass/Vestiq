"use client";

import Link from "next/link";

import { useAuth } from "@/components/AuthProvider";
import { ArrowIcon, UploadIcon } from "@/components/icons";
import { Card, SampleTag } from "@/components/ui";
import { type DocumentOut, TYPE_LABEL } from "@/lib/api";
import { SAMPLE_CHECKS, SAMPLE_EMISSIONS } from "@/lib/sample";
import { useDocuments } from "@/lib/useDocuments";

import { EmissionsChart } from "./EmissionsChart";
import { Readiness } from "./Readiness";

export function Dashboard() {
  const { user } = useAuth();
  const { docs, error } = useDocuments();
  const canUpload = user !== null && user.role !== "buyer_viewer";

  const review = docs?.filter((d) => d.status === "needs_review") ?? [];
  const count = (n: number) => (docs ? String(n) : "–");

  const latest = SAMPLE_EMISSIONS[SAMPLE_EMISSIONS.length - 1];
  const passed = SAMPLE_CHECKS.filter((c) => c.passed).length;
  const score = Math.round((passed / SAMPLE_CHECKS.length) * 100);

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
          Could not load documents: {error}
        </p>
      )}

      <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        <Kpi label="Needs review" value={count(review.length)} highlight />
        <Kpi label="Documents" value={count(docs?.length ?? 0)} />
        <Kpi label={`Emissions in ${latest.month}`} value={(latest.scope2 + latest.scope3).toFixed(1)} unit="t CO₂e" sample />
        <Kpi label="Buyer readiness" value={String(score)} unit="%" sample />
      </div>

      <div className="grid gap-4 lg:grid-cols-5">
        <Card className="lg:col-span-3">
          <EmissionsChart data={SAMPLE_EMISSIONS} />
        </Card>
        <Card className="lg:col-span-2">
          <Readiness score={score} checks={SAMPLE_CHECKS} />
        </Card>
      </div>

      <Card>
        <ReviewQueue docs={docs && review} />
      </Card>
    </div>
  );
}

function Kpi(props: { label: string; value: string; unit?: string; sample?: boolean; highlight?: boolean }) {
  return (
    <div
      className={`flex flex-col rounded-2xl border p-5 ${props.highlight ? "border-forest bg-forest text-white" : "border-line bg-white"}`}
    >
      <p className={`text-sm ${props.highlight ? "text-white/85" : "text-muted"}`}>{props.label}</p>
      <p className={`mt-2 text-3xl font-semibold tracking-tight ${props.highlight ? "text-volt" : ""}`}>
        {props.value}
        {props.unit && <span className="ml-1 text-base font-medium text-muted">{props.unit}</span>}
      </p>
      {props.sample && (
        <div className="mt-3">
          <SampleTag />
        </div>
      )}
    </div>
  );
}

function ReviewQueue({ docs }: { docs: DocumentOut[] | null }) {
  return (
    <>
      <div className="flex items-center justify-between gap-4">
        <h2 className="text-lg font-semibold">Needs your review</h2>
        <Link href="/documents" className="inline-flex items-center gap-2 py-1 text-sm font-medium text-forest hover:underline">
          All documents
          <ArrowIcon />
        </Link>
      </div>
      {docs === null && <p className="mt-4 text-muted">Loading…</p>}
      {docs?.length === 0 && <p className="mt-4 text-muted">Nothing to review. New uploads show up here.</p>}
      {docs && docs.length > 0 && (
        <ul className="mt-3 divide-y divide-line">
          {docs.slice(0, 5).map((doc) => (
            <li key={doc.id} className="flex flex-wrap items-baseline justify-between gap-x-6 gap-y-1 py-3 text-sm">
              <span className="min-w-0 font-medium break-words">{doc.original_filename}</span>
              <span className="text-muted">{TYPE_LABEL[doc.doc_type]}</span>
            </li>
          ))}
        </ul>
      )}
    </>
  );
}
