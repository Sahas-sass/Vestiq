"""Create the demo factory: a login plus three months of verified history.

Usage (inside api/):  python -m app.seed

The three PDFs in samples/documents/ are left out on purpose, to be uploaded live.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import ROOT_DIR, settings
from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models import Document, Tenant, User
from app.models.enums import DocumentType, UserRole
from app.services.review import verify_document
from app.services.storage import save_upload
from app.workers.tasks import process_document

DEMO_TENANT = "Demo Factory"
DEMO_EMAIL = "manager@demo.vestiq.lk"
HISTORY_DIR = ROOT_DIR / "samples" / "documents" / "history"


def seed_login(db: Session) -> User:
    user = db.scalar(select(User).where(User.email == DEMO_EMAIL))
    if user is None:
        user = User(
            tenant=Tenant(name=DEMO_TENANT, city="Colombo"),
            email=DEMO_EMAIL,
            full_name="Demo Manager",
            hashed_password=hash_password(settings.demo_password),
            role=UserRole.OWNER,
        )
        db.add(user)
        db.commit()
    return user


def seed_history(db: Session, user: User) -> int:
    """Run the history PDFs through the same steps as a real upload. Skipped if data exists."""
    if db.scalar(select(Document.id).where(Document.tenant_id == user.tenant_id).limit(1)):
        return 0

    files = sorted(HISTORY_DIR.glob("*.pdf"))
    for path in files:
        is_bill = path.name.startswith("ceb_")
        with path.open("rb") as src:
            stored = save_upload(src, user.tenant_id, path.name, settings.max_upload_bytes)
        doc = Document(
            tenant_id=user.tenant_id,
            uploaded_by=user.id,
            original_filename=path.name,
            content_type="application/pdf",
            size_bytes=stored.size_bytes,
            storage_path=stored.storage_path,
            sha256=stored.sha256,
            doc_type=DocumentType.UTILITY_BILL if is_bill else DocumentType.FABRIC_INVOICE,
        )
        db.add(doc)
        db.commit()
        process_document(str(doc.id))
        db.expire_all()
        verify_document(db, doc, user, {})
        db.commit()
    return len(files)


def main() -> None:
    # The history is always read offline: same result, no cost. Put the key back afterwards,
    # because app.local serves the API from this same process.
    key, settings.llm_api_key = settings.llm_api_key, ""
    try:
        with SessionLocal() as db:
            user = seed_login(db)
            count = seed_history(db, user)
    finally:
        settings.llm_api_key = key
    print(f"Demo login: {DEMO_EMAIL} / {settings.demo_password} ({count} documents added)")


if __name__ == "__main__":
    main()
