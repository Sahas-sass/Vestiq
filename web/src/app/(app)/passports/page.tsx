import type { Metadata } from "next";

import { Passports } from "./Passports";

export const metadata: Metadata = { title: "Passports · Vestiq" };

// RequireAuth renders children only after the browser restores the session, so this page is
// never in the prerendered shell. Skip instant-navigation validation for it.
export const instant = false;

export default function PassportsPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-semibold tracking-tight">Passports</h1>
        <p className="mt-1 text-muted">Create a Digital Product Passport for a batch and share its QR code.</p>
      </div>
      <Passports />
    </div>
  );
}
