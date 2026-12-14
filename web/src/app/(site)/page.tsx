import Link from "next/link";

import { AuthCta } from "@/components/landing/AuthCta";
import { HeroArt } from "@/components/landing/HeroArt";
import { Logo } from "@/components/Logo";

const WRAP = "mx-auto w-full max-w-6xl px-4 sm:px-6";

const NAV = [
  { href: "#how", label: "How it works" },
  { href: "#features", label: "Features" },
  { href: "#start", label: "Get started" },
];

const TICKER = [
  "Scope 2 electricity",
  "Recycled fabric claims",
  "GRS certificates",
  "Compliance gaps",
  "Digital Product Passports",
];

const EXTRACTED = [
  { label: "Electricity used", value: "48,250 kWh", confidence: 98 },
  { label: "Billing period", value: "Nov 2026", confidence: 95 },
  { label: "Account number", value: "0401928374", confidence: 82 },
];

const STEPS = [
  { title: "Upload", text: "Add a bill, invoice or certificate as a PDF or photo." },
  { title: "Review", text: "Check the values we read and fix anything that looks off." },
  { title: "Measure", text: "See your CO₂e and what is still missing for the buyer." },
  { title: "Share", text: "Send one QR code that opens the verified passport." },
];

const FEATURES = [
  {
    title: "Carbon footprint",
    text: "Electricity and fabric turned into Scope 2 and Scope 3 emissions, month by month.",
    art: <CarbonArt />,
  },
  {
    title: "Compliance gaps",
    text: "A readiness score against EU requirements, with the exact document that closes each gap.",
    art: <GapArt />,
  },
  {
    title: "Product passport",
    text: "Materials, certificates and emissions on one public page your buyer opens by QR code.",
    art: <PassportArt />,
  },
];

