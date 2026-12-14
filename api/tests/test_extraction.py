import json
from decimal import Decimal
from pathlib import Path

import httpx
import pytest

from app.core.config import settings
from app.models.enums import DocumentType
from app.services.extraction import extract, llm
from app.services.extraction.fields import FieldSpec, parse_value, specs_for

SAMPLES = Path(__file__).resolve().parents[2] / "samples" / "documents"
BILL = SAMPLES / "ceb_electricity_bill_2026-11.pdf"
INVOICE = SAMPLES / "recycled_fabric_invoice_SLT-2026-1187.pdf"
CERTIFICATE = SAMPLES / "grs_certificate_SPECIMEN-2026-0417.pdf"


@pytest.fixture(autouse=True)
def no_llm_key(monkeypatch):
    monkeypatch.setattr(settings, "llm_api_key", "")


def _values(path: Path, doc_type: DocumentType) -> dict:
    result = extract(path, "application/pdf", doc_type)
    assert result.error is None
    assert result.method == "offline"
    return {f.name: f.text for f in result.fields}


def test_offline_reads_sample_bill():
    assert _values(BILL, DocumentType.UTILITY_BILL) == {
        "customer_name": "Demo Factory",
        "account_number": "0401928374",
        "period_start": "2026-11-01",
        "period_end": "2026-11-30",
        "electricity_kwh": "48250",
        "total_amount": "1244550",
    }


def test_offline_reads_sample_invoice():
    assert _values(INVOICE, DocumentType.FABRIC_INVOICE) == {
        "invoice_number": "SLT-2026-1187",
        "invoice_date": "2026-11-18",
        "supplier_name": "Serendib Loop Textiles (Pvt) Ltd",
        "fibre_composition": "60% Recycled Cotton, 40% Recycled Polyester",
        "net_weight_kg": "2400",
        "country_of_origin": "Sri Lanka",
        "certificate_number": "SPECIMEN-GRS-2026-0417",
    }


def test_offline_reads_sample_certificate():
    assert _values(CERTIFICATE, DocumentType.CERTIFICATE) == {
        "certificate_number": "SPECIMEN-GRS-2026-0417",
        "certificate_holder": "Serendib Loop Textiles (Pvt) Ltd",
        "standard": "Global Recycled Standard (GRS) 4.0",
        "certified_materials": "Recycled Cotton, Recycled Polyester",
        "issue_date": "2026-03-01",
        "valid_until": "2027-02-28",
    }


def test_unreadable_file_still_returns_empty_fields(tmp_path):
    broken = tmp_path / "scan.pdf"
    broken.write_bytes(b"%PDF-1.4 nothing here")
    result = extract(broken, "application/pdf", DocumentType.UTILITY_BILL)
    assert result.error
    assert len(result.fields) == len(specs_for(DocumentType.UTILITY_BILL))
    assert all(f.text is None and f.confidence == 0 for f in result.fields)


def _fake_response(payload, status=200):
    body = {"steps": [{"content": [{"text": json.dumps(payload)}]}]}
    return httpx.Response(status, json=body, request=httpx.Request("POST", llm.API_URL))


def test_llm_result_is_used_and_cleaned(monkeypatch):
    monkeypatch.setattr(settings, "llm_api_key", "test-key")
    sent = {}

    def fake_post(url, **kwargs):
        sent.update(kwargs)
        return _fake_response(
            {
                "electricity_kwh": {"value": "48,250 kWh", "confidence": 1.7},
                "period_end": {"value": "30/11/2026", "confidence": 0.6},
                "period_start": {"value": "sometime", "confidence": 0.9},
            }
        )

    monkeypatch.setattr(llm.httpx, "post", fake_post)
    result = extract(BILL, "application/pdf", DocumentType.UTILITY_BILL)
    fields = {f.name: f for f in result.fields}

    assert result.method == "ai"
    assert sent["headers"]["x-goog-api-key"] == "test-key"
    assert sent["json"]["input"][0]["type"] == "document"
    assert fields["electricity_kwh"].number == Decimal("48250")
    assert fields["electricity_kwh"].confidence == 1
    assert fields["period_end"].text == "2026-11-30"
    # An unusable value is dropped instead of being passed on
    assert fields["period_start"].text is None and fields["period_start"].confidence == 0


@pytest.mark.parametrize("failure", ["timeout", "http_500", "garbage"])
def test_llm_failure_falls_back_to_offline(monkeypatch, failure):
    monkeypatch.setattr(settings, "llm_api_key", "test-key")

    def fake_post(url, **kwargs):
        if failure == "timeout":
            raise httpx.ReadTimeout("slow")
        return _fake_response("nope", 500 if failure == "http_500" else 200)

    monkeypatch.setattr(llm.httpx, "post", fake_post)
    result = extract(BILL, "application/pdf", DocumentType.UTILITY_BILL)
    assert result.method == "offline"
    assert result.error is None


@pytest.mark.parametrize("raw", ["abc", "-5", "0", "NaN", "Infinity", "1e30"])
def test_bad_numbers_rejected(raw):
    with pytest.raises(ValueError):
        parse_value(FieldSpec("kwh", "Electricity", "number", "kWh"), raw)


def test_llm_retries_once_when_busy(monkeypatch):
    monkeypatch.setattr(settings, "llm_api_key", "test-key")
    answer = {"electricity_kwh": {"value": "48250", "confidence": 0.9}}
    replies = [_fake_response({}, 503), _fake_response(answer)]
    monkeypatch.setattr(llm.httpx, "post", lambda *args, **kwargs: replies.pop(0))
    result = extract(BILL, "application/pdf", DocumentType.UTILITY_BILL)
    assert result.method == "ai"
    assert replies == []
