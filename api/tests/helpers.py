"""Shared steps for tests that go through upload, extraction and verification."""

from pathlib import Path

from fastapi.testclient import TestClient

SAMPLES = Path(__file__).resolve().parents[2] / "samples" / "documents"
BILL = ("ceb_electricity_bill_2026-11.pdf", "utility_bill")
INVOICE = ("recycled_fabric_invoice_SLT-2026-1187.pdf", "fabric_invoice")
CERTIFICATE = ("grs_certificate_SPECIMEN-2026-0417.pdf", "certificate")


def upload(client: TestClient, sample: tuple[str, str], salt: bytes = b"") -> str:
    """Upload a sample PDF and return its id. `salt` makes a distinct copy of the same file."""
    name, doc_type = sample
    content = (SAMPLES / name).read_bytes() + salt
    res = client.post(
        "/api/v1/documents",
        files={"file": (name, content, "application/pdf")},
        data={"doc_type": doc_type},
    )
    assert res.status_code == 201, res.text
    return res.json()["id"]


def verify(client: TestClient, doc_id: str, **fields):
    return client.post(f"/api/v1/documents/{doc_id}/verify", json={"fields": fields})


def upload_and_verify(client: TestClient, sample: tuple[str, str], **fields) -> str:
    doc_id = upload(client, sample)
    res = verify(client, doc_id, **fields)
    assert res.status_code == 200, res.text
    return doc_id