export default function LandingPage() {
  return (
    <>
      <div className="hidden bg-forest text-sm text-white sm:block">
        <div className={`${WRAP} flex items-stretch justify-between`}>
          <p className="py-2.5">Built for apparel factories in Sri Lanka</p>
          <p className="relative bg-volt py-2.5 pr-2 pl-6 font-medium text-forest [clip-path:polygon(14px_0,100%_0,100%_100%,0_100%)]">
            Ready for EU buyers
          </p>
        </div>
      </div>

      <header className="sticky top-0 z-10 border-b border-line bg-white">
        <nav className={`${WRAP} flex items-center justify-between gap-6 py-3`}>
          <Logo />
          <ul className="hidden gap-8 text-sm text-muted md:flex">
            {NAV.map((link) => (
              <li key={link.href}>
                <a href={link.href} className="py-2 underline-offset-8 hover:text-ink hover:underline">
                  {link.label}
                </a>
              </li>
            ))}
          </ul>
          <AuthCta />
        </nav>
      </header>

      <main>
        <section className="relative overflow-hidden bg-mist">
          <Dots className="top-0 left-1/2" />
          <Dots className="bottom-0 left-[18%]" />
          <div className={`${WRAP} relative grid items-center gap-10 py-14 md:grid-cols-2 md:py-20`}>
            <div>
              <Eyebrow>ESG compliance for apparel SMEs</Eyebrow>
              <h1 className="mt-4 text-4xl leading-[1.08] font-semibold tracking-tight text-balance sm:text-5xl">
                Turn factory paperwork into proof your buyers trust
              </h1>
              <p className="mt-5 max-w-md text-lg leading-relaxed text-muted">
                Upload your bills, invoices and certificates. Vestiq turns them into carbon data and a
                Digital Product Passport.
              </p>
              <div className="mt-8 flex flex-wrap items-center gap-x-8 gap-y-4">
                <AuthCta />
                <Link
                  href="/register"
                  className="py-2 text-sm font-medium text-forest underline underline-offset-4 hover:text-ink"
                >
                  Create a factory account
                </Link>
              </div>
            </div>
            <HeroArt />
          </div>
        </section>

        <div className="overflow-hidden bg-forest py-5 text-white">
          <div className="flex w-max animate-ticker motion-reduce:animate-none">
            {[0, 1, 2, 3].map((copy) => (
              <ul key={copy} aria-hidden={copy > 0} className="flex shrink-0">
                {TICKER.map((item) => (
                  <li key={item} className="flex items-center gap-10 pr-10 text-xl font-medium whitespace-nowrap">
                    {item}
                    <Burst />
                  </li>
                ))}
              </ul>
            ))}
          </div>
        </div>

        <section id="how" className="scroll-mt-20 py-16 sm:py-24">
          <div className={WRAP}>
            <div className="text-center">
              <Eyebrow center>How it works</Eyebrow>
              <h2 className="mx-auto mt-4 max-w-xl text-3xl leading-tight font-semibold tracking-tight text-balance sm:text-4xl">
                From a paper bill to a verified record
              </h2>
            </div>

            <div className="mt-12 grid items-center gap-10 md:grid-cols-2 md:gap-16">
              <BillPreview />
              <div>
                <p className="text-lg leading-relaxed text-muted">
                  Vestiq reads each document and shows how sure it is of every value. You confirm the
                  numbers, and each confirmed record is locked into an audit trail.
                </p>
                <dl className="mt-8 space-y-6">
                  {EXTRACTED.map((field) => (
                    <div key={field.label}>
                      <div className="flex justify-between gap-4 text-sm font-medium">
                        <dt>{field.label}</dt>
                        <dd className="tabular-nums">{field.confidence}% sure</dd>
                      </div>
                      <div className="relative mt-3 h-1.5 rounded-full bg-line" aria-hidden>
                        <div className="h-full rounded-full bg-forest" style={{ width: `${field.confidence}%` }} />
                        <span
                          className="absolute top-1/2 size-5 -translate-1/2 rounded-full border-4 border-volt bg-white"
                          style={{ left: `${field.confidence}%` }}
                        />
                      </div>
                    </div>
                  ))}
                </dl>
                <p className="mt-6 text-sm text-muted">Example values from a sample bill.</p>
              </div>
            </div>

            <ol className="mt-16 grid gap-8 sm:grid-cols-2 lg:grid-cols-4 lg:gap-0">
              {STEPS.map((step) => (
                <li key={step.title} className="border-l border-forest/40 pl-6">
                  <Mark className="-ml-[34px] mb-3 bg-white" />
                  <h3 className="text-2xl font-semibold tracking-tight">{step.title}</h3>
                  <p className="mt-2 pr-4 text-muted">{step.text}</p>
                </li>
              ))}
            </ol>
          </div>
        </section>

        <section id="features" className="scroll-mt-16 bg-forest text-white">
          <Hatch />
          <div className={`${WRAP} py-16 sm:py-20`}>
            <Eyebrow light>Features</Eyebrow>
            <h2 className="mt-4 max-w-lg text-3xl leading-tight font-semibold tracking-tight text-balance sm:text-4xl">
              Everything a buyer asks for, in one place
            </h2>
            <div className="mt-10 grid gap-5 md:grid-cols-3">
              {FEATURES.map((feature, i) => {
                const lit = i === 1;
                return (
                  <article
                    key={feature.title}
                    className={`flex flex-col gap-3 rounded-3xl p-3 ${lit ? "bg-volt text-ink" : "bg-forest-light"}`}
                  >
                    <div className={`overflow-hidden rounded-2xl bg-mist ${lit ? "md:order-last" : ""}`}>
                      {feature.art}
                    </div>
                    <div className={`flex-1 rounded-2xl border p-5 ${lit ? "border-forest/30" : "border-white/25"}`}>
                      <h3 className={`border-b pb-3 text-lg font-semibold ${lit ? "border-forest/30" : "border-white/25"}`}>
                        {feature.title}
                      </h3>
                      <p className={`mt-3 leading-relaxed ${lit ? "text-ink" : "text-white/85"}`}>{feature.text}</p>
                    </div>
                  </article>
                );
              })}
            </div>
          </div>
          <Hatch />
        </section>

        <section id="start" className="scroll-mt-20 py-16 sm:py-24">
          <div className={`${WRAP} flex flex-col items-center text-center`}>
            <Eyebrow center>Get started</Eyebrow>
            <h2 className="mt-4 max-w-xl text-3xl leading-tight font-semibold tracking-tight text-balance sm:text-4xl">
              Buyer waiting? Start with one electricity bill
            </h2>
            <div className="mt-8 flex flex-wrap items-center justify-center gap-x-8 gap-y-4">
              <AuthCta />
              <Link
                href="/register"
                className="py-2 text-sm font-medium text-forest underline underline-offset-4 hover:text-ink"
              >
                Create a factory account
              </Link>
            </div>
          </div>
        </section>
      </main>

      <footer className="bg-forest text-sm text-white/85">
        <div className={`${WRAP} flex flex-wrap items-center justify-between gap-4 py-8`}>
          <Logo light />
          <p>Made by team Nexio for GEVEO Ignite</p>
        </div>
      </footer>
    </>
  );
}

/** Brand motif: a full circle followed by two half circles. */
function Mark({ className = "", light = false }: { className?: string; light?: boolean }) {
  return (
    <svg viewBox="0 0 34 18" className={`h-4 w-[30px] ${className}`} aria-hidden>
      <path d="M17 0a9 9 0 0 1 0 18ZM25 0a9 9 0 0 1 0 18Z" className={light ? "fill-white" : "fill-forest"} />
      <circle cx="9" cy="9" r="9" className="fill-volt" />
    </svg>
  );
}

