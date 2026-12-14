import logging
import uuid
from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, File, Form, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.api.deps import (
    CurrentTenant,
    DbSession,
    RequireDocumentAccess,
    RequireFactoryStaff,
)
from app.core.config import settings
from app.models import Document, Tenant, User
from app.models.enums import DocumentStatus, DocumentType, UserRole
from app.schemas.document import DocumentDetailOut, DocumentOut, FieldOut, RetryIn, VerifyIn
from app.services.extraction.fields import LOW_CONFIDENCE, specs_for
from app.services.review import ReviewError, verify_document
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
    user: RequireDocumentAccess,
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
        # A supplier must not learn the names of files that someone else uploaded
        hidden = user.role == UserRole.SUPPLIER and existing.uploaded_by != user.id
        name = "" if hidden else f" as '{existing.original_filename}'"
        raise HTTPException(
            status.HTTP_409_CONFLICT, f"This file was already uploaded{name}."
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
    user: RequireDocumentAccess,
    tenant: CurrentTenant,
) -> list[Document]:
    stmt = select(Document).where(Document.tenant_id == tenant.id)
    if user.role == UserRole.SUPPLIER:
        stmt = stmt.where(Document.uploaded_by == user.id)
    return list(db.scalars(stmt.order_by(Document.created_at.desc())))


def _get_document(db: DbSession, document_id: uuid.UUID, user: User, tenant: Tenant) -> Document:
    doc = db.get(Document, document_id)
    if doc is None or doc.tenant_id != tenant.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Document not found.")
    if user.role == UserRole.SUPPLIER and doc.uploaded_by != user.id:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            "Insufficient permissions for this action.",
        )
    return doc


def _detail(doc: Document) -> DocumentDetailOut:
    stored = {f.field_name: f for f in doc.fields}
    fields = []
    for spec in specs_for(doc.doc_type):
        field = stored.get(spec.name)
        confidence = field.confidence if field else 0.0
        fields.append(
            FieldOut(
                name=spec.name,
                label=spec.label,
                kind=spec.kind,
                unit=spec.unit,
                required=spec.required,
                value=field.value_text if field else None,
                confidence=confidence,
                low_confidence=confidence < LOW_CONFIDENCE,
            )
        )
    return DocumentDetailOut(**DocumentOut.model_validate(doc).model_dump(), fields=fields)


@router.get("/{document_id}", response_model=DocumentDetailOut)
def get_document(
    document_id: uuid.UUID, db: DbSession, user: RequireDocumentAccess, tenant: CurrentTenant
) -> DocumentDetailOut:
    return _detail(_get_document(db, document_id, user, tenant))


@router.get("/{document_id}/file")
def get_document_file(
    document_id: uuid.UUID, db: DbSession, user: RequireDocumentAccess, tenant: CurrentTenant
) -> FileResponse:
    doc = _get_document(db, document_id, user, tenant)
    path = resolve_path(doc.storage_path)
    if not path.is_file():
        raise HTTPException(status.HTTP_404_NOT_FOUND, "The original file is missing.")
    return FileResponse(path, media_type=doc.content_type, filename=doc.original_filename)


@router.post("/{document_id}/verify", response_model=DocumentDetailOut)
def verify(
    document_id: uuid.UUID,
    body: VerifyIn,
    db: DbSession,
    user: RequireFactoryStaff,
    tenant: CurrentTenant,
) -> DocumentDetailOut:
    """Confirm the values of a document. This locks it and adds it to the audit ledger."""
    doc = _get_document(db, document_id, user, tenant)
    try:
        verify_document(db, doc, user, body.fields)
        db.commit()
    except ReviewError as exc:
        db.rollback()
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, str(exc)) from None
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status.HTTP_409_CONFLICT, "Someone else just saved a change. Please try again."
        ) from None
    return _detail(doc)


@router.post("/{document_id}/retry", response_model=DocumentDetailOut)
def retry(
    document_id: uuid.UUID,
    body: RetryIn,
    background: BackgroundTasks,
    db: DbSession,
    user: RequireFactoryStaff,
    tenant: CurrentTenant,
) -> DocumentDetailOut:
    """Read a document again, optionally as a different type."""
    doc = _get_document(db, document_id, user, tenant)
    if doc.status == DocumentStatus.VERIFIED:
        raise HTTPException(status.HTTP_409_CONFLICT, "Verified documents cannot be changed.")
    if body.doc_type is not None:
        doc.doc_type = body.doc_type
    doc.status = DocumentStatus.UPLOADED
    doc.error_message = None
    db.commit()
    _enqueue_processing(doc.id, background)
    return _detail(doc)
