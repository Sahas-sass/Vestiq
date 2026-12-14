import pytest
from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError

from app.models import AuditLedgerEntry, Document, User
from app.models.enums import UserRole
from tests.helpers import BILL, CERTIFICATE, INVOICE, upload, upload_and_verify, verify

LEDGER = "/api/v1/ledger/verify"


def test_detail_lists_fields_with_confidence(auth_client, inline):
    doc = auth_client.get(f"/api/v1/documents/{upload(auth_client, BILL)}").json()
    fields = {f["name"]: f for f in doc["fields"]}
    assert doc["status"] == "needs_review"
    assert doc["extraction_method"] == "offline"
    assert fields["electricity_kwh"]["value"] == "48250"
    assert fields["electricity_kwh"]["unit"] == "kWh"
    assert fields["electricity_kwh"]["low_confidence"] is False


def test_file_can_be_downloaded_only_with_access(auth_client, inline):
    doc_id = upload(auth_client, BILL)
    res = auth_client.get(f"/api/v1/documents/{doc_id}/file")
    assert res.status_code == 200 and res.content.startswith(b"%PDF")
    del auth_client.headers["Authorization"]
    assert auth_client.get(f"/api/v1/documents/{doc_id}/file").status_code == 401


def test_verify_locks_document_and_writes_ledger(auth_client, db_session, inline):
    doc_id = upload(auth_client, BILL)
    res = verify(auth_client, doc_id, electricity_kwh="48,000")
    assert res.status_code == 200, res.text
    assert res.json()["status"] == "verified"
    assert res.json()["verified_at"]

    entry = db_session.scalar(select(AuditLedgerEntry))
    assert entry.payload["edited_fields"] == ["electricity_kwh"]
    assert entry.payload["document"]["fields"]["electricity_kwh"] == "48000"
    assert auth_client.get(LEDGER).json() == {"valid": True, "entries": 1, "problem": None}

    assert verify(auth_client, doc_id).status_code == 422
    assert auth_client.post(f"/api/v1/documents/{doc_id}/retry", json={}).status_code == 409


@pytest.mark.parametrize(
    ("fields", "message"),
    [
        ({"electricity_kwh": "lots"}, "must be a number"),
        ({"electricity_kwh": ""}, "is required"),
        ({"period_end": "2026-10-01"}, "ends before it starts"),
        ({"status": "verified"}, "Unknown field"),
    ],
)
def test_bad_values_are_rejected_and_not_saved(auth_client, inline, fields, message):
    doc_id = upload(auth_client, BILL)
    res = verify(auth_client, doc_id, **fields)
    assert res.status_code == 422 and message in res.json()["detail"]
    assert auth_client.get(f"/api/v1/documents/{doc_id}").json()["status"] == "needs_review"
    assert auth_client.get(LEDGER).json()["entries"] == 0


@pytest.mark.parametrize("sample", [BILL, INVOICE])
def test_same_bill_or_invoice_is_not_counted_twice(auth_client, inline, sample):
    upload_and_verify(auth_client, sample)
    copy = upload(auth_client, sample, salt=b"\n% scanned again")
    res = verify(auth_client, copy)
    assert res.status_code == 422 and "already" in res.json()["detail"]


def test_retry_can_change_the_type(auth_client, inline):
    doc_id = upload(auth_client, (BILL[0], "certificate"))
    assert auth_client.get(f"/api/v1/documents/{doc_id}").json()["status"] == "failed"
    auth_client.post(f"/api/v1/documents/{doc_id}/retry", json={"doc_type": "utility_bill"})
    doc = auth_client.get(f"/api/v1/documents/{doc_id}").json()
    assert doc["status"] == "needs_review" and doc["doc_type"] == "utility_bill"


def test_only_factory_staff_can_verify(auth_client, db_session, inline):
    doc_id = upload(auth_client, BILL)
    db_session.scalar(select(User)).role = UserRole.SUPPLIER
    db_session.commit()
    assert verify(auth_client, doc_id).status_code == 403
    assert auth_client.get(LEDGER).status_code == 403


def test_ledger_detects_changed_value_and_changed_entry(auth_client, db_session, inline):
    for sample in (BILL, INVOICE, CERTIFICATE):
        upload_and_verify(auth_client, sample)
    assert auth_client.get(LEDGER).json() == {"valid": True, "entries": 3, "problem": None}

    db_session.execute(
        text("UPDATE extracted_fields SET value_text='1' WHERE field_name='electricity_kwh'")
    )
    db_session.commit()
    db_session.expire_all()
    assert "no longer matches" in auth_client.get(LEDGER).json()["problem"]

    # Even someone who removes the database guard cannot rewrite history unnoticed
    db_session.execute(text("DROP TRIGGER audit_ledger_no_update"))
    db_session.execute(text("UPDATE audit_ledger SET action='x' WHERE id=2"))
    db_session.commit()
    db_session.expire_all()
    assert auth_client.get(LEDGER).json()["problem"] == "Entry 2 has been changed."


def test_ledger_rows_cannot_be_changed_or_deleted(auth_client, db_session, inline):
    upload_and_verify(auth_client, BILL)
    for sql in ("UPDATE audit_ledger SET action='x'", "DELETE FROM audit_ledger"):
        with pytest.raises(IntegrityError, match="append-only"):
            db_session.execute(text(sql))
        db_session.rollback()


def test_verified_document_is_not_overwritten_by_a_late_worker(auth_client, db_session, inline):
    from app.workers.tasks import process_document

    doc_id = upload_and_verify(auth_client, BILL, electricity_kwh="48000")
    assert process_document(doc_id) == "verified"
    db_session.expire_all()
    doc = db_session.scalar(select(Document))
    assert {f.field_name: f.value_text for f in doc.fields}["electricity_kwh"] == "48000"
