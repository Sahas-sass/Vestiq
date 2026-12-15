# Vestiq

**Vestiq helps small apparel factories prove their carbon and recycled-fabric claims to European buyers.**

A factory uploads the papers it already has: electricity bills, fabric invoices and certificates.
AI reads them, a person confirms every value, and Vestiq calculates the carbon footprint, shows what
proof is missing, and creates a **Digital Product Passport** that a buyer opens with a QR code.

Built by team Nexio for GEVEO Ignite 2026. It is a working prototype, tested on fictional sample documents.

![Vestiq dashboard showing 70% readiness because a recycled fabric claim has no certificate](docs/images/dashboard.png)

## Contents

- [The problem](#the-problem)
- [What Vestiq does](#what-vestiq-does)
- [Run the demo](#run-the-demo)
- [How it works](#how-it-works)
- [Limits](#limits)
- [Development](#development)
- [Business plan](#business-plan)
- [Status](#status)

## The problem

**A certificate on its own is not proof.** In October 2020 the organic textile standard GOTS announced
that 20,000 tonnes of cotton in India had fake certificates. Their QR codes opened a copy of the
government website. GOTS banned 11 companies. [[1]](#sources)

**European rules are arriving in steps:**

| When | What |
|---|---|
| 27 September 2026 | In force: generic claims such as "eco" or "green" are banned unless the seller can prove them [[2]](#sources) |
| December 2026 | EU research drafts propose a footprint and recycled content in textile passports [[3]](#sources) |
| Q4 2027 | Planned adoption of the textile rules. The Commission says the date may move [[4]](#sources) |
| Around 2029 | Likely start, if the rules apply at least 18 months after they enter into force [[3]](#sources) |

**Sri Lanka is exposed.** Apparel exports to the EU were US$1.58 billion in 2025, 31% of the
US$5.02 billion total [[5]](#sources). Many small firms still depend on manual systems and scattered
data [[6]](#sources).

## What Vestiq does

| Feature | What it means |
|---|---|
| Document reading | Google Gemini reads PDFs and photos. A built-in reader is the fallback for PDFs with known labels |
| Human review | Every value is compared with the original and confirmed by a person. Uncertain values are highlighted |
| Carbon footprint | Scope 2 from electricity, and Scope 3 from fabric fibre, by month |
| Readiness score | Eight checks show which proof is missing and how to fix it |
| Certificate matching | Compares number, company, standard, dates and fibres with the invoice |
| Audit trail | Each confirmed record is linked to the one before it by a SHA-256 hash. Changes are detected |
| Product passport | Public page, GS1 Digital Link QR code and JSON-LD download. Refused while important proof is missing |
| Roles | Factory staff, suppliers and buyers each see only what they need |

| Review a document | Share the passport |
|---|---|
| ![An electricity bill next to the values read from it](docs/images/review.png) | ![A product passport showing 0.85 kg CO2e per piece](docs/images/passport.png) |

## Run the demo

You need Python 3.11+ and Node 20+. Docker, Postgres and Redis are **not** needed.

**First time only** (Windows PowerShell, from the repository root):

```powershell
Copy-Item .env.example .env
cd api
python -m venv .venv
.venv\Scripts\pip install -r requirements-dev.txt
cd ..
```

**Start it:**

```powershell
powershell -ExecutionPolicy Bypass -File scripts\start_demo.ps1 -Reset
```

Open http://localhost:3000. `-Reset` deletes the local demo data and loads a fresh copy. Leave it out to
keep your data. Press Ctrl+C to stop.

| Login | Role | Opens |
|---|---|---|
| `manager@demo.vestiq.lk` | Factory manager | Dashboard, Documents, Passports |
| `supplier@demo.vestiq.lk` | Fabric mill | Documents, only its own uploads |
| `buyer@demo.vestiq.lk` | Brand | Dashboard and Passports, read-only |

The password is `demo1234`, unless you set `DEMO_PASSWORD` in `.env`.

### Demo steps

The files are in `samples/documents/`. Three earlier months are already loaded.

| Step | Do this | Readiness |
|---|---|---|
| 1 | Log in as the manager | 75% |
| 2 | Upload and confirm `ceb_electricity_bill_2026-11.pdf` as a utility bill | 95% |
| 3 | Upload and confirm `recycled_fabric_invoice_SLT-2026-1187.pdf` as a fabric invoice | 70% |
| 4 | Upload and confirm `grs_certificate_SPECIMEN-2026-0417.pdf` as a certificate | 95% |
| 5 | Create a passport from that invoice: 12,000 pieces, 40% of production, GTIN `9521234543213` | 0.85 kg CO₂e per piece |

The score stops at 95% because no wastewater report is uploaded.

### Scan the QR code with a phone

A QR code made on `localhost` does not open on a phone. Set a new `DEMO_PASSWORD` in `.env`, start the
app with `-Reset`, run `ngrok http 3000` in a second terminal, and use its https address for the whole demo.

### AI reading

Put a Google Gemini key in `.env` as `LLM_API_KEY`. Documents are then sent to Google to be read. Without a
key, or if the service fails, the built-in reader handles the sample PDFs. Photos and PDFs with
other labels need their values typed in.

## How it works

```
Upload → Read → Confirm → Lock → Calculate → Check → Passport
```

| Part | Built with |
|---|---|
| Website | Next.js, React, Tailwind CSS, pdf.js |
| API | FastAPI, SQLAlchemy, Pydantic |
| Data | PostgreSQL, or SQLite in the no-Docker demo |
| Background work | Celery and Redis, or inside the API in the no-Docker demo |
| Document reading | Google Gemini, with pypdf as the fallback |

### Example calculation

The activity data below is fictional. The emission factors are real and published.

| Step | Calculation | kg CO₂e |
|---|---|---|
| Electricity for the batch | 48,250 kWh × 0.4242 × 40% share | 8,187.1 |
| Recycled cotton | 2,400 kg × 60% × 0.381 | 548.6 |
| Recycled polyester | 2,400 kg × 40% × 1.56 | 1,497.6 |
| **Total** | ÷ 12,000 pieces = **0.85 kg each** | **10,233.3** |

Every factor and its source is in [`factors.json`](data/emission_factors/factors.json). The readiness checks are in
[`espr_dpp.yaml`](rules/espr_dpp.yaml).

### Tested with bad evidence

Run on 15 December 2026 on a separate copy, with specimen documents:

| Test | Result |
|---|---|
| Certificate of another company | Stopped, score stays at 70% |
| Certificate that expired before the invoice | Stopped, score stays at 70% |
| Passport without a valid certificate | Refused |
| Electricity value changed directly in the database | Detected, the passport shows a red warning |
| Perfect forgery with every detail right | **Not detected yet.** This needs a check with the certificate issuer |

## Limits

- **Not the full footprint.** Fuel (Scope 1), spinning, knitting, dyeing and transport are not included.
- **Not legal compliance.** The readiness score is our own checklist. The EU has not adopted its textile passport rules.
- **Not tested on real factory documents yet.**
- The manager enters the batch's share of production. Vestiq does not check it.
- The audit trail is a hash chain in our database, not a blockchain. Someone who controls the server could rebuild the whole chain.
- There is no screen to invite team members, suppliers or buyers yet.

## Development

### Repository

```
api/        FastAPI backend, database migrations and tests
web/        Next.js website and public passport pages
rules/      Readiness checks (YAML)
data/       Emission factors with sources
samples/    Fictional documents for the demo and tests
scripts/    Demo launcher and sample document generator
infra/      Production settings and checklist
docs/       Architecture notes and screenshots
```

### Run with Postgres and Redis

Needs Docker Desktop.

```bash
cp .env.example .env
docker compose up -d --wait          # Postgres on 5433, Redis on 6379

cd api
python -m venv .venv
.venv\Scripts\activate               # macOS/Linux: source .venv/bin/activate
pip install -r requirements-dev.txt
alembic upgrade head                 # create tables
python -m app.seed                   # optional: demo logins and history
uvicorn app.main:app --reload --port 8000
```

In a second terminal, inside `api/` with the environment active:

```bash
celery -A app.workers.celery_app worker --pool=solo --loglevel=info
```

In a third terminal:

```bash
cd web
npm install
npm run dev
```

The API documentation is at http://localhost:8000/docs.

### Develop without Docker

Run `python -m app.local --reload` in `api/` and `npm run dev` in `web/`. Tables are created from the
models, so add `--reset` after you change one.

### Useful commands

| Task | Command |
|---|---|
| Run the API tests (109) | `pytest` in `api/` |
| Check the API code | `ruff check .` in `api/` |
| Check the web code | `npm run lint` in `web/` |
| New migration | `alembic revision --autogenerate -m "message"` in `api/` |
| Make the sample PDFs again | `python ../scripts/generate_sample_documents.py` in `api/` |

### Production

See [`infra/README.md`](infra/README.md). With `APP_ENV=production` the API does not start unless `JWT_SECRET` is
strong and `CORS_ORIGINS` lists explicit `https://` addresses. Never load the demo logins in production.

## Business plan

These are plans, not results. Vestiq has no paying customers yet.

| | |
|---|---|
| Customer | Small and medium apparel factories, then their fabric mills |
| First market | About 300 apparel manufacturers in Sri Lanka [[7]](#sources) |
| Price | Basic US$150 a month, Pro US$400 a month with passports |
| AI cost | About US$0.0008 per document, measured on the three samples |
| Year 1 goal | 16 Pro factories, a run rate of US$76,800 a year |
| Next 90 days | Pilot with three factories, check certificates with the issuer, move to cloud hosting |

## Status

**Working:** document upload and reading, review, carbon calculation, readiness checks, audit trail,
passports with QR codes, three role views, and the no-Docker demo.

**Next:**

- [ ] Test on real factory documents
- [ ] Check certificates with the issuer
- [ ] Hosted deployment
- [ ] Invite team members, suppliers and buyers
- [ ] Scope 1 fuel, and Scope 3 beyond fibre

## Sources

1. [GOTS press release, 30 October 2020](https://global-standards.org/news/gots-press-release-gots-detects-evidence-of-organic-cotton-fraud-in-india)
2. [Mayer Brown on Directive (EU) 2024/825, 27 October 2026](https://www.mayerbrown.com/en/insights/publications/2026/10/the-eu-directive-on-empowering-consumers-for-the-green-transition-two-years-on-what-it-requires-and-where-the-member-states-stand)
3. [Carbonfact on the JRC textile studies, 11 December 2026](https://www.carbonfact.com/blog/policy/digital-product-passport-fashion)
4. [European Commission, textile apparel and the Digital Product Passport](https://single-market-economy.ec.europa.eu/single-market/digital-product-passport/textile-apparel_en)
5. [JAAF export data, Lanka Business Online, 27 January 2026](https://www.lankabusinessonline.com/sri-lankas-apparel-exports-grow-5-4-pct-in-dec-2025-full-year-exports-top-usd5bn/). EU excludes the UK.
6. [EconomyNext, 29 November 2026](https://economynext.com/digital-product-passports-the-future-of-global-trade-transparency-291394/)
7. [Export Development Board, apparel capability report 2025](https://www.srilankabusiness.com/ebooks/industry-capability-report-apparel-2025.pdf)
