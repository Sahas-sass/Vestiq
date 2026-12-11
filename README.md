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

## Status

🚧 Phase 0 — project setup.
