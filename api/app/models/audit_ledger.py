import uuid
from datetime import datetime

from sqlalchemy import (
    DDL,
    JSON,
    BigInteger,
    DateTime,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
    event,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class AuditLedgerEntry(Base):
    """Append-only, hash-chained audit trail.

    Each hash covers the previous hash and every fact in the entry (see
    services/ledger/chain.py). Rows are never updated or deleted, so any tampering
    breaks the chain and is detectable.
    """

    __tablename__ = "audit_ledger"
    # An entry can be followed by only one other, so a chain can never fork
    __table_args__ = (UniqueConstraint("tenant_id", "prev_hash"),)

    # SQLite only autoincrements INTEGER primary keys
    id: Mapped[int] = mapped_column(
        BigInteger().with_variant(Integer, "sqlite"), primary_key=True, autoincrement=True
    )
    tenant_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("tenants.id", ondelete="RESTRICT"), index=True, nullable=False
    )
    entity_type: Mapped[str] = mapped_column(String(50), nullable=False)
    entity_id: Mapped[str] = mapped_column(String(64), nullable=False)
    action: Mapped[str] = mapped_column(String(50), nullable=False)
    payload: Mapped[dict] = mapped_column(JSON, nullable=False)
    prev_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    hash: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


# Postgres gets the same protection from the Alembic migration
for _operation in ("UPDATE", "DELETE"):
    event.listen(
        AuditLedgerEntry.__table__,
        "after_create",
        DDL(
            f"CREATE TRIGGER audit_ledger_no_{_operation.lower()} "
            f"BEFORE {_operation} ON audit_ledger "
            "BEGIN SELECT RAISE(ABORT, 'audit_ledger is append-only'); END"
        ).execute_if(dialect="sqlite"),
    )
