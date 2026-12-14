type IconProps = { className?: string };

export function ArrowIcon({ className = "size-4" }: IconProps) {
  return (
    <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.5" className={className} aria-hidden>
      <path d="M2 8h12M9.5 3.5 14 8l-4.5 4.5" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

export function UploadIcon({ className = "size-5" }: IconProps) {
  return (
    <svg viewBox="0 0 20 20" fill="none" stroke="currentColor" strokeWidth="1.5" className={className} aria-hidden>
      <path d="M10 13V3m0 0L6 7m4-4 4 4M3 13v3a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1v-3" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

/** Green tick, red exclamation mark, or an amber one for minor gaps. */
export function CheckIcon({ passed, minor }: { passed: boolean; minor?: boolean }) {
  const color = passed ? "fill-scope2" : minor ? "fill-amber-600" : "fill-red-600";
  return (
    <svg
      viewBox="0 0 20 20"
      className="size-5 shrink-0"
      role="img"
      aria-label={passed ? "Passed" : minor ? "Minor gap" : "Gap"}
    >
      <circle cx="10" cy="10" r="10" className={color} />
      <path
        d={passed ? "m6 10 3 3 5-6" : "M10 5v6M10 14.500v.010"}
        fill="none"
        stroke="#fff"
        strokeWidth="2"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}
