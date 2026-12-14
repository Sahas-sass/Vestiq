import { CheckIcon } from "@/components/icons";
import type { ReadinessOut } from "@/lib/api";

export function Readiness({ score, checks, showFixes }: ReadinessOut & { showFixes: boolean }) {
  const gaps = checks.filter((c) => !c.passed);
  const passed = checks.filter((c) => c.passed);
  return (
    <>
      <h2 className="text-lg font-semibold">Buyer readiness</h2>
      <p className="text-sm text-muted">
        {gaps.length === 0 ? "No gaps left" : `${gaps.length} ${gaps.length === 1 ? "gap" : "gaps"} to close`}
      </p>

      <div className="relative mx-auto mt-4 w-48">
        <svg viewBox="0 0 160 90" className="block w-full" aria-hidden>
          <g fill="none" strokeWidth="14" strokeLinecap="round">
            <path d="M12 80a68 68 0 0 1 136 0" className="stroke-line" />
            {score > 0 && (
              <path
                d="M12 80a68 68 0 0 1 136 0"
                pathLength="100"
                strokeDasharray={`${score} 200`}
                className="stroke-scope2"
              />
            )}
          </g>
        </svg>
        <p className="absolute inset-x-0 bottom-0 text-center text-4xl font-semibold tracking-tight">{score}%</p>
      </div>

      {gaps.length > 0 && (
        <ul className="mt-6 space-y-4 text-sm">
          {gaps.map((check) => (
            <li key={check.id} className="flex gap-3">
              <CheckIcon passed={false} minor={check.severity === "low" || check.severity === "medium"} />
              <div>
                <p className="font-medium">{check.title}</p>
                <p className="text-muted">{check.detail}</p>
                {showFixes && <p className="mt-1">{check.fix}</p>}
              </div>
            </li>
          ))}
        </ul>
      )}
      <ul className="mt-5 space-y-2 border-t border-line pt-5 text-sm">
        {passed.map((check) => (
          <li key={check.id} className="flex gap-3" title={`${check.detail} (${check.reference})`}>
            <CheckIcon passed />
            {check.title}
          </li>
        ))}
      </ul>
    </>
  );
}
