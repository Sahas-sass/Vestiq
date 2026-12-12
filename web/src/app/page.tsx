import { HealthStatus } from "@/components/HealthStatus";

const STEPS = ["Upload", "Extract", "Review", "Calculate", "Gap check", "Passport"];

export default function DashboardPage() {
  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight">Dashboard</h1>
        <p className="mt-1 text-stone-600">
          Turn bills, invoices and certificates into verified carbon data and buyer-ready Digital
          Product Passports.
        </p>
      </div>

      <ol className="flex flex-wrap gap-2 text-sm">
        {STEPS.map((step, i) => (
          <li key={step} className="rounded-full border border-stone-200 bg-white px-3 py-1">
            <span className="text-stone-400">{i + 1}.</span> {step}
          </li>
        ))}
      </ol>

      <div className="max-w-sm">
        <HealthStatus />
      </div>
    </div>
  );
}
