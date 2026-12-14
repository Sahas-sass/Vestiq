import uuid
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import DocumentStatus, DocumentType
from app.schemas.common import UtcDatetime


class DocumentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    original_filename: str
    content_type: str
    size_bytes: int
    sha256: str
    doc_type: DocumentType
    status: DocumentStatus
    error_message: str | None
    extraction_method: str | None
    verified_at: UtcDatetime | None
    created_at: UtcDatetime


class FieldOut(BaseModel):
    name: str
    label: str
    kind: Literal["text", "number", "date"]
    unit: str | None
    required: bool
    value: str | None
    confidence: float
    low_confidence: bool


class DocumentDetailOut(DocumentOut):
    fields: list[FieldOut]


class VerifyIn(BaseModel):
    """Confirmed values by field name. Fields left out keep the value that was read."""

    fields: dict[str, str | None] = Field(default_factory=dict, max_length=50)


class RetryIn(BaseModel):
    doc_type: DocumentType | None = None
