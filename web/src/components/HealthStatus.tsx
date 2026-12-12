"use client";

import { useEffect, useState } from "react";

import { apiFetch, type HealthResponse } from "@/lib/api";

type State =
  | { kind: "loading" }
  | { kind: "ok"; data: HealthResponse }
  | { kind: "error"; message: string };

export function HealthStatus() {
  const [state, setState] = useState<State>({ kind: "loading" });

  useEffect(() => {
    apiFetch<HealthResponse>("/health")
      .then((data) => setState({ kind: "ok", data }))
      .catch((err: Error) => setState({ kind: "error", message: err.message }));
  }, []);

  return (
    <section className="rounded-xl border border-stone-200 bg-white p-5">
      <h2 className="text-sm font-semibold text-stone-500 uppercase tracking-wide">System status</h2>
      {state.kind === "loading" && <p className="mt-3 text-stone-500">Checking API…</p>}
      {state.kind === "error" && (
        <p className="mt-3 text-red-700">
          API unreachable ({state.message}). Is <code>uvicorn</code> running on port 8000?
        </p>
      )}
      {state.kind === "ok" && (
        <ul className="mt-3 space-y-2">
          <StatusRow label="API" ok />
          {Object.entries(state.data.checks).map(([name, value]) => (
            <StatusRow key={name} label={name} ok={value === "ok"} />
          ))}
        </ul>
      )}
    </section>
  );
}

function StatusRow({ label, ok }: { label: string; ok: boolean }) {
  return (
    <li className="flex items-center gap-2 text-sm">
      <span className={`h-2.5 w-2.5 rounded-full ${ok ? "bg-emerald-500" : "bg-red-500"}`} />
      <span className="capitalize">{label}</span>
      <span className="ml-auto text-stone-500">{ok ? "ok" : "unavailable"}</span>
    </li>
  );
}
