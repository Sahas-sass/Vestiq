import { Suspense } from "react";

import { NavBar } from "@/components/NavBar";
import { RequireAuth } from "@/components/RequireAuth";

export default function AppLayout({ children }: LayoutProps<"/">) {
  return (
    <div className="flex flex-1 flex-col bg-mist">
      {/* NavBar and RequireAuth read the current path, which is unknown while pages like /documents/[id] prerender */}
      <Suspense fallback={<div className="h-[65px] border-b border-line bg-white" />}>
        <NavBar />
      </Suspense>
      <main className="mx-auto w-full max-w-6xl flex-1 px-4 py-8 sm:px-6 sm:py-10">
        <Suspense fallback={<p className="text-muted">Loading…</p>}>
          <RequireAuth>{children}</RequireAuth>
        </Suspense>
      </main>
    </div>
  );
}
