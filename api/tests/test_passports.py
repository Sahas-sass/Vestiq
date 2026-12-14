import json

import pytest
from sqlalchemy import select

from app.core.config import settings
from app.models import ProductPassport
from app.services.passport.export import passport_path
from tests.conftest import register
from tests.helpers import BILL, CERTIFICATE, INVOICE, upload_and_verify

GTIN = "9521234543213"  # GS1 keeps prefix 952 for examples
PUBLIC = "/api/v1/public/passports"


@pytest.fixture(autouse=True)
def fixed_today(monkeypatch):
    """Keep the sample documents 'recent' whenever the tests run."""
    from datetime import date

    from app.services.compliance import engine
    from app.services.passport import issue

    class FixedDate(date):
        @classmethod
        def today(cls):
            return cls(2026, 12, 16)

    monkeypatch.setattr(engine, "date", FixedDate)
    monkeypatch.setattr(issue, "date", FixedDate)
    monkeypatch.setattr(settings, "public_web_url", "")


def _create(client, invoice_id, **changes):
    body = {
        "product_name": "Recycled jersey T-shirt",
        "sku": "TEE-RC-180",
        "gtin": GTIN,
        "batch_number": "LOT-412",
        "quantity": 12000,
        "production_share": "40",
        "invoice_id": invoice_id,
    } | changes
    return client.post("/api/v1/passports", json=body)


@pytest.fixture
def invoice_id(auth_client, inline) -> str:
    upload_and_verify(auth_client, BILL)
    invoice = upload_and_verify(auth_client, INVOICE)
    upload_and_verify(auth_client, CERTIFICATE)
    return invoice


def test_gap_blocks_passport(auth_client, inline):
    upload_and_verify(auth_client, BILL)
    invoice = upload_and_verify(auth_client, INVOICE)
    res = _create(auth_client, invoice)
    assert res.status_code == 422 and "Certificate for recycled fabric" in res.json()["detail"]


def test_public_passport_needs_no_login_and_hides_private_data(auth_client, invoice_id):
    passport_id = _create(auth_client, invoice_id).json()["id"]
    del auth_client.headers["Authorization"]
    res = auth_client.get(f"{PUBLIC}/{passport_id}")
    body = res.json()

    assert res.status_code == 200 and body["verified"] is True
    assert body["ledger_entries"] == 4
    emissions = body["data"]["emissions"]
    assert emissions["scope2_kg"] == 8187.1  # 40% of 20,467.65 kg
    assert emissions["scope3_kg"] == 2046.2
    assert emissions["per_item_kg"] == 0.853
    assert body["data"]["certificate"]["number"] == "SPECIMEN-GRS-2026-0417"
    assert len(body["data"]["evidence"]) == 3
    for private in ("0401928374", "13815", "1244550", "owner@factory.lk", "SLT-2026-1187"):
        assert private not in res.text


def test_jsonld_and_digital_link(auth_client, invoice_id):
    passport_id = _create(auth_client, invoice_id).json()["id"]
    res = auth_client.get(f"{PUBLIC}/{passport_id}/jsonld")
    doc = json.loads(res.text)
    assert res.headers["content-type"].startswith("application/ld+json")
    assert doc["gtin14"] == "09521234543213"
    assert doc["material"] == ["60% Recycled Cotton", "40% Recycled Polyester"]
    found = auth_client.get(f"{PUBLIC}/by-gtin/09521234543213/LOT-412")
    assert found.json() == {"id": passport_id}


def test_qr_uses_public_address(auth_client, db_session, invoice_id, monkeypatch):
    from app.api.routes import passports

    passport_id = _create(auth_client, invoice_id).json()["id"]
    path = passport_path(db_session.scalar(select(ProductPassport)))
    assert path == "/01/09521234543213/10/LOT-412"

    urls = []
    real = passports.qr_image
    monkeypatch.setattr(passports, "qr_image", lambda url, k: urls.append(url) or real(url, k))
    qr = f"{PUBLIC}/{passport_id}/qr.svg"
    assert b"<svg" in auth_client.get(qr).content
    auth_client.get(qr, headers={"x-forwarded-host": "abc.ngrok-free.app"})
    auth_client.get(qr, headers={"x-forwarded-host": "evil.com/path?"})
    monkeypatch.setattr(settings, "public_web_url", "https://vestiq.example/")
    auth_client.get(qr)
    bases = ["http://localhost:3000", "https://abc.ngrok-free.app"]
    bases += ["http://localhost:3000", "https://vestiq.example"]
    assert urls == [b + path for b in bases]
    assert auth_client.get(f"{PUBLIC}/{passport_id}/qr.png").content.startswith(b"\x89PNG")


def test_tampered_passport_is_not_verified(auth_client, db_session, invoice_id):
    passport_id = _create(auth_client, invoice_id).json()["id"]
    passport = db_session.scalar(select(ProductPassport))
    data = json.loads(json.dumps(passport.data))
    data["emissions"]["scope2_kg"] = 1
    passport.data = data
    db_session.commit()
    assert auth_client.get(f"{PUBLIC}/{passport_id}").json()["verified"] is False


@pytest.mark.parametrize(
    "bad",
    [
        {"gtin": "9521234543210"},
        {"gtin": "123"},
        {"batch_number": "a/b"},
        {"quantity": 0},
        {"production_share": "101"},
    ],
)
def test_bad_input_rejected(auth_client, invoice_id, bad):
    assert _create(auth_client, invoice_id, **bad).status_code == 422


def test_same_batch_cannot_be_issued_twice(auth_client, invoice_id):
    assert _create(auth_client, invoice_id).status_code == 201
    assert _create(auth_client, invoice_id).status_code == 409
    # Without a GTIN the link uses the passport id, so this is allowed
    assert _create(auth_client, invoice_id, gtin="").status_code == 201
    assert len(auth_client.get("/api/v1/passports").json()) == 2


def test_other_factory_cannot_use_my_invoice(auth_client, invoice_id):
    auth_client.headers["Authorization"] = f"Bearer {register(auth_client, 'b@b.lk', 'Factory B')}"
    assert _create(auth_client, invoice_id).status_code == 422
    assert auth_client.get("/api/v1/passports").json() == []
