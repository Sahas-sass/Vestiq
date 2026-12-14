from sqlalchemy.orm import sessionmaker

from app import seed
from app.workers import tasks


def test_seed_builds_verified_history_once(client, db_session, monkeypatch):
    maker = sessionmaker(bind=db_session.get_bind(), autoflush=False, expire_on_commit=False)
    monkeypatch.setattr(seed, "SessionLocal", maker)
    monkeypatch.setattr(tasks, "SessionLocal", maker)
    monkeypatch.setattr(seed.settings, "llm_api_key", "test-key")
    seed.main()
    seed.main()  # running it again must not add anything
    assert seed.settings.llm_api_key == "test-key"  # the running app still needs it

    login = {"username": seed.DEMO_EMAIL, "password": seed.settings.demo_password}
    token = client.post("/api/v1/auth/login", data=login).json()["access_token"]
    client.headers["Authorization"] = f"Bearer {token}"

    docs = client.get("/api/v1/documents").json()
    assert len(docs) == 6 and {d["status"] for d in docs} == {"verified"}
    ledger = client.get("/api/v1/ledger/verify").json()
    assert ledger == {"valid": True, "entries": 6, "problem": None}
    months = client.get("/api/v1/emissions").json()["months"]
    assert [m["month"] for m in months] == ["2026-08-01", "2026-09-01", "2026-10-01"]
    assert all(m["scope2"] > m["scope3"] > 0 for m in months)

    # Every demo role can log in. The mill sees only the three invoices it sent.
    login["username"] = seed.SUPPLIER_EMAIL
    token = client.post("/api/v1/auth/login", data=login).json()["access_token"]
    docs = client.get("/api/v1/documents", headers={"Authorization": f"Bearer {token}"}).json()
    assert [d["doc_type"] for d in docs] == ["fabric_invoice"] * 3
    login["username"] = seed.BUYER_EMAIL
    assert client.post("/api/v1/auth/login", data=login).status_code == 200
