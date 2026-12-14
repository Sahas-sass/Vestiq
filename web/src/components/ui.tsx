import type { DocumentStatus } from "@/lib/api";

export function Card({ children, className = "" }: { children: React.ReactNode; className?: string }) {
  return <section className={`rounded-2xl border border-line bg-white p-5 sm:p-6 ${className}`}>{children}</section>;
}

export function SampleTag() {
  return (
    <span className="shrink-0 rounded-full bg-mist px-2.5 py-1 text-xs font-medium text-muted">Sample data</span>
  );
}

export const STATUS: Record<DocumentStatus, { label: string; dot: string }> = {
  uploaded: { label: "Waiting", dot: "bg-stone-400" },
  processing: { label: "Processing", dot: "bg-stone-400" },
  needs_review: { label: "Needs review", dot: "bg-amber-500" },
  verified: { label: "Verified", dot: "bg-scope2" },
  failed: { label: "Failed", dot: "bg-red-600" },
};

export function StatusLabel({ status }: { status: DocumentStatus }) {
  return (
    <span className="inline-flex items-center gap-2 whitespace-nowrap">
      <span className={`size-2 rounded-full ${STATUS[status].dot}`} aria-hidden />
      {STATUS[status].label}
    </span>
  );
}
