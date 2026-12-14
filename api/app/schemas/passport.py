import uuid
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.common import UtcDatetime


class PassportIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    product_name: str = Field(min_length=2, max_length=200)
    sku: str = Field(min_length=1, max_length=50)
    gtin: str | None = None
    batch_number: str = Field(pattern=r"^[A-Za-z0-9-]{1,20}$")
    quantity: int = Field(gt=0, le=10_000_000)
    production_share: Decimal = Field(gt=0, le=100, decimal_places=2)
    invoice_id: uuid.UUID

    @field_validator("gtin")
    @classmethod
    def check_gtin(cls, v: str | None) -> str | None:
        """Accept GTIN-8/12/13/14 with a valid check digit and store it as 14 digits."""
        if not v:
            return None
        if not (v.isascii() and v.isdigit()) or len(v) not in (8, 12, 13, 14):
            raise ValueError("GTIN must have 8, 12, 13 or 14 digits.")
        digits = [int(d) for d in v.zfill(14)]
        total = sum(d * (3 if i % 2 == 0 else 1) for i, d in enumerate(digits[:13]))
        if (10 - total % 10) % 10 != digits[13]:
            raise ValueError("GTIN is not valid. Check the digits.")
        return v.zfill(14)


class PassportOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    product_name: str
    sku: str
    gtin: str | None
    batch_number: str
    quantity: int
    created_at: UtcDatetime


class PublicPassportOut(BaseModel):
    id: uuid.UUID
    data: dict
    data_hash: str
    verified: bool
    ledger_entries: int
