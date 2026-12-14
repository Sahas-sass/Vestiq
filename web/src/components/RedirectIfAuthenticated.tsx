"use client";

import { useRouter } from "next/navigation";
import { useEffect } from "react";

import { useAuth } from "@/components/AuthProvider";
import { homeFor } from "@/lib/pages";

/** Sends signed-in users away from the login / register pages. */
export function RedirectIfAuthenticated({ children }: { children: React.ReactNode }) {
  const { user } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (user) router.replace(homeFor(user.role));
  }, [user, router]);

  return <>{children}</>;
}
