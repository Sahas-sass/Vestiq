"use client";

import Link from "next/link";

import { useAuth } from "@/components/AuthProvider";
import { ArrowIcon } from "@/components/icons";

const STYLE = {
  dark: "bg-forest text-volt hover:bg-ink",
  volt: "bg-volt text-forest hover:bg-white",
};

/** "Log in" for visitors, "Open dashboard" for people who already have a session. */
export function AuthCta({ tone = "dark" }: { tone?: keyof typeof STYLE }) {
  const signedIn = useAuth().status === "authenticated";
  return (
    <Link
      href={signedIn ? "/dashboard" : "/login"}
      className={`inline-flex h-12 items-center gap-2 rounded-full px-6 text-sm font-medium whitespace-nowrap transition-colors ${STYLE[tone]}`}
    >
      {signedIn ? "Open dashboard" : "Log in"}
      <ArrowIcon />
    </Link>
  );
}
