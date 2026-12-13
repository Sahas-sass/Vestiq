"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

import { useAuth } from "@/components/AuthProvider";

const LINKS = [
  { href: "/", label: "Dashboard" },
  { href: "/documents", label: "Documents" },
];

export function NavBar() {
  const pathname = usePathname();
  const { status, user, logout } = useAuth();

  return (
    <header className="border-b border-stone-200 bg-white">
      <nav className="mx-auto flex max-w-5xl items-center gap-6 px-6 py-4">
        <Link href="/" className="text-lg font-bold tracking-tight text-emerald-800">
          Vestiq
        </Link>
        {status === "authenticated" && (
          <>
            <ul className="flex gap-4 text-sm">
              {LINKS.map((link) => (
                <li key={link.href}>
                  <Link
                    href={link.href}
                    className={
                      pathname === link.href
                        ? "font-medium text-stone-900"
                        : "text-stone-500 hover:text-stone-900"
                    }
                  >
                    {link.label}
                  </Link>
                </li>
              ))}
            </ul>
            <div className="ml-auto flex items-center gap-4 text-sm">
              <span className="flex items-center gap-2 text-stone-600">
                <span>
                  <span className="font-medium text-stone-900">{user.tenant.name}</span> ·{" "}
                  {user.full_name}
                </span>
                <span className="rounded-full bg-stone-100 px-2 py-0.5 text-xs font-medium text-stone-600">
                  {user.role.replace("_", " ")}
                </span>
              </span>
              <button onClick={logout} className="text-stone-500 hover:text-stone-900">
                Sign out
              </button>
            </div>
          </>
        )}
      </nav>
    </header>
  );
}
