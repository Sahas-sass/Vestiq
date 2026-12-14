import { Suspense } from "react";

import { ResolveLink } from "./ResolveLink";

/** GS1 Digital Link (GTIN + batch), the address inside a passport's QR code. */
export default function DigitalLinkPage() {
  return (
    <Suspense fallback={<p className="m-auto p-8 text-muted">Opening passport…</p>}>
      <ResolveLink />
    </Suspense>
  );
}
