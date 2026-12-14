# Vestiq

**AI-powered ESG & carbon compliance engine for apparel SMEs** — by team Nexio (GEVEO Ignite).

Vestiq turns a factory's messy paperwork (utility bills, fuel receipts, fabric invoices, GRS certificates)
into verified carbon data, flags compliance gaps against EU requirements (ESPR), and generates
buyer-ready **Digital Product Passports** (JSON-LD + QR).

## Repository layout

```
vestiq/
├── web/                     # Next.js + React + Tailwind dashboard & public passport pages
├── api/                     # FastAPI backend
│   ├── app/
│   │   ├── api/routes/      # HTTP endpoints (auth, documents, emissions, readiness, ledger, passports)
│   │   ├── core/            # config, security, settings
│   │   ├── db/              # DB session, base
│   │   ├── models/          # SQLAlchemy models
│   │   ├── schemas/         # Pydantic request/response schemas
│   │   ├── services/
│   │   │   ├── extraction/  # OCR / LLM document parsing
│   │   │   ├── carbon/      # Scope 2 and fibre Scope 3 calculator
│   │   │   ├── compliance/  # gap engine + readiness score
│   │   │   ├── passport/    # DPP JSON-LD + QR generation
│   │   │   └── ledger/      # append-only hash-chain audit trail
│   │   └── workers/         # Celery background tasks
│   ├── alembic/             # DB migrations
│   └── tests/
├── rules/                   # compliance rules as data (YAML)
├── data/emission_factors/   # versioned emission factors with sources
├── samples/documents/       # mock bills/certificates for demo & tests
├── infra/                   # docker / deployment config
├── scripts/                 # dev helper scripts
└── docs/                    # architecture notes, decisions
```

## Stack

Next.js · React · Tailwind · FastAPI · Celery + Redis · PostgreSQL · Vision LLM / OCR · Docker Compose

## Getting started (local dev)

**Prerequisites:** Docker Desktop, Python 3.11+, Node 20+.

```bash
# 1. Config
cp .env.example .env

# 2. Start Postgres (host port 5433) + Redis (6379)
docker compose up -d --wait

# 3. Backend
cd api
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements-dev.txt
alembic upgrade head            # create tables
python -m app.seed              # optional: Demo Factory login and history

# 4. Run the API  ->  http://localhost:8000/docs
uvicorn app.main:app --reload --port 8000

# 5. Run the background worker (second terminal, inside api/)
celery -A app.workers.celery_app worker --pool=solo --loglevel=info

# 6. Run the frontend (third terminal)  ->  http://localhost:3000
cd web
npm install
npm run dev
```

Check it works: `GET http://localhost:8000/api/v1/health` should return
`{"status":"ok", "checks":{"database":"ok","redis":"ok"}}`. Open http://localhost:3000 for the landing page, then register a factory or log in with the seeded demo account (`manager@demo.vestiq.lk` / `demo1234`) to reach `/dashboard`.

### Run the demo without Docker

No Postgres, Redis or Celery needed. Data goes to a SQLite file in `api/storage/local/` and
documents are processed inside the API process. After the venv and requirements are installed:

```powershell
.\scripts\start_demo.ps1 -Reset   # fresh demo data, production build, http://localhost:3000
.\scripts\start_demo.ps1          # same, keeping the existing data
```

Windows may block local scripts. If so, run
`powershell -ExecutionPolicy Bypass -File scripts\start_demo.ps1 -Reset`.

To let phones scan the QR code, run `ngrok http 3000` in a second terminal and open the app through
the https address it prints. The web server forwards `/api/v1` to the API, so one address is enough.
Create the passport and show its QR on that address. Change `DEMO_PASSWORD` in `.env` first, because
the default is written in this file.

For development, run the two parts yourself: `python -m app.local [--reset] [--reload]` in `api/`
and `npm run dev` in `web/`. Tables are created from the models, so run `--reset` after changing one.

### Demo flow

