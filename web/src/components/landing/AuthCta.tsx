"use client";

import Link from "next/link";

import { useAuth } from "@/components/AuthProvider";
import { ArrowIcon } from "@/components/icons";
import { homeFor } from "@/lib/pages";

const STYLE = {
  dark: "bg-forest text-volt hover:bg-ink",
  volt: "bg-volt text-forest hover:bg-white",
};

/** "Log in" for visitors, "Open Vestiq" for people who already have a session. */
export function AuthCta({ tone = "dark" }: { tone?: keyof typeof STYLE }) {
  const { user } = useAuth();
  return (
    <Link
      href={user ? homeFor(user.role) : "/login"}
      className={`inline-flex h-12 items-center gap-2 rounded-full px-6 text-sm font-medium whitespace-nowrap transition-colors ${STYLE[tone]}`}
    >
      {user ? "Open Vestiq" : "Log in"}
      <ArrowIcon />
    </Link>
  );
}
