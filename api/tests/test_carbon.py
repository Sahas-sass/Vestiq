from decimal import Decimal

import pytest
from sqlalchemy import text

from app.services.carbon.factors import load_factors
from app.services.carbon.fibres import is_complete, parse_composition
from tests.helpers import BILL, INVOICE, upload, upload_and_verify, verify

EMISSIONS = "/api/v1/emissions"


def test_every_factor_has_a_source():
    for factor in load_factors().factors:
        assert factor.source and factor.url.startswith("https://")
        assert factor.kg_co2e_per_unit > 0


def test_composition_parsing():
    shares = parse_composition("60% Recycled Cotton, 40% Virgin Polyester")
    assert [(s.key, s.percent, s.recycled) for s in shares] == [
        ("recycled_cotton", Decimal(60), True),
        ("polyester", Decimal(40), False),
    ]
    assert is_complete(shares)
    assert not is_complete(parse_composition("60% Cotton"))
    assert not is_complete(parse_composition("cotton and some polyester"))


def test_verified_documents_become_scope_2_and_3(auth_client, inline):
    assert auth_client.get(EMISSIONS).json()["months"] == []
    upload_and_verify(auth_client, BILL)
    upload_and_verify(auth_client, INVOICE)
    assert auth_client.get(EMISSIONS).json()["months"] == [
        # 48,250 kWh x 0.4242 and 2,400 kg x (60% x 0.381 + 40% x 1.56)
        {"month": "2026-11-01", "scope2": 20.468, "scope3": 2.046}
    ]


@pytest.mark.parametrize(
    ("composition", "message"),
    [("60% Cotton", "add up to 100%"), ("100% Unobtainium", "no emission factor for Unobtainium")],
)
def test_unusable_composition_blocks_verification(auth_client, inline, composition, message):
    res = verify(auth_client, upload(auth_client, INVOICE), fibre_composition=composition)
    assert res.status_code == 422 and message in res.json()["detail"]
    assert auth_client.get(EMISSIONS).json()["months"] == []


def test_changed_emissions_break_the_audit_trail(auth_client, db_session, inline):
    upload_and_verify(auth_client, BILL)
    db_session.execute(text("UPDATE emission_records SET co2e_kg = 1"))
    db_session.commit()
    db_session.expire_all()
    assert auth_client.get("/api/v1/ledger/verify").json()["valid"] is False
