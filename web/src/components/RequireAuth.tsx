"use client";

import { usePathname, useRouter } from "next/navigation";
import { useEffect } from "react";

import { useAuth } from "@/components/AuthProvider";
import { homeFor, pagesFor } from "@/lib/pages";

/** Shows a page only to signed-in people whose role may open it. Others go to their own home page. */
export function RequireAuth({ children }: { children: React.ReactNode }) {
  const { status, user } = useAuth();
  const pathname = usePathname();
  const router = useRouter();
  const allowed = user !== null && pagesFor(user.role).some((page) => pathname.startsWith(page.href));

  useEffect(() => {
    if (status === "anonymous") router.replace("/login");
    if (user && !allowed) router.replace(homeFor(user.role));
  }, [status, user, allowed, router]);

  if (!allowed) {
    return <p className="text-muted">Loading…</p>;
  }
  return <>{children}</>;
}
