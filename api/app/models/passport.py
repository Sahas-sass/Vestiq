import uuid
from decimal import Decimal

from sqlalchemy import JSON, ForeignKey, Integer, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, Timestamps, UUIDPk


class ProductPassport(UUIDPk, Timestamps, Base):
    """An issued Digital Product Passport for one production batch.

    `data` is a snapshot taken when it was issued. Its hash is stored in the audit ledger,
    so a later change to the passport can be detected.
    """

    __tablename__ = "product_passports"
    # A GS1 Digital Link (GTIN + batch) must lead to exactly one passport
    __table_args__ = (UniqueConstraint("gtin", "batch_number"),)

    tenant_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("tenants.id", ondelete="CASCADE"), index=True, nullable=False
    )
    product_name: Mapped[str] = mapped_column(String(200), nullable=False)
    sku: Mapped[str] = mapped_column(String(50), nullable=False)
    gtin: Mapped[str | None] = mapped_column(String(14))
    batch_number: Mapped[str] = mapped_column(String(20), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    production_share: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)  # percent
    invoice_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("documents.id", ondelete="RESTRICT"), nullable=False
    )
    created_by: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL")
    )
    data: Mapped[dict] = mapped_column(JSON, nullable=False)
    data_hash: Mapped[str] = mapped_column(String(64), nullable=False)
