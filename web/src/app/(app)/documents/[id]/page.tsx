import type { Metadata } from "next";
import { Suspense } from "react";

import { ReviewDocument } from "./ReviewDocument";

export const metadata: Metadata = { title: "Review document · Vestiq" };

// RequireAuth renders children only after the browser restores the session, so this page is
// never in the prerendered shell. Skip instant-navigation validation for it.
export const instant = false;

export default function ReviewPage() {
  return (
    <Suspense fallback={<p className="text-muted">Loading…</p>}>
      <ReviewDocument />
    </Suspense>
  );
}
