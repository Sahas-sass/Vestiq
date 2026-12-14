from datetime import date

import pytest
from sqlalchemy import select

from app.models import Tenant
from app.services.compliance import evaluate
from app.services.compliance.engine import load_rules
from tests.helpers import BILL, CERTIFICATE, INVOICE, upload_and_verify

TODAY = date(2026, 12, 16)


@pytest.fixture
def readiness(auth_client, db_session, inline):
    def run(today: date = TODAY):
        result = evaluate(db_session, db_session.scalar(select(Tenant)), today)
        return result, {c.id: c for c in result.checks}

    return run


def test_rules_file_is_valid():
    assert len({r.id for r in load_rules().rules}) == len(load_rules().rules) == 8


def test_demo_story_gap_opens_then_closes(auth_client, readiness):
    upload_and_verify(auth_client, BILL)
    upload_and_verify(auth_client, INVOICE)
    before, checks = readiness()
    gap = checks["recycled_claim_certified"]
    assert not gap.passed and gap.severity == "critical"
    assert "SLT-2026-1187" in gap.detail and gap.fix
    assert before.checks[0].id == "recycled_claim_certified"
    assert [c.id for c in before.blocking] == ["recycled_claim_certified"]

    upload_and_verify(auth_client, CERTIFICATE)
    after, checks = readiness()
    assert checks["recycled_claim_certified"].passed
    assert after.score == before.score + 25
    assert after.blocking == []


@pytest.mark.parametrize(
    ("edit", "reason"),
    [
        ({"certificate_number": "OTHER-1"}, "no matching certificate"),
        ({"certificate_holder": "Another Mill"}, "another company"),
        ({"standard": "OEKO-TEX 100"}, "not for a recycled standard"),
        ({"issue_date": "2026-12-01"}, "not valid on the invoice date"),
        ({"valid_until": "2026-12-10"}, "expired on 2026-12-10"),
        ({"certified_materials": "Recycled Cotton"}, "does not cover every recycled fibre"),
    ],
)
def test_wrong_certificate_does_not_close_the_gap(auth_client, readiness, edit, reason):
    upload_and_verify(auth_client, INVOICE)
    upload_and_verify(auth_client, CERTIFICATE, **edit)
    _, checks = readiness()
    assert not checks["recycled_claim_certified"].passed
    assert reason in checks["recycled_claim_certified"].detail


def test_old_bill_is_not_enough(auth_client, readiness):
    upload_and_verify(auth_client, BILL)
    assert readiness()[1]["electricity_verified"].passed
    assert not readiness(date(2027, 2, 1))[1]["electricity_verified"].passed


def test_new_factory_scores_low(auth_client, readiness):
    result, _ = readiness()
    assert result.score == 15  # only the (empty) audit trail is in order
    assert auth_client.get("/api/v1/readiness").json()["score"] == 15
