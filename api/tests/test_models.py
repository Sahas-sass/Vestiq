import app.models  # noqa: F401
from app.db.base import Base

EXPECTED_TABLES = {"tenants", "users", "documents", "extracted_fields", "audit_ledger"}


def test_all_core_tables_registered():
    assert EXPECTED_TABLES <= set(Base.metadata.tables)


def test_every_tenant_owned_table_has_tenant_id():
    for name in ("users", "documents", "audit_ledger"):
        assert "tenant_id" in Base.metadata.tables[name].c
