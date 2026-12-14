"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";

import { useAuth } from "@/components/AuthProvider";
import { Field, FormError, SubmitButton } from "@/components/form";
import { Card } from "@/components/ui";
import { apiPost, type DocumentOut, type PassportOut } from "@/lib/api";
import { useApi } from "@/lib/useApi";

export function Passports() {
  const { user } = useAuth();
  const isStaff = user?.role === "owner" || user?.role === "manager";
  const { data: passports, error } = useApi<PassportOut[]>("/passports");

  return (
    <div className={`grid items-start gap-4 ${isStaff ? "lg:grid-cols-2" : ""}`}>
      {isStaff && (
        <Card>
          <PassportForm />
        </Card>
      )}
      <Card>
        <h2 className="text-lg font-semibold">Issued passports</h2>
        {error && <p className="mt-4 text-sm text-red-700">Could not load passports: {error}</p>}
        {!error && !passports && <p className="mt-4 text-muted">Loading…</p>}
        {passports?.length === 0 && <p className="mt-4 text-muted">No passports yet.</p>}
        <ul className="mt-3 divide-y divide-line">
          {passports?.map((p) => (
            <li key={p.id} className="flex items-center justify-between gap-4 py-4 text-sm">
              <div className="min-w-0">
                <Link
                  href={`/passports/${p.id}`}
                  className="font-medium underline underline-offset-4 hover:text-scope2"
                >
                  {p.product_name}
                </Link>
                <p className="mt-1 text-muted">
                  Batch {p.batch_number}, {p.quantity.toLocaleString()} pieces
                </p>
              </div>
              {/* eslint-disable-next-line @next/next/no-img-element -- generated per request */}
              <img src={`/api/v1/public/passports/${p.id}/qr.svg`} alt="" className="size-16 shrink-0" />
            </li>
          ))}
        </ul>
      </Card>
    </div>
  );
}

function PassportForm() {
  const router = useRouter();
  const { data: docs } = useApi<DocumentOut[]>("/documents");
  const invoices = docs?.filter((d) => d.doc_type === "fabric_invoice" && d.status === "verified") ?? [];
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const element = e.currentTarget;
    const form = Object.fromEntries(new FormData(element));
    setBusy(true);
    setError(null);
    try {
      const passport = await apiPost<PassportOut>("/passports", { ...form, quantity: Number(form.quantity) });
      // This page stays alive in the background, so leave a clean form behind
      element.reset();
      router.push(`/passports/${passport.id}`);
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setBusy(false);
    }
  }

  if (docs && invoices.length === 0) {
    return (
      <>
        <h2 className="text-lg font-semibold">New passport</h2>
        <p className="mt-2 text-muted">
          Verify a fabric invoice first.{" "}
          <Link href="/documents" className="font-medium text-forest underline underline-offset-4">
            Go to documents
          </Link>
        </p>
      </>
    );
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <h2 className="text-lg font-semibold">New passport</h2>
      <Field label="Product name" name="product_name" required minLength={2} placeholder="Recycled jersey T-shirt" />
      <div className="grid gap-4 sm:grid-cols-2">
        <Field label="SKU" name="sku" required maxLength={50} placeholder="TEE-RC-180" />
        <Field
          label="Batch number"
          name="batch_number"
          required
          pattern="[A-Za-z0-9\-]{1,20}"
          title="Letters, numbers and dashes, up to 20"
          placeholder="LOT-412"
        />
        <Field label="Pieces in the batch" name="quantity" type="number" min={1} required placeholder="12000" />
        <Field label="GTIN barcode (optional)" name="gtin" inputMode="numeric" placeholder="9521234543213" />
      </div>
      <label className="flex flex-col gap-1 text-sm">
        <span className="font-medium">Fabric invoice</span>
        <select
          name="invoice_id"
          required
          className="h-11 w-full min-w-0 rounded-lg border border-stone-300 bg-white px-3 text-base sm:text-sm"
        >
          {invoices.map((d) => (
            <option key={d.id} value={d.id}>
              {d.original_filename}
            </option>
          ))}
        </select>
      </label>
      <Field
        label="Share of the month's production (%)"
        name="production_share"
        type="number"
        min={0.01}
        max={100}
        step={0.01}
        required
        placeholder="40"
      />
      <p className="text-sm text-muted">We use this share to give the batch its part of the electricity emissions.</p>
      <FormError message={error} />
      <SubmitButton busy={busy}>{busy ? "Creating…" : "Create passport"}</SubmitButton>
    </form>
  );
}