function Eyebrow({ children, light, center }: { children: React.ReactNode; light?: boolean; center?: boolean }) {
  return (
    <p className={`flex items-center gap-3 font-medium ${center ? "justify-center" : ""}`}>
      <Mark light={light} />
      {children}
    </p>
  );
}

function Burst() {
  return (
    <svg viewBox="0 0 24 24" className="size-6 stroke-volt" strokeWidth="2" strokeLinecap="round" aria-hidden>
      <path d="M12 2v20M2 12h20M5 5l14 14M19 5 5 19" />
    </svg>
  );
}

function Dots({ className }: { className: string }) {
  return (
    <div
      aria-hidden
      className={`absolute h-12 w-36 bg-[radial-gradient(#d5dad7_3.5px,transparent_4px)] bg-[size:20px_16px] ${className}`}
    />
  );
}

function Hatch() {
  return (
    <div
      aria-hidden
      className="h-7 bg-[repeating-linear-gradient(135deg,transparent_0_9px,rgb(255_255_255/0.16)_9px_10px)]"
    />
  );
}

function BillPreview() {
  return (
    <div className="rounded-3xl bg-forest p-5 sm:p-8">
      <div className="rounded-2xl bg-white p-5 sm:p-6">
        <div className="flex items-start justify-between gap-4">
          <div>
            <p className="font-semibold">Electricity bill</p>
            <p className="text-sm text-muted">Demo Factory, Colombo</p>
          </div>
          <span className="rounded-full bg-mist px-3 py-1 text-xs font-medium text-muted">Sample</span>
        </div>
        <dl className="mt-5 text-sm">
          {EXTRACTED.map((field, i) => (
            <div
              key={field.label}
              className={`flex justify-between gap-4 rounded-lg px-3 py-2.5 ${i === 0 ? "bg-volt font-semibold" : "border-b border-line"}`}
            >
              <dt>{field.label}</dt>
              <dd className="tabular-nums">{field.value}</dd>
            </div>
          ))}
        </dl>
        <p className="mt-5 flex items-center gap-2 text-sm font-medium text-forest">
          <svg viewBox="0 0 20 20" className="size-5" aria-hidden>
            <circle cx="10" cy="10" r="10" className="fill-forest" />
            <path d="m6 10 3 3 5-6" fill="none" className="stroke-volt" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
          </svg>
          Confirmed by the factory manager
        </p>
      </div>
    </div>
  );
}

function CarbonArt() {
  return (
    <svg viewBox="0 0 300 170" className="block w-full" aria-hidden>
      <path d="M30 140H270" stroke="#c9d2cc" />
      {[96, 84, 88, 66, 52].map((h, i) => (
        <g key={i} transform={`translate(${48 + i * 45} 0)`}>
          <rect y={140 - h} width="24" height={h} className="fill-scope2" />
          <path d={`M0 ${138 - h}v-${h / 4 - 4}q0-4 4-4h16q4 0 4 4v${h / 4 - 4}z`} className="fill-scope3" />
        </g>
      ))}
    </svg>
  );
}

function GapArt() {
  return (
    <svg viewBox="0 0 300 170" className="block w-full" aria-hidden>
      <g fill="none" strokeWidth="18" strokeLinecap="round">
        <path d="M80 130a70 70 0 0 1 140 0" stroke="#d5dcd7" />
        <path d="M80 130a70 70 0 0 1 140 0" pathLength="100" strokeDasharray="72 100" className="stroke-forest" />
      </g>
      <circle cx="194.600" cy="75.800" r="15" fill="#fff" className="stroke-volt" strokeWidth="6" />
      <path d="m133 118 12 12 23-27" fill="none" className="stroke-forest" strokeWidth="7" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

function PassportArt() {
  return (
    <svg viewBox="0 0 300 170" className="block w-full" aria-hidden>
      <rect x="104" y="22" width="92" height="160" rx="14" className="fill-ink" />
      <rect x="110" y="29" width="80" height="150" rx="8" fill="#fff" />
      <path d="M110 37q0-8 8-8h64q8 0 8 8v48h-80z" className="fill-volt" />
      <path d="m137 41 8-4q5 5 10 0l8 4 8 11-8 5-3-3v24h-20V54l-3 3-8-5z" className="fill-forest" />
      <rect x="118" y="97" width="44" height="6" rx="3" className="fill-forest" />
      <rect x="118" y="110" width="64" height="4" rx="2" fill="#c5cec8" />
      <rect x="118" y="120" width="54" height="4" rx="2" fill="#c5cec8" />
      <rect x="118" y="135" width="64" height="20" rx="10" className="fill-forest" />
      <path d="m144 145 4 4 8-8" fill="none" className="stroke-volt" strokeWidth="2.500" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}
