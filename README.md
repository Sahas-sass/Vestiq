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
│   │   ├── api/routes/      # HTTP endpoints (auth, documents, emissions, gaps, passports)
│   │   ├── core/            # config, security, settings
│   │   ├── db/              # DB session, base
│   │   ├── models/          # SQLAlchemy models
│   │   ├── schemas/         # Pydantic request/response schemas
│   │   ├── services/
│   │   │   ├── extraction/  # OCR / LLM document parsing
│   │   │   ├── carbon/      # GHG Protocol Scope 1/2/3 calculator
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
python -m app.seed              # optional: create Demo Factory login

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

### Run without Docker

No Postgres, Redis or Celery needed. Data goes to a SQLite file in `api/storage/local/` and
documents are processed inside the API process. Use this for a quick start or as the demo backup.

```bash
cd api                          # with the venv active and requirements-dev.txt installed
python -m app.local             # http://localhost:8000/docs, demo login already seeded
python -m app.local --reset     # same, but wipes the local data first
```

Tables are created from the models, so after changing a model run it once with `--reset`.

### Demo documents

`samples/documents/` holds three fictional PDFs (electricity bill, recycled fabric invoice, GRS
certificate). Regenerate them with `python ../scripts/generate_sample_documents.py`.

### Useful commands (inside `api/`)

| Task | Command |
|---|---|
| Run tests | `pytest` |
| Lint | `ruff check .` |
| Seed demo login | `python -m app.seed` |
| New migration | `alembic revision --autogenerate -m "message"` |
| Apply migrations | `alembic upgrade head` |
| Stop containers | `docker compose down` (from repo root) |

### Roles & production config

- **Roles:** `owner`, `manager`, `supplier`, and `buyer_viewer`. Factory owners and managers can upload and view all tenant documents; suppliers can upload and access only their own uploads; `buyer_viewer` accounts are read-only.
- **Production deployment:** See `infra/README.md` and `infra/.env.production.example`. When `APP_ENV=production`, the API refuses to start unless `JWT_SECRET` is a strong 32+ character secret and `CORS_ORIGINS` lists explicit `https://` origins.

## Status

- [x] Phase 0 · Step 1 — Docker infra (Postgres, Redis)
- [x] Phase 0 · Step 2 — FastAPI skeleton, models, migrations, Celery worker, tests
- [x] Phase 0 · Step 3 — Next.js frontend skeleton
- [x] Phase 0 · Step 4 — Document upload (SHA-256, dedupe, Celery processing stub)
- [x] Phase 0 · Step 5 — Auth (JWT), tenant scoping, RBAC & production config
- [x] Finals · Block 1 — Sample documents, no-Docker mode, dev warning fix
- [x] Finals · Landing page, dashboard and documents UI (carbon and readiness figures come from `web/src/lib/sample.ts` until their APIs exist)
