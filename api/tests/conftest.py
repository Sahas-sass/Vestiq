from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

import app.models  # noqa: F401
from app.core.config import settings
from app.db.base import Base
from app.db.session import get_db
from app.main import app


@pytest.fixture
def db_session() -> Generator[Session, None, None]:
    """Isolated in-memory SQLite database per test."""
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


@pytest.fixture
def client(db_session, tmp_path, monkeypatch) -> Generator[TestClient, None, None]:
    monkeypatch.setattr(settings, "upload_dir", str(tmp_path / "uploads"))
    monkeypatch.setattr(settings, "jwt_secret", "test-secret-" + "x" * 32)
    monkeypatch.setattr(settings, "llm_api_key", "")  # never call the real AI service
    app.dependency_overrides[get_db] = lambda: db_session
    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()


@pytest.fixture
def queued(monkeypatch) -> list[str]:
    """Capture Celery enqueues instead of talking to Redis."""
    calls: list[str] = []
    from app.workers import tasks

    monkeypatch.setattr(tasks.process_document, "delay", lambda doc_id: calls.append(doc_id))
    return calls


@pytest.fixture
def inline(db_session, monkeypatch) -> None:
    """Process uploads right away, inside the request, against the test database."""
    from app.workers import tasks

    maker = sessionmaker(bind=db_session.get_bind(), autoflush=False, expire_on_commit=False)
    monkeypatch.setattr(tasks, "SessionLocal", maker)
    monkeypatch.setattr(settings, "tasks_inline", True)


def register(client: TestClient, email: str = "owner@factory.lk", company: str = "Acme Garments"):
    res = client.post(
        "/api/v1/auth/register",
        json={
            "company_name": company,
            "full_name": "Test Owner",
            "email": email,
            "password": "secret-pass-1",
        },
    )
    assert res.status_code == 201, res.text
    return res.json()["access_token"]


@pytest.fixture
def auth_client(client) -> TestClient:
    """Client logged in as the owner of a freshly registered factory."""
    client.headers["Authorization"] = f"Bearer {register(client)}"
    return client
