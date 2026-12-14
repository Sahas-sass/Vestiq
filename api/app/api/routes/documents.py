import logging
import uuid
from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, File, Form, HTTPException, UploadFile, status
from sqlalchemy import select

from app.api.deps import (
    CurrentTenant,
    DbSession,
    RequireDocumentUploader,
    RequireDocumentViewer,
)
from app.core.config import settings
from app.models import Document
from app.models.enums import DocumentType, UserRole
from app.schemas.document import DocumentOut
from app.services.storage import UploadTooLargeError, resolve_path, save_upload
from app.workers.tasks import process_document

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/documents", tags=["documents"])

ALLOWED_CONTENT_TYPES = {
    "application/pdf",
    "image/png",
    "image/jpeg",
    "image/webp",
    "text/csv",
    "application/vnd.ms-excel",
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
}


def _enqueue_processing(document_id: uuid.UUID, background: BackgroundTasks) -> None:
    """Send to the Celery worker, or run in this process after the response is sent."""
    if not settings.tasks_inline:
        try:
            process_document.delay(str(document_id))
            return
        except Exception:
            logger.warning("Broker unavailable; processing document %s inline", document_id)
    background.add_task(process_document, str(document_id))


@router.post("", response_model=DocumentOut, status_code=status.HTTP_201_CREATED)
def upload_document(
    db: DbSession,
    user: RequireDocumentUploader,
    tenant: CurrentTenant,
    background: BackgroundTasks,
    file: Annotated[UploadFile, File()],
    doc_type: Annotated[DocumentType, Form()] = DocumentType.OTHER,
) -> Document:
    content_type = (file.content_type or "").split(";")[0].strip().lower()
    if content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            f"Unsupported file type '{content_type or 'unknown'}'. Use PDF, image, CSV or Excel.",
        )

    filename = file.filename or "upload"
    try:
        stored = save_upload(file.file, tenant.id, filename, settings.max_upload_bytes)
    except UploadTooLargeError:
        limit_mb = settings.max_upload_bytes // (1024 * 1024)
        raise HTTPException(
            status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, f"File exceeds {limit_mb} MB limit."
        ) from None

    if stored.size_bytes == 0:
        resolve_path(stored.storage_path).unlink(missing_ok=True)
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "File is empty.")

    existing = db.scalar(
        select(Document).where(Document.tenant_id == tenant.id, Document.sha256 == stored.sha256)
    )
    if existing is not None:
        resolve_path(stored.storage_path).unlink(missing_ok=True)
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            f"This file was already uploaded as '{existing.original_filename}'.",
        )

    doc = Document(
        tenant_id=tenant.id,
        uploaded_by=user.id,
        original_filename=filename[:255],
        content_type=content_type,
        size_bytes=stored.size_bytes,
        storage_path=stored.storage_path,
        sha256=stored.sha256,
        doc_type=doc_type,
    )
    db.add(doc)
    db.commit()

    _enqueue_processing(doc.id, background)
    return doc


@router.get("", response_model=list[DocumentOut])
def list_documents(
    db: DbSession,
    user: RequireDocumentViewer,
    tenant: CurrentTenant,
) -> list[Document]:
    stmt = select(Document).where(Document.tenant_id == tenant.id)
    if user.role == UserRole.SUPPLIER:
        stmt = stmt.where(Document.uploaded_by == user.id)
    return list(db.scalars(stmt.order_by(Document.created_at.desc())))


@router.get("/{document_id}", response_model=DocumentOut)
def get_document(
    document_id: uuid.UUID,
    db: DbSession,
    user: RequireDocumentViewer,
    tenant: CurrentTenant,
) -> Document:
    doc = db.get(Document, document_id)
    if doc is None or doc.tenant_id != tenant.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Document not found.")
    if user.role == UserRole.SUPPLIER and doc.uploaded_by != user.id:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            "Insufficient permissions for this action.",
        )
    return doc
