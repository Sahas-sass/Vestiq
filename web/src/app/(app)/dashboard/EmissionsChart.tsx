import type { EmissionsOut } from "@/lib/api";

const TICK = 10;

/** "2026-11-01" -> "Nov" */
export function monthName(month: string): string {
  return new Date(`${month}T00:00:00`).toLocaleString("en", { month: "short" });
}

export function EmissionsChart({ months, factors }: EmissionsOut) {
  const data = months.map((m) => ({ ...m, month: monthName(m.month) }));
  if (data.length === 0) {
    return (
      <>
        <h2 className="text-lg font-semibold">Monthly emissions</h2>
        <p className="mt-4 text-muted">Verify an electricity bill or a fabric invoice to see your first figures.</p>
      </>
    );
  }
  const peak = Math.max(...data.map((d) => d.scope2 + d.scope3));
  const max = Math.ceil((peak * 1.1) / TICK) * TICK; // leave room for the total above each bar
  const ticks = Array.from({ length: max / TICK + 1 }, (_, i) => i * TICK);

  return (
    <figure>
      <figcaption>
        <h2 className="text-lg font-semibold">Monthly emissions</h2>
        <p className="text-sm text-muted">Tonnes CO₂e</p>
      </figcaption>

      <div className="mt-4 flex gap-5 text-sm text-muted" aria-hidden>
        <Key swatch="bg-scope2" label="Scope 2, electricity" />
        <Key swatch="bg-scope3" label="Scope 3, fabric fibre" />
      </div>

      <div className="relative mt-6 ml-8 h-52 lg:h-96" aria-hidden>
        {ticks.map((t) => (
          <div key={t} className="absolute inset-x-0 border-t border-line" style={{ bottom: `${(t / max) * 100}%` }}>
            <span className="absolute -top-2.5 -left-8 w-6 text-right text-xs text-muted tabular-nums">{t}</span>
          </div>
        ))}
        <div className="absolute inset-0 flex">
          {data.map((d) => (
            <div key={d.month} className="group relative flex h-full flex-1 flex-col items-center justify-end">
              <span className="mb-1.5 text-xs font-medium tabular-nums">{(d.scope2 + d.scope3).toFixed(1)}</span>
              <div className="w-6 rounded-t bg-scope3" style={{ height: `${(d.scope3 / max) * 100}%` }} />
              <div className="mt-0.5 w-6 bg-scope2" style={{ height: `${(d.scope2 / max) * 100}%` }} />
              <div className="pointer-events-none absolute bottom-2 left-1/2 z-10 hidden -translate-x-1/2 rounded-lg bg-ink px-3 py-2 text-xs whitespace-nowrap text-white group-hover:block">
                <p className="font-medium">{d.month}</p>
                <p>Scope 3: {d.scope3.toFixed(1)} t</p>
                <p>Scope 2: {d.scope2.toFixed(1)} t</p>
              </div>
            </div>
          ))}
        </div>
      </div>
      <div className="mt-2 ml-8 flex text-sm text-muted" aria-hidden>
        {data.map((d) => (
          <span key={d.month} className="flex-1 text-center">
            {d.month}
          </span>
        ))}
      </div>

      <table className="sr-only">
        <caption>Monthly emissions in tonnes CO₂e</caption>
        <thead>
          <tr>
            <th>Month</th>
            <th>Scope 2</th>
            <th>Scope 3</th>
          </tr>
        </thead>
        <tbody>
          {data.map((d) => (
            <tr key={d.month}>
              <th>{d.month}</th>
              <td>{d.scope2}</td>
              <td>{d.scope3}</td>
            </tr>
          ))}
        </tbody>
      </table>

      <details className="mt-6 border-t border-line pt-4 text-sm">
        <summary className="cursor-pointer font-medium">Where these numbers come from</summary>
        <p className="mt-3 text-muted">{factors.notes}</p>
        <ul className="mt-3 space-y-3">
          {factors.factors.map((f) => (
            <li key={f.id}>
              <p className="font-medium">
                {f.label}: {f.kg_co2e_per_unit} kg CO₂e per {f.unit}
              </p>
              <a href={f.url} target="_blank" rel="noreferrer" className="text-muted underline underline-offset-4">
                {f.source}
              </a>
            </li>
          ))}
        </ul>
      </details>
    </figure>
  );
}

function Key({ swatch, label }: { swatch: string; label: string }) {
  return (
    <span className="flex items-center gap-2">
      <span className={`size-2.5 rounded-sm ${swatch}`} />
      {label}
    </span>
  );
}
