import hashlib
import json
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import AuditLedgerEntry, Document, Tenant
from app.models.enums import DocumentStatus

GENESIS_HASH = "0" * 64
DOCUMENT_VERIFIED = "document.verified"


@dataclass(frozen=True)
class LedgerCheck:
    valid: bool
    entries: int
    problem: str | None = None


def canonical_hash(value: object) -> str:
    text = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(text.encode()).hexdigest()


def _entry_hash(
    prev_hash: str, tenant_id: uuid.UUID, entity_type: str, entity_id: str, action: str, payload
) -> str:
    return canonical_hash([prev_hash, str(tenant_id), entity_type, entity_id, action, payload])


def append_entry(
    db: Session,
    tenant_id: uuid.UUID,
    entity_type: str,
    entity_id: object,
    action: str,
    payload: dict,
) -> AuditLedgerEntry:
    """Add an entry to the factory's chain. The caller commits it with the change it records."""
    # Lock the tenant row so two writers cannot extend the same entry (no-op on SQLite, where
    # the unique (tenant_id, prev_hash) constraint rejects the second one instead)
    db.execute(select(Tenant.id).where(Tenant.id == tenant_id).with_for_update())
    prev_hash = (
        db.scalar(
            select(AuditLedgerEntry.hash)
            .where(AuditLedgerEntry.tenant_id == tenant_id)
            .order_by(AuditLedgerEntry.id.desc())
            .limit(1)
        )
        or GENESIS_HASH
    )
    payload = {**payload, "recorded_at": datetime.now(UTC).isoformat(timespec="seconds")}
    entry = AuditLedgerEntry(
        tenant_id=tenant_id,
        entity_type=entity_type,
        entity_id=str(entity_id),
        action=action,
        payload=payload,
        prev_hash=prev_hash,
        hash=_entry_hash(prev_hash, tenant_id, entity_type, str(entity_id), action, payload),
    )
    db.add(entry)
    db.flush()
    return entry


def document_snapshot(doc: Document) -> dict:
    """The facts about a verified document that must never change afterwards."""
    return {
        "sha256": doc.sha256,
        "doc_type": doc.doc_type.value,
        "fields": {f.field_name: f.value_text for f in doc.fields},
        "co2e_kg": {e.factor_id: f"{e.co2e_kg:.4f}" for e in doc.emissions},
    }


def check_ledger(db: Session, tenant_id: uuid.UUID) -> LedgerCheck:
    """Recompute the whole chain, then compare verified documents with what was recorded."""
    entries = db.scalars(
        select(AuditLedgerEntry)
        .where(AuditLedgerEntry.tenant_id == tenant_id)
        .order_by(AuditLedgerEntry.id)
    ).all()

    prev_hash = GENESIS_HASH
    recorded: dict[str, dict] = {}
    for number, e in enumerate(entries, start=1):
        expected = _entry_hash(
            prev_hash, e.tenant_id, e.entity_type, e.entity_id, e.action, e.payload
        )
        if e.prev_hash != prev_hash or e.hash != expected:
            return LedgerCheck(False, len(entries), f"Entry {number} has been changed.")
        prev_hash = e.hash
        if e.action == DOCUMENT_VERIFIED:
            recorded[e.entity_id] = e.payload["document"]

    verified = db.scalars(
        select(Document).where(
            Document.tenant_id == tenant_id, Document.status == DocumentStatus.VERIFIED
        )
    ).all()
    current = {str(d.id): document_snapshot(d) for d in verified}
    if current != recorded:
        return LedgerCheck(
            False, len(entries), "A verified document no longer matches its audit record."
        )
    return LedgerCheck(True, len(entries))
