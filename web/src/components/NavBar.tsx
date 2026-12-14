"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

import { useAuth } from "@/components/AuthProvider";
import { Logo } from "@/components/Logo";

const LINKS = [
  { href: "/dashboard", label: "Dashboard" },
  { href: "/documents", label: "Documents" },
  { href: "/passports", label: "Passports" },
];

export function NavBar() {
  const pathname = usePathname();
  const { status, user, logout } = useAuth();

  return (
    <header className="border-b border-line bg-white">
      <nav className="mx-auto flex max-w-6xl flex-wrap items-center gap-x-8 gap-y-2 px-4 py-3 sm:px-6">
        <Logo href="/dashboard" />
        {status === "authenticated" && (
          <>
            <ul className="order-last flex w-full gap-1 text-sm sm:order-none sm:w-auto">
              {LINKS.map((link) => {
                const active = pathname.startsWith(link.href);
                return (
                  <li key={link.href}>
                    <Link
                      href={link.href}
                      aria-current={active ? "page" : undefined}
                      className={`block rounded-full px-4 py-2 font-medium ${
                        active ? "bg-forest text-volt" : "text-muted hover:text-ink"
                      }`}
                    >
                      {link.label}
                    </Link>
                  </li>
                );
              })}
            </ul>
            <div className="ml-auto flex items-center gap-4 text-sm">
              <div className="hidden text-right leading-tight md:block">
                <p className="font-medium">{user.tenant.name}</p>
                <p className="text-muted">
                  {user.full_name}, {user.role.replace("_", " ")}
                </p>
              </div>
              <button
                onClick={logout}
                className="rounded-full border border-line px-4 py-2 font-medium hover:border-forest"
              >
                Log out
              </button>
            </div>
          </>
        )}
      </nav>
    </header>
  );
}
