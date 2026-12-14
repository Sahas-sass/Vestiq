import uuid

from app.db.session import SessionLocal
from app.models import Document
from app.models.enums import DocumentStatus
from app.workers.celery_app import celery_app


@celery_app.task(name="vestiq.ping")
def ping() -> str:
    """Smoke-test task to confirm the worker is wired up."""
    return "pong"


@celery_app.task(name="vestiq.process_document", ignore_result=True)
def process_document(document_id: str) -> str:
    """Process an uploaded document.

    Extraction (OCR + LLM) plugs in here in Phase 1. For now the document is
    moved straight to NEEDS_REVIEW so the upload -> review flow can be exercised.
    """
    with SessionLocal() as db:
        doc = db.get(Document, uuid.UUID(document_id))
        if doc is None:
            return "missing"
        doc.status = DocumentStatus.PROCESSING
        db.commit()

        doc.status = DocumentStatus.NEEDS_REVIEW
        db.commit()
        return doc.status.value
