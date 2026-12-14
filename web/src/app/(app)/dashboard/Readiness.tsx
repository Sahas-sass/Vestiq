import { SampleTag } from "@/components/ui";
import type { ReadinessCheck } from "@/lib/sample";

export function Readiness({ score, checks }: { score: number; checks: ReadinessCheck[] }) {
  const gaps = checks.filter((c) => !c.passed).length;
  return (
    <>
      <div className="flex items-start justify-between gap-4">
        <div>
          <h2 className="text-lg font-semibold">Buyer readiness</h2>
          <p className="text-sm text-muted">
            {gaps === 0 ? "No gaps left" : `${gaps} ${gaps === 1 ? "gap" : "gaps"} to close`}
          </p>
        </div>
        <SampleTag />
      </div>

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

      <ul className="mt-6 space-y-3 text-sm">
        {checks.map((check) => (
          <li key={check.title} className="flex gap-3">
            <CheckIcon passed={check.passed} />
            <div>
              <p className="font-medium">{check.title}</p>
              <p className="text-muted">{check.detail}</p>
            </div>
          </li>
        ))}
      </ul>
    </>
  );
}

function CheckIcon({ passed }: { passed: boolean }) {
  return (
    <svg viewBox="0 0 20 20" className="mt-0.5 size-5 shrink-0" role="img" aria-label={passed ? "Passed" : "Gap"}>
      <circle cx="10" cy="10" r="10" className={passed ? "fill-scope2" : "fill-red-600"} />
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
