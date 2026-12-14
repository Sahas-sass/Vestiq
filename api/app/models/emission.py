import uuid
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import Date, ForeignKey, Numeric, SmallInteger, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, Timestamps, UUIDPk

if TYPE_CHECKING:
    from app.models.document import Document


class EmissionRecord(UUIDPk, Timestamps, Base):
    """CO2e of one activity from a verified document: activity x emission factor.

    The factor and its version are copied in, so later factor updates never change history.
    """

    __tablename__ = "emission_records"

    tenant_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("tenants.id", ondelete="CASCADE"), index=True, nullable=False
    )
    document_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("documents.id", ondelete="CASCADE"), index=True, nullable=False
    )
    month: Mapped[date] = mapped_column(Date, index=True, nullable=False)  # first of the month
    scope: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    factor_id: Mapped[str] = mapped_column(String(50), nullable=False)
    factor_version: Mapped[str] = mapped_column(String(20), nullable=False)
    factor_value: Mapped[Decimal] = mapped_column(Numeric(12, 6), nullable=False)
    activity_value: Mapped[Decimal] = mapped_column(Numeric(18, 4), nullable=False)
    activity_unit: Mapped[str] = mapped_column(String(20), nullable=False)
    co2e_kg: Mapped[Decimal] = mapped_column(Numeric(18, 4), nullable=False)

    document: Mapped["Document"] = relationship(back_populates="emissions")
