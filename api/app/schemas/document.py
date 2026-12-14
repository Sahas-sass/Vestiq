import uuid
from datetime import UTC, datetime
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict

from app.models.enums import DocumentStatus, DocumentType

# SQLite returns naive datetimes; label them UTC so browsers show the right local time
UtcDatetime = Annotated[
    datetime, AfterValidator(lambda v: v if v.tzinfo else v.replace(tzinfo=UTC))
]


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
    created_at: UtcDatetime
