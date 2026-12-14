"use client";

import { useParams } from "next/navigation";

import { CheckIcon } from "@/components/icons";
import { Card } from "@/components/ui";
import { type PublicPassport, TYPE_LABEL } from "@/lib/api";
import { useApi } from "@/lib/useApi";

const MATERIAL_COLORS = ["bg-forest", "bg-scope3", "bg-scope2", "bg-stone-400"];
const BUTTON = "inline-flex h-11 items-center rounded-full px-5 text-sm font-medium";

export function PassportView() {
  const { id } = useParams<{ id: string }>();
  const { data: passport, error } = useApi<PublicPassport>(`/public/passports/${encodeURIComponent(id)}`);

  if (error) return <p className="text-red-700">Could not open this passport: {error}</p>;
  if (!passport) return <p className="text-muted">Loading passport…</p>;

  const { product, factory, materials, certificate, emissions, evidence } = passport.data;
  const files = `/api/v1/public/passports/${passport.id}`;
  const country = new Intl.DisplayNames("en", { type: "region" }).of(factory.country);

  return (
    <div className="space-y-4">
      <section className="rounded-2xl bg-forest p-6 text-white sm:p-8 print:border print:border-line print:bg-white print:text-ink">
        <div className="flex flex-col-reverse gap-6 sm:flex-row sm:items-start sm:justify-between">
          <div>
            <p
              className={`inline-flex items-center gap-2 rounded-full px-3 py-1.5 text-sm font-medium ${
                passport.verified ? "bg-volt text-forest" : "bg-red-100 text-red-800"
              }`}
            >
              <CheckIcon passed={passport.verified} />
              {passport.verified ? "Audit trail verified" : "Records changed, do not rely on this"}
            </p>
            <h1 className="mt-4 text-3xl leading-tight font-semibold tracking-tight">{product.name}</h1>
            <p className="mt-2 text-white/85 print:text-muted">
              Made by {factory.name}, {[factory.city, country].filter(Boolean).join(", ")}
            </p>
            <dl className="mt-5 flex flex-wrap gap-x-8 gap-y-3 text-sm">
              <Fact label="Batch" value={product.batch} />
              <Fact label="Pieces" value={product.quantity.toLocaleString()} />
              <Fact label="SKU" value={product.sku} />
              {product.gtin && <Fact label="GTIN" value={product.gtin} />}
            </dl>
          </div>
          {/* eslint-disable-next-line @next/next/no-img-element -- generated per request */}
          <img src={`${files}/qr.svg`} alt="QR code for this passport" className="size-36 rounded-xl bg-white" />
        </div>
      </section>

      <div className="flex flex-wrap gap-3 print:hidden">
        <a href={`${files}/jsonld`} download className={`${BUTTON} bg-forest text-volt hover:bg-ink`}>
          Download data (JSON-LD)
        </a>
        <a
          href={`${files}/qr.png`}
          download={`passport-${product.batch}.png`}
          className={`${BUTTON} border border-line bg-white hover:border-forest`}
        >
          Download QR code
        </a>
        <button
          onClick={() => window.print()}
          className={`${BUTTON} border border-line bg-white hover:border-forest`}
        >
          Print or save as PDF
        </button>
      </div>

      <Card className="break-inside-avoid">
        <h2 className="text-lg font-semibold">Carbon footprint</h2>
        <p className="mt-3 text-4xl font-semibold tracking-tight">
          {emissions.per_item_kg.toFixed(2)}{" "}
          <span className="text-base font-medium text-muted">kg CO₂e per piece</span>
        </p>
        <dl className="mt-5 grid gap-4 text-sm sm:grid-cols-2">
          <div>
            <dt className="text-muted">Scope 2, electricity for the batch</dt>
            <dd className="text-lg font-semibold">{emissions.scope2_kg.toLocaleString()} kg CO₂e</dd>
          </div>
          <div>
            <dt className="text-muted">Scope 3, fabric fibre</dt>
            <dd className="text-lg font-semibold">{emissions.scope3_kg.toLocaleString()} kg CO₂e</dd>
          </div>
        </dl>
        <p className="mt-5 text-sm text-muted">{emissions.coverage}</p>
        <details className="mt-4 text-sm">
          <summary className="cursor-pointer font-medium">Emission factors used</summary>
          <ul className="mt-3 space-y-3">
            {emissions.factors.map((f) => (
              <li key={f.label}>
                <p>
                  {f.label}: {Number(f.kg_co2e)} kg CO₂e per {f.unit}
                </p>
                <a href={f.url} target="_blank" rel="noreferrer" className="text-muted underline underline-offset-4">
                  {f.source}
                </a>
              </li>
            ))}
          </ul>
        </details>
      </Card>

      <Card className="break-inside-avoid">
        <h2 className="text-lg font-semibold">Materials</h2>
        <div className="mt-4 flex h-4 gap-0.5 overflow-hidden rounded-full" aria-hidden>
          {materials.map((m, i) => (
            <div
              key={m.name}
              className={MATERIAL_COLORS[i % MATERIAL_COLORS.length]}
              style={{ width: `${m.percent}%` }}
            />
          ))}
        </div>
        <ul className="mt-4 flex flex-wrap gap-x-8 gap-y-2 text-sm">
          {materials.map((m, i) => (
            <li key={m.name} className="flex items-center gap-2">
              <span className={`size-2.5 rounded-sm ${MATERIAL_COLORS[i % MATERIAL_COLORS.length]}`} aria-hidden />
              {m.percent}% {m.name}
            </li>
          ))}
        </ul>
        {passport.data.fabric_origin && (
          <p className="mt-4 text-sm text-muted">Fabric made in {passport.data.fabric_origin}</p>
        )}
      </Card>

      {certificate && (
        <Card className="break-inside-avoid">
          <h2 className="text-lg font-semibold">Certificate</h2>
          <dl className="mt-3 divide-y divide-line text-sm">
            <Row label="Standard" value={certificate.standard} />
            <Row label="Number" value={certificate.number} />
            <Row label="Holder" value={certificate.holder} />
            <Row label="Valid until" value={certificate.valid_until} />
          </dl>
        </Card>
      )}

      <Card className="break-inside-avoid">
        <h2 className="text-lg font-semibold">Evidence</h2>
        <p className="mt-1 text-sm text-muted">
          The original files stay private. An auditor who is given a file can compare its fingerprint with these to
          confirm it is the one the factory verified.
        </p>
        <ul className="mt-4 space-y-4 text-sm">
          {evidence.map((e) => (
            <li key={e.sha256}>
              <p className="font-medium">{TYPE_LABEL[e.type]}</p>
              <p className="font-mono text-xs break-all text-muted">File {e.sha256}</p>
              <p className="font-mono text-xs break-all text-muted">Ledger {e.ledger_hash}</p>
            </li>
          ))}
        </ul>
        <p className="mt-5 text-sm text-muted">
          Issued {new Date(passport.data.issued_at).toLocaleDateString(undefined, { dateStyle: "long" })}.{" "}
          {passport.ledger_entries} ledger entries rechecked when you opened this page.
        </p>
      </Card>
    </div>
  );
}

function Fact({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <dt className="text-white/75 print:text-muted">{label}</dt>
      <dd className="font-medium">{value}</dd>
    </div>
  );
}

function Row({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex justify-between gap-6 py-3">
      <dt className="text-muted">{label}</dt>
      <dd className="text-right font-medium">{value}</dd>
    </div>
  );
}
