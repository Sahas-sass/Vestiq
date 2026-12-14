import type { Metadata } from "next";
import { Suspense } from "react";

import { Logo } from "@/components/Logo";

import { PassportView } from "./PassportView";

export const metadata: Metadata = { title: "Digital Product Passport · Vestiq" };

export default function PassportPage() {
  return (
    <div className="flex-1 bg-mist [print-color-adjust:exact] print:bg-white">
      <header className="border-b border-line bg-white">
        <div className="mx-auto flex max-w-3xl items-center justify-between px-4 py-3 sm:px-6">
          <Logo />
          <p className="text-sm text-muted">Digital Product Passport</p>
        </div>
      </header>
      <main className="mx-auto max-w-3xl px-4 py-6 sm:px-6 sm:py-10">
        <Suspense fallback={<p className="text-muted">Loading passport…</p>}>
          <PassportView />
        </Suspense>
      </main>
    </div>
  );
}
