from datetime import UTC, date, datetime
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import AuditLedgerEntry, Document, EmissionRecord, ProductPassport, Tenant, User
from app.models.enums import DocumentStatus, DocumentType
from app.schemas.passport import PassportIn
from app.services.carbon.factors import load_factors
from app.services.carbon.fibres import parse_composition
from app.services.compliance import evaluate
from app.services.compliance.checks import find_certificate
from app.services.compliance.engine import load_rules
from app.services.ledger import LedgerCheck, append_entry, check_ledger
from app.services.ledger.chain import canonical_hash
from app.services.review import field_values, verified_documents

PASSPORT_ISSUED = "passport.issued"


class PassportError(Exception):
    """A passport cannot be issued; the message is shown to the user."""


def issue_passport(db: Session, tenant: Tenant, user: User, body: PassportIn) -> ProductPassport:
    """Snapshot the verified facts for a batch and record the passport in the audit ledger."""
    readiness = evaluate(db, tenant)
    if readiness.blocking:
        raise PassportError(f"Close this gap first: {readiness.blocking[0].title}.")

    invoice = db.get(Document, body.invoice_id)
    if (
        invoice is None
        or invoice.tenant_id != tenant.id
        or invoice.doc_type != DocumentType.FABRIC_INVOICE
        or invoice.status != DocumentStatus.VERIFIED
    ):
        raise PassportError("Choose a verified fabric invoice.")

    data = _snapshot(db, tenant, invoice, body)
    passport = ProductPassport(
        tenant_id=tenant.id,
        created_by=user.id,
        data=data,
        data_hash=canonical_hash(data),
        **body.model_dump(),
    )
    db.add(passport)
    db.flush()
    append_entry(
        db,
        tenant.id,
        "passport",
        passport.id,
        PASSPORT_ISSUED,
        {"data_hash": passport.data_hash, "issued_by": str(user.id)},
    )
    return passport


def _snapshot(db: Session, tenant: Tenant, invoice: Document, body: PassportIn) -> dict:
    values = field_values(invoice)
    month = date.fromisoformat(values["invoice_date"]).replace(day=1)
    fabric = list(invoice.emissions)

    electricity = db.scalars(
        select(EmissionRecord).where(
            EmissionRecord.tenant_id == tenant.id,
            EmissionRecord.scope == 2,
            EmissionRecord.month == month,
        )
    ).all()
    if not electricity:
        raise PassportError(
            f"Verify the electricity bill for {month:%B %Y} first. It covers this fabric invoice."
        )

    shares = parse_composition(values["fibre_composition"])
    certificate = None
    if any(s.recycled for s in shares):
        certificates = verified_documents(db, tenant.id, DocumentType.CERTIFICATE)
        standards = load_rules().get("recycled_claim_certified").params["standards"]
        wanted, _ = find_certificate(
            values, [field_values(c) for c in certificates], date.today(), standards
        )
        certificate = next((c for c in certificates if field_values(c) == wanted), None)

    share = body.production_share / 100
    scope2 = sum(r.co2e_kg for r in electricity) * share
    scope3 = sum(r.co2e_kg for r in fabric)
    bills = {r.document_id: r.document for r in electricity}.values()
    evidence = [d for d in (invoice, *bills, certificate) if d is not None]

    return {
        "issued_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "product": {
            "name": body.product_name,
            "sku": body.sku,
            "gtin": body.gtin,
            "batch": body.batch_number,
            "quantity": body.quantity,
        },
        "factory": {"name": tenant.name, "city": tenant.city, "country": tenant.country},
        "materials": [
            {"name": s.name, "percent": float(s.percent), "recycled": s.recycled} for s in shares
        ],
        "fabric_origin": values["country_of_origin"],
        "certificate": _certificate(certificate),
        "emissions": {
            "scope2_kg": _kg(scope2),
            "scope3_kg": _kg(scope3),
            "per_item_kg": float(round((scope2 + scope3) / body.quantity, 3)),
            "month": month.strftime("%Y-%m"),
            "electricity_share_percent": float(body.production_share),
            "factor_version": fabric[0].factor_version,
            "coverage": (
                "Scope 2 is this batch's share of factory electricity for the month. "
                "Scope 3 covers fibre production only. Scope 1 and transport are not included."
            ),
            "factors": [
                {"label": f.label, "kg_co2e": str(r.factor_value), "unit": r.activity_unit}
                | {"source": f.source, "url": f.url}
                for r in [electricity[0], *fabric]
                if (f := load_factors().get(r.factor_id))
            ],
        },
        "evidence": [
            {"type": d.doc_type.value, "sha256": d.sha256, "ledger_hash": _ledger_hash(db, d)}
            for d in evidence
        ],
    }


def _certificate(doc: Document | None) -> dict | None:
    if doc is None:
        return None
    v = field_values(doc)
    return {
        "number": v["certificate_number"],
        "standard": v["standard"],
        "holder": v["certificate_holder"],
        "valid_until": v["valid_until"],
    }


def _kg(value: Decimal) -> float:
    return float(round(value, 1))


def _ledger_hash(db: Session, doc: Document) -> str:
    return db.scalar(
        select(AuditLedgerEntry.hash).where(
            AuditLedgerEntry.tenant_id == doc.tenant_id, AuditLedgerEntry.entity_id == str(doc.id)
        )
    )


def check_passport(db: Session, passport: ProductPassport) -> LedgerCheck:
    """The factory's ledger must be intact and still contain this exact passport."""
    ledger = check_ledger(db, passport.tenant_id)
    if not ledger.valid:
        return ledger
    entry = db.scalar(
        select(AuditLedgerEntry).where(
            AuditLedgerEntry.tenant_id == passport.tenant_id,
            AuditLedgerEntry.entity_id == str(passport.id),
            AuditLedgerEntry.action == PASSPORT_ISSUED,
        )
    )
    if entry is None or entry.payload["data_hash"] != canonical_hash(passport.data):
        return LedgerCheck(False, ledger.entries, "This passport was changed after it was issued.")
    return ledger
