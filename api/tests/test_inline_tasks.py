import pytest
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from app.db.session import build_engine
from app.models import AuditLedgerEntry, Tenant
from app.workers import tasks


@pytest.fixture
def worker_db(db_session, monkeypatch):
    """Point the background task at the test database."""
    maker = sessionmaker(bind=db_session.get_bind(), autoflush=False, expire_on_commit=False)
    monkeypatch.setattr(tasks, "SessionLocal", maker)


def _upload_and_get_status(client, db_session) -> str:
    res = client.post(
        "/api/v1/documents", files={"file": ("bill.pdf", b"%PDF-1.4 x", "application/pdf")}
    )
    assert res.status_code == 201, res.text
    db_session.expire_all()
    return client.get(f"/api/v1/documents/{res.json()['id']}").json()["status"]


def test_inline_mode_processes_without_broker(auth_client, db_session, worker_db, monkeypatch):
    monkeypatch.setattr(settings, "tasks_inline", True)

    def fail(_doc_id):
        raise AssertionError("broker must not be used in inline mode")

    monkeypatch.setattr(tasks.process_document, "delay", fail)
    assert _upload_and_get_status(auth_client, db_session) == "needs_review"


def test_falls_back_to_inline_when_broker_is_down(
    auth_client, db_session, worker_db, monkeypatch
):
    monkeypatch.setattr(settings, "tasks_inline", False)

    def broker_down(_doc_id):
        raise ConnectionError("redis offline")

    monkeypatch.setattr(tasks.process_document, "delay", broker_down)
    assert _upload_and_get_status(auth_client, db_session) == "needs_review"


def test_health_skips_redis_in_inline_mode(client, monkeypatch):
    monkeypatch.setattr(settings, "tasks_inline", True)
    assert set(client.get("/api/v1/health").json()["checks"]) == {"database"}


def test_created_at_is_labelled_utc(auth_client, queued):
    res = auth_client.post(
        "/api/v1/documents", files={"file": ("bill.pdf", b"%PDF-1.4 y", "application/pdf")}
    )
    assert res.json()["created_at"].endswith("Z")


def test_sqlite_engine_enforces_foreign_keys():
    with build_engine("sqlite://").connect() as conn:
        assert conn.exec_driver_sql("PRAGMA foreign_keys").scalar() == 1


def test_ledger_ids_autoincrement_on_sqlite(db_session):
    tenant = Tenant(name="Ledger Factory")
    db_session.add(tenant)
    db_session.flush()
    entry = AuditLedgerEntry(
        tenant_id=tenant.id,
        entity_type="document",
        entity_id="1",
        action="verified",
        payload={},
        prev_hash="0" * 64,
        hash="a" * 64,
    )
    db_session.add(entry)
    db_session.commit()
    assert entry.id == 1
