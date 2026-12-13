import hashlib
from pathlib import Path

from app.core.config import settings

PDF = b"%PDF-1.4 fake ceb bill"


def _upload(client, content=PDF, name="ceb_bill.pdf", ctype="application/pdf", **form):
    return client.post("/api/v1/documents", files={"file": (name, content, ctype)}, data=form)


def test_upload_stores_file_hashes_and_enqueues(auth_client, queued):
    res = _upload(auth_client, doc_type="utility_bill")

    assert res.status_code == 201, res.text
    body = res.json()
    assert body["sha256"] == hashlib.sha256(PDF).hexdigest()
    assert body["size_bytes"] == len(PDF)
    assert body["doc_type"] == "utility_bill"
    assert body["status"] == "uploaded"
    assert queued == [body["id"]]

    files = list(Path(settings.upload_dir).rglob("*.pdf"))
    assert len(files) == 1 and files[0].read_bytes() == PDF


def test_list_and_get_documents(auth_client, queued):
    doc_id = _upload(auth_client).json()["id"]

    listed = auth_client.get("/api/v1/documents").json()
    assert [d["id"] for d in listed] == [doc_id]
    assert auth_client.get(f"/api/v1/documents/{doc_id}").json()["id"] == doc_id


def test_unknown_document_returns_404(auth_client):
    res = auth_client.get("/api/v1/documents/00000000-0000-0000-0000-000000000000")
    assert res.status_code == 404


def test_duplicate_upload_rejected(auth_client, queued):
    assert _upload(auth_client).status_code == 201
    res = _upload(auth_client, name="copy.pdf")
    assert res.status_code == 409
    assert len(list(Path(settings.upload_dir).rglob("*.pdf"))) == 1


def test_unsupported_type_rejected(auth_client, queued):
    res = _upload(auth_client, content=b"MZ", name="evil.exe", ctype="application/x-msdownload")
    assert res.status_code == 415
    assert queued == []


def test_empty_file_rejected(auth_client, queued):
    assert _upload(auth_client, content=b"").status_code == 400


def test_oversized_file_rejected(auth_client, queued, monkeypatch):
    monkeypatch.setattr(settings, "max_upload_bytes", 10)
    assert _upload(auth_client).status_code == 413
    assert not list(Path(settings.upload_dir).rglob("*.pdf"))


def test_documents_require_auth(client, queued):
    assert client.get("/api/v1/documents").status_code == 401
    assert _upload(client).status_code == 401
    assert queued == []


def test_documents_are_isolated_per_tenant(client, queued):
    from tests.conftest import register

    token_a = register(client, "a@factory.lk", "Factory A")
    token_b = register(client, "b@factory.lk", "Factory B")
    a = {"Authorization": f"Bearer {token_a}"}
    b = {"Authorization": f"Bearer {token_b}"}

    res = client.post(
        "/api/v1/documents", files={"file": ("a.pdf", PDF, "application/pdf")}, headers=a
    )
    doc_id = res.json()["id"]

    assert client.get("/api/v1/documents", headers=b).json() == []
    assert client.get(f"/api/v1/documents/{doc_id}", headers=b).status_code == 404
    # Same file is not a duplicate for another tenant
    res_b = client.post(
        "/api/v1/documents", files={"file": ("a.pdf", PDF, "application/pdf")}, headers=b
    )
    assert res_b.status_code == 201
