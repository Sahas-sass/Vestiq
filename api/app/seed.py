"""Create the demo factory: one login per role plus three months of verified history.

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
SUPPLIER_EMAIL = "supplier@demo.vestiq.lk"
BUYER_EMAIL = "buyer@demo.vestiq.lk"
DEMO_USERS = {
    DEMO_EMAIL: ("Demo Manager", UserRole.MANAGER),
    SUPPLIER_EMAIL: ("Example Knit Mills", UserRole.SUPPLIER),
    BUYER_EMAIL: ("Demo Buyer", UserRole.BUYER_VIEWER),
}
HISTORY_DIR = ROOT_DIR / "samples" / "documents" / "history"


def seed_logins(db: Session) -> dict[str, User]:
    users = {u.email: u for u in db.scalars(select(User).where(User.email.in_(DEMO_USERS)))}
    tenant = users[DEMO_EMAIL].tenant if users else Tenant(name=DEMO_TENANT, city="Colombo")
    for email, (name, role) in DEMO_USERS.items():
        if email not in users:
            users[email] = User(
                tenant=tenant,
                email=email,
                full_name=name,
                hashed_password=hash_password(settings.demo_password),
                role=role,
            )
            db.add(users[email])
    db.commit()
    return users


def seed_history(db: Session, manager: User, supplier: User) -> int:
    """Run the history PDFs through the same steps as a real upload. Skipped if data exists."""
    if db.scalar(select(Document.id).where(Document.tenant_id == manager.tenant_id).limit(1)):
        return 0

    files = sorted(HISTORY_DIR.glob("*.pdf"))
    for path in files:
        is_bill = path.name.startswith("ceb_")
        with path.open("rb") as src:
            stored = save_upload(src, manager.tenant_id, path.name, settings.max_upload_bytes)
        doc = Document(
            tenant_id=manager.tenant_id,
            # The mill sends its own invoices
            uploaded_by=manager.id if is_bill else supplier.id,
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
        verify_document(db, doc, manager, {})
        db.commit()
    return len(files)


def main() -> None:
    # The history is always read offline: same result, no cost. Put the key back afterwards,
    # because app.local serves the API from this same process.
    key, settings.llm_api_key = settings.llm_api_key, ""
    try:
        with SessionLocal() as db:
            users = seed_logins(db)
            count = seed_history(db, users[DEMO_EMAIL], users[SUPPLIER_EMAIL])
    finally:
        settings.llm_api_key = key
    print(f"Demo logins (password {settings.demo_password}): {', '.join(DEMO_USERS)}")
    print(f"{count} documents added")


if __name__ == "__main__":
    main()