1. Log in as `manager@demo.vestiq.lk`. Three months of verified history are already loaded.
2. Upload `ceb_electricity_bill_2026-11.pdf`, check the values and confirm. Readiness goes from 75% to 95%.
3. Upload `recycled_fabric_invoice_SLT-2026-1187.pdf` and confirm. Readiness drops to 70%: recycled
   fabric without a certificate is a critical gap.
4. Upload `grs_certificate_SPECIMEN-2026-0417.pdf` and confirm. Readiness returns to 95%.
5. Create a passport for the recycled invoice (example GTIN `9521234543213`) and scan its QR code.

### How documents are read

With `LLM_API_KEY` set, PDFs and photos are sent to Google Gemini. Without it, or if the call fails,
a built-in reader handles PDFs that use the same labels as the samples. Other PDFs and all photos
then need their values typed in. A person confirms every document before it counts.

### What the carbon figures cover

Scope 2 is purchased electricity. Scope 3 is fibre production only (not spinning, knitting, dyeing
or transport). Scope 1 is not calculated yet. Every factor and its source is in
`data/emission_factors/factors.json`. The readiness rules in `rules/espr_dpp.yaml` are our own
checklist: the EU has not published final textile passport requirements.

### Demo documents

`samples/documents/` holds three fictional PDFs (electricity bill, recycled fabric invoice, GRS
certificate) to upload live. `history/` holds three earlier months that the seed loads. Regenerate them with `python ../scripts/generate_sample_documents.py`.

### Useful commands (inside `api/`)

| Task | Command |
|---|---|
| Run tests | `pytest` |
| Lint | `ruff check .` |
| Seed demo login and history | `python -m app.seed` |
| New migration | `alembic revision --autogenerate -m "message"` |
| Apply migrations | `alembic upgrade head` |
| Stop containers | `docker compose down` (from repo root) |

### Roles & production config

- **Roles:** each person sees only what they need. The API enforces this, not just the website.

  | Role | Opens | Demo login |
  |---|---|---|
  | `owner`, `manager` | Dashboard, Documents, Passports. Can upload, confirm and create passports | `manager@demo.vestiq.lk` |
  | `supplier` | Documents only, and only their own uploads | `supplier@demo.vestiq.lk` |
  | `buyer_viewer` | Dashboard and Passports, read-only. No factory documents | `buyer@demo.vestiq.lk` |

  All demo logins share `DEMO_PASSWORD`. Registering creates a new factory with an owner. There is no screen to invite other users yet.
- **Production deployment:** See `infra/README.md` and `infra/.env.production.example`. When `APP_ENV=production`, the API refuses to start unless `JWT_SECRET` is a strong 32+ character secret and `CORS_ORIGINS` lists explicit `https://` origins.

## Status

- [x] Phase 0 · Step 1 — Docker infra (Postgres, Redis)
- [x] Phase 0 · Step 2 — FastAPI skeleton, models, migrations, Celery worker, tests
- [x] Phase 0 · Step 3 — Next.js frontend skeleton
- [x] Phase 0 · Step 4 — Document upload (SHA-256, dedupe, Celery processing stub)
- [x] Phase 0 · Step 5 — Auth (JWT), tenant scoping, RBAC & production config
- [x] Finals · Block 1 — Sample documents, no-Docker mode, dev warning fix
- [x] Finals · Landing page, dashboard, document review and passport pages
- [x] Finals · Document extraction (Gemini, with an offline PDF reader as fallback)
- [x] Finals · Hash-chained audit ledger
- [x] Finals · Carbon calculation and readiness rules
- [x] Finals · Digital Product Passports (JSON-LD, GS1 Digital Link QR, public page)
- [x] Finals · Separate views for factory staff, suppliers and buyers
- [ ] Invite team members, suppliers and buyers
- [ ] Scope 1 fuel, and Scope 3 beyond fibre
- [x] Finals · Live test of AI extraction on the sample documents
- [ ] Test AI extraction on real factory documents
- [ ] Hosted deployment
