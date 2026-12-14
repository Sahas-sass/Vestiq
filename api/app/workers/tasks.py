import logging
import uuid

from app.db.session import SessionLocal
from app.models import Document, ExtractedField
from app.models.enums import DocumentStatus
from app.services.extraction import extract
from app.services.storage import resolve_path
from app.workers.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(name="vestiq.ping")
def ping() -> str:
    """Smoke-test task to confirm the worker is wired up."""
    return "pong"


@celery_app.task(name="vestiq.process_document", ignore_result=True)
def process_document(document_id: str) -> str:
    """Read the fields of an uploaded document, then hand it over for human review."""
    with SessionLocal() as db:
        doc = db.get(Document, uuid.UUID(document_id))
        if doc is None:
            return "missing"
        if doc.status == DocumentStatus.VERIFIED:
            return doc.status.value  # never overwrite values a person has confirmed
        doc.status = DocumentStatus.PROCESSING
        db.commit()

        try:
            result = extract(resolve_path(doc.storage_path), doc.content_type, doc.doc_type)
        except Exception:
            logger.exception("Extraction crashed for document %s", doc.id)
            doc.status = DocumentStatus.FAILED
            doc.error_message = "Something went wrong while reading this file. Try again."
            db.commit()
            return doc.status.value

        doc.fields = [
            ExtractedField(
                field_name=f.name,
                value_text=f.text,
                value_numeric=f.number,
                confidence=f.confidence,
            )
            for f in result.fields
        ]
        doc.extraction_method = result.method
        doc.error_message = result.error
        doc.status = DocumentStatus.FAILED if result.error else DocumentStatus.NEEDS_REVIEW
        db.commit()
        return doc.status.value
