import Link from "next/link";

export function Logo({ href = "/", light = false }: { href?: string; light?: boolean }) {
  return (
    <Link
      href={href}
      className={`inline-flex items-center gap-2 text-lg font-semibold tracking-tight ${light ? "text-white" : "text-ink"}`}
    >
      <svg viewBox="0 0 32 32" className="size-8" aria-hidden>
        <circle cx="16" cy="16" r="16" className="fill-volt" />
        <path d="M8 9h6l3 9 3-9h4l-6 15h-4z" className="fill-forest" />
      </svg>
      Vestiq
    </Link>
  );
}
