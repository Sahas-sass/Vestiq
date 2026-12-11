from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_returns_status_and_checks():
    res = client.get("/api/v1/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] in {"ok", "degraded"}
    assert set(body["checks"]) == {"database", "redis"}


def test_openapi_docs_available():
    assert client.get("/openapi.json").status_code == 200
