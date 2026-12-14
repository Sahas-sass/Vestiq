"""Import all models here so Alembic autogenerate can see them."""

from app.models.audit_ledger import AuditLedgerEntry
from app.models.document import Document, ExtractedField
from app.models.emission import EmissionRecord
from app.models.passport import ProductPassport
from app.models.tenant import Tenant
from app.models.user import User

__all__ = [
    "AuditLedgerEntry",
    "Document",
    "EmissionRecord",
    "ExtractedField",
    "ProductPassport",
    "Tenant",
    "User",
]
