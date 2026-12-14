"""Human verification of an extracted document."""

from datetime import UTC, date, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Document, ExtractedField, User
from app.models.enums import DocumentStatus, DocumentType
from app.services.carbon.calculator import CarbonError, build_records
from app.services.extraction.fields import parse_value, specs_for
from app.services.ledger.chain import DOCUMENT_VERIFIED, append_entry, document_snapshot


class ReviewError(Exception):
    """The document cannot be verified; the message is shown to the user."""


def field_values(doc: Document) -> dict[str, str | None]:
    return {f.field_name: f.value_text for f in doc.fields}


def verified_documents(db: Session, tenant_id, doc_type: DocumentType) -> list[Document]:
    return list(
        db.scalars(
            select(Document)
            .where(
                Document.tenant_id == tenant_id,
                Document.doc_type == doc_type,
                Document.status == DocumentStatus.VERIFIED,
            )
            .order_by(Document.verified_at)
        )
    )


def verify_document(db: Session, doc: Document, user: User, edits: dict[str, str | None]) -> None:
    """Save the reviewer's values, lock the document and record it in the audit ledger."""
    db.refresh(doc, with_for_update=True)
    if doc.status not in (DocumentStatus.NEEDS_REVIEW, DocumentStatus.FAILED):
        raise ReviewError("Only documents waiting for review can be verified.")

    specs = specs_for(doc.doc_type)
    unknown = set(edits) - {s.name for s in specs}
    if unknown:
        raise ReviewError(f"Unknown field: {sorted(unknown)[0]}.")

    existing = {f.field_name: f for f in doc.fields}
    edited = []
    for spec in specs:
        field = existing.get(spec.name)
        if field is None:
            field = ExtractedField(field_name=spec.name, confidence=0.0)
            doc.fields.append(field)
        if spec.name in edits:
            try:
                text, number = parse_value(spec, edits[spec.name])
            except ValueError as exc:
                raise ReviewError(str(exc)) from None
            if text != field.value_text:
                edited.append(spec.name)
            field.value_text, field.value_numeric = text, number
        if spec.required and not field.value_text:
            raise ReviewError(f"{spec.label} is required.")
        field.unit = spec.unit
        field.is_verified = True
        field.verified_by = user.id

    _check_values(db, doc)
    try:
        doc.emissions = build_records(doc)
    except CarbonError as exc:
        raise ReviewError(str(exc)) from None

    doc.status = DocumentStatus.VERIFIED
    doc.error_message = None
    doc.verified_by = user.id
    doc.verified_at = datetime.now(UTC)
    append_entry(
        db,
        doc.tenant_id,
        "document",
        doc.id,
        DOCUMENT_VERIFIED,
        {
            "document": document_snapshot(doc),
            "edited_fields": edited,
            "verified_by": str(user.id),
        },
    )


def _check_values(db: Session, doc: Document) -> None:
    """Catch impossible dates and the same bill or invoice being counted twice."""
    values = field_values(doc)

    if doc.doc_type == DocumentType.UTILITY_BILL:
        start, end = _date(values["period_start"]), _date(values["period_end"])
        if end < start:
            raise ReviewError("The billing period ends before it starts.")
        for other in verified_documents(db, doc.tenant_id, doc.doc_type):
            o = field_values(other)
            same_account = o["account_number"] == values["account_number"]
            if same_account and start <= _date(o["period_end"]) and _date(o["period_start"]) <= end:
                raise ReviewError(
                    f"This billing period is already covered by {other.original_filename}."
                )

    elif doc.doc_type == DocumentType.FABRIC_INVOICE:
        key = (values["invoice_number"], values["supplier_name"])
        for other in verified_documents(db, doc.tenant_id, doc.doc_type):
            o = field_values(other)
            if (o["invoice_number"], o["supplier_name"]) == key:
                raise ReviewError(f"This invoice was already added as {other.original_filename}.")

    elif doc.doc_type == DocumentType.CERTIFICATE:
        if _date(values["valid_until"]) < _date(values["issue_date"]):
            raise ReviewError("The certificate expires before it was issued.")


def _date(text: str) -> date:
    return date.fromisoformat(text)
