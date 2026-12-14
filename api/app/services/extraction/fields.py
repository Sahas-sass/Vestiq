"""Which fields each document type has, and how their values are normalised."""

import re
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal, InvalidOperation
from typing import Literal

from app.models.enums import DocumentType

# Values the reader is less sure of than this are highlighted for the reviewer
LOW_CONFIDENCE = 0.85

_DATE_FORMATS = ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d.%m.%Y", "%d %b %Y", "%d %B %Y", "%Y/%m/%d")
_MAX_NUMBER = Decimal("99999999999999")  # fits NUMERIC(18, 4)


@dataclass(frozen=True)
class FieldSpec:
    name: str
    label: str
    kind: Literal["text", "number", "date"] = "text"
    unit: str | None = None
    required: bool = True


@dataclass(frozen=True)
class FieldValue:
    name: str
    text: str | None
    confidence: float
    number: Decimal | None = None


FIELD_SPECS: dict[DocumentType, tuple[FieldSpec, ...]] = {
    DocumentType.UTILITY_BILL: (
        FieldSpec("customer_name", "Customer name", required=False),
        FieldSpec("account_number", "Account number"),
        FieldSpec("period_start", "Billing period start", "date"),
        FieldSpec("period_end", "Billing period end", "date"),
        FieldSpec("electricity_kwh", "Electricity used", "number", "kWh"),
        FieldSpec("total_amount", "Total amount due", "number", "LKR", required=False),
    ),
    DocumentType.FABRIC_INVOICE: (
        FieldSpec("invoice_number", "Invoice number"),
        FieldSpec("invoice_date", "Invoice date", "date"),
        FieldSpec("supplier_name", "Supplier (mill)"),
        FieldSpec("fibre_composition", "Fibre composition"),
        FieldSpec("net_weight_kg", "Total net weight", "number", "kg"),
        FieldSpec("country_of_origin", "Country of origin", required=False),
        FieldSpec("certificate_number", "Supplier certificate number", required=False),
    ),
    DocumentType.CERTIFICATE: (
        FieldSpec("certificate_number", "Certificate number"),
        FieldSpec("certificate_holder", "Certificate holder"),
        FieldSpec("standard", "Standard"),
        FieldSpec("certified_materials", "Certified materials"),
        FieldSpec("issue_date", "Issue date", "date"),
        FieldSpec("valid_until", "Valid until", "date"),
    ),
}


def specs_for(doc_type: DocumentType) -> tuple[FieldSpec, ...]:
    return FIELD_SPECS.get(doc_type, ())


def parse_value(spec: FieldSpec, raw: str | None) -> tuple[str | None, Decimal | None]:
    """Normalise a raw value to (text, number). Raises ValueError if it does not fit the kind."""
    text = re.sub(r"\s+", " ", raw or "").strip()
    if not text:
        return None, None
    if len(text) > 500:
        raise ValueError(f"{spec.label} is too long.")

    if spec.kind == "number":
        unit = re.escape(spec.unit or "")
        cleaned = re.sub(rf"^{unit}|{unit}$", "", text, flags=re.IGNORECASE)
        try:
            number = Decimal(cleaned.replace(",", "").strip())
        except InvalidOperation:
            raise ValueError(f"{spec.label} must be a number.") from None
        if not number.is_finite() or number <= 0 or number > _MAX_NUMBER:
            raise ValueError(f"{spec.label} must be a number above zero.")
        number = number.quantize(Decimal("0.0001"))
        return format(number.normalize(), "f"), number

    if spec.kind == "date":
        for fmt in _DATE_FORMATS:
            try:
                return datetime.strptime(text, fmt).date().isoformat(), None
            except ValueError:
                continue
        raise ValueError(f"{spec.label} must be a date like 2026-11-30.")

    return text, None
