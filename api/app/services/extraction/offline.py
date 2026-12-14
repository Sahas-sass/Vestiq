"""Rule-based reader for PDFs with a text layer. Needs no network, so the demo never stalls."""

import re
from pathlib import Path

from pypdf import PdfReader

from app.models.enums import DocumentType

MATCH_CONFIDENCE = 0.95
MAX_PAGES = 10

_NUMBER = r"([\d,]+(?:\.\d+)?)"

PATTERNS: dict[DocumentType, dict[str, str]] = {
    DocumentType.UTILITY_BILL: {
        "customer_name": r"Customer name\s+(.+)",
        "account_number": r"Account (?:number|no\.?)\s+(\S+)",
        "period_start": r"Billing period\s+(\S+)\s+to\s+\S+",
        "period_end": r"Billing period\s+\S+\s+to\s+(\S+)",
        "electricity_kwh": rf"Total consumption\s+{_NUMBER}\s*kWh",
        "total_amount": rf"Total amount due\s+(?:LKR|Rs\.?)\s*{_NUMBER}",
    },
    DocumentType.FABRIC_INVOICE: {
        "invoice_number": r"Invoice (?:number|no\.?)\s+(\S+)",
        "invoice_date": r"Invoice date\s+(\S+)",
        "supplier_name": r"Supplier(?: \(mill\))?\s+(.+)",
        "fibre_composition": r"Fib(?:re|er) composition\s+(.+)",
        "net_weight_kg": rf"Total net weight\s+{_NUMBER}\s*kg",
        "country_of_origin": r"Country of origin\s+(.+)",
        "certificate_number": r"Supplier GRS certificate no\.?\s+(\S+)",
    },
    DocumentType.CERTIFICATE: {
        "certificate_number": r"Certificate (?:number|no\.?)\s+(\S+)",
        "certificate_holder": r"Certificate holder\s+(.+)",
        "standard": r"Standard\s+(.+)",
        "certified_materials": r"Certified materials\s+(.+)",
        "issue_date": r"Issue date\s+(\S+)",
        "valid_until": r"Valid until\s+(\S+)",
    },
}


def read_pdf_text(path: Path) -> str:
    """Text of the first pages, or an empty string if the PDF is damaged or only a scan."""
    try:
        reader = PdfReader(path)
        return "\n".join(page.extract_text() or "" for page in reader.pages[:MAX_PAGES])
    except Exception:  # pypdf raises many different errors on malformed files
        return ""


def extract_offline(path: Path, doc_type: DocumentType) -> dict[str, tuple[str, float]]:
    """Return {field name: (raw value, confidence)} for every labelled value found."""
    # A value can sit beside its label or on the next line, depending on how the PDF was made
    text = "\n".join(line.strip() for line in read_pdf_text(path).splitlines())
    found: dict[str, tuple[str, float]] = {}
    for name, pattern in PATTERNS.get(doc_type, {}).items():
        match = re.search(rf"^{pattern}$", text, re.IGNORECASE | re.MULTILINE)
        if match:
            found[name] = (match.group(1), MATCH_CONFIDENCE)
    return found
