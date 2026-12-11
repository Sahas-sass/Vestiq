from typing import TYPE_CHECKING

from sqlalchemy import Enum, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, Timestamps, UUIDPk
from app.models.enums import SupplierTier

if TYPE_CHECKING:
    from app.models.user import User


class Tenant(UUIDPk, Timestamps, Base):
    """A factory / supplier organisation. All data is isolated per tenant."""

    __tablename__ = "tenants"

    name: Mapped[str] = mapped_column(String(200), nullable=False)
    country: Mapped[str] = mapped_column(String(2), default="LK", nullable=False)  # ISO 3166-1
    city: Mapped[str | None] = mapped_column(String(120))
    address: Mapped[str | None] = mapped_column(String(500))
    tier: Mapped[SupplierTier] = mapped_column(
        Enum(SupplierTier, native_enum=False, length=20),
        default=SupplierTier.TIER_1,
        nullable=False,
    )
    latitude: Mapped[float | None]
    longitude: Mapped[float | None]

    users: Mapped[list["User"]] = relationship(back_populates="tenant")
