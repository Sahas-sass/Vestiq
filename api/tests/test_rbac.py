from pathlib import Path

import pytest
from fastapi import HTTPException

from app.api.deps import require_roles
from app.core.config import settings
from app.core.security import create_access_token, hash_password
from app.models import Tenant, User
from app.models.enums import UserRole


def _make_user(db_session, tenant: Tenant, email: str, role: UserRole) -> tuple[User, dict]:
    user = User(
        tenant_id=tenant.id,
        email=email,
        full_name=f"Test {role.value}",
        hashed_password=hash_password("secret-pass-1"),
        role=role,
    )
    db_session.add(user)
    db_session.commit()
    token = create_access_token(user.id, tenant.id)
    return user, {"Authorization": f"Bearer {token}"}


def _upload(client, headers: dict, content: bytes, name: str = "bill.pdf"):
    return client.post(
        "/api/v1/documents",
        files={"file": (name, content, "application/pdf")},
        headers=headers,
    )


def test_buyer_viewer_cannot_upload_documents(client, db_session, queued):
    tenant = Tenant(name="Demo Factory", city="Colombo")
    db_session.add(tenant)
    db_session.commit()
    _, viewer_headers = _make_user(db_session, tenant, "buyer@brand.de", UserRole.BUYER_VIEWER)

    res = _upload(client, viewer_headers, b"%PDF-1.4 viewer attempt")

    assert res.status_code == 403
    assert queued == []
    assert not list(Path(settings.upload_dir).rglob("*.pdf"))


@pytest.mark.parametrize("role", [UserRole.OWNER, UserRole.MANAGER, UserRole.SUPPLIER])
def test_allowed_roles_can_upload_documents(client, db_session, queued, role):
    tenant = Tenant(name="Demo Factory", city="Colombo")
    db_session.add(tenant)
    db_session.commit()
    _, headers = _make_user(db_session, tenant, f"{role.value}@factory.lk", role)

    res = _upload(client, headers, f"%PDF-1.4 {role.value}".encode())

    assert res.status_code == 201, res.text
    assert queued == [res.json()["id"]]


def test_staff_see_all_tenant_documents_and_buyers_see_none(client, db_session, queued):
    tenant = Tenant(name="Demo Factory", city="Colombo")
    db_session.add(tenant)
    db_session.commit()
    _, owner_h = _make_user(db_session, tenant, "owner@factory.lk", UserRole.OWNER)
    _, manager_h = _make_user(db_session, tenant, "manager@factory.lk", UserRole.MANAGER)
    _, supplier_h = _make_user(db_session, tenant, "mill@supplier.lk", UserRole.SUPPLIER)
    _, viewer_h = _make_user(db_session, tenant, "buyer@brand.de", UserRole.BUYER_VIEWER)

    owner_doc = _upload(client, owner_h, b"%PDF-1.4 ceb bill", "ceb.pdf").json()["id"]
    supplier_doc = _upload(client, supplier_h, b"%PDF-1.4 grs cert", "grs.pdf").json()["id"]
    expected = {owner_doc, supplier_doc}

    for headers in (owner_h, manager_h):
        listed = client.get("/api/v1/documents", headers=headers)
        assert listed.status_code == 200
        assert {d["id"] for d in listed.json()} == expected
        for doc_id in expected:
            assert client.get(f"/api/v1/documents/{doc_id}", headers=headers).status_code == 200

    for path in ("", f"/{owner_doc}", f"/{owner_doc}/file"):
        assert client.get(f"/api/v1/documents{path}", headers=viewer_h).status_code == 403


@pytest.mark.parametrize("path", ["emissions", "readiness", "ledger/verify", "passports"])
def test_buyers_see_factory_figures_and_suppliers_do_not(client, db_session, path):
    tenant = Tenant(name="Demo Factory", city="Colombo")
    db_session.add(tenant)
    db_session.commit()
    _, viewer_h = _make_user(db_session, tenant, "buyer@brand.de", UserRole.BUYER_VIEWER)
    _, supplier_h = _make_user(db_session, tenant, "mill@supplier.lk", UserRole.SUPPLIER)

    assert client.get(f"/api/v1/{path}", headers=viewer_h).status_code == 200
    assert client.get(f"/api/v1/{path}", headers=supplier_h).status_code == 403


def test_supplier_only_sees_own_documents(client, db_session, queued):
    tenant = Tenant(name="Demo Factory", city="Colombo")
    db_session.add(tenant)
    db_session.commit()
    _, owner_h = _make_user(db_session, tenant, "owner@factory.lk", UserRole.OWNER)
    _, sup_a_h = _make_user(db_session, tenant, "mill-a@supplier.lk", UserRole.SUPPLIER)
    _, sup_b_h = _make_user(db_session, tenant, "mill-b@supplier.lk", UserRole.SUPPLIER)

    owner_doc = _upload(client, owner_h, b"%PDF-1.4 factory bill", "ceb.pdf").json()["id"]
    sup_a_doc = _upload(client, sup_a_h, b"%PDF-1.4 mill a inv", "a.pdf").json()["id"]
    sup_b_doc = _upload(client, sup_b_h, b"%PDF-1.4 mill b inv", "b.pdf").json()["id"]

    listed = client.get("/api/v1/documents", headers=sup_a_h)
    assert listed.status_code == 200
    assert [d["id"] for d in listed.json()] == [sup_a_doc]

    assert client.get(f"/api/v1/documents/{sup_a_doc}", headers=sup_a_h).status_code == 200
    assert client.get(f"/api/v1/documents/{owner_doc}", headers=sup_a_h).status_code == 403
    assert client.get(f"/api/v1/documents/{sup_b_doc}", headers=sup_a_h).status_code == 403

    # Sending the same file as someone else must not reveal its name
    duplicate = _upload(client, sup_a_h, b"%PDF-1.4 factory bill", "copy.pdf")
    assert duplicate.status_code == 409
    assert "ceb.pdf" not in duplicate.text


def test_require_roles_checker_enforces_exact_role_set(db_session):
    tenant = Tenant(name="Demo Factory", city="Colombo")
    db_session.add(tenant)
    db_session.commit()

    users = {}
    for role in UserRole:
        user = User(
            tenant_id=tenant.id,
            email=f"{role.value}@factory.lk",
            full_name=f"Test {role.value}",
            hashed_password=hash_password("secret-pass-1"),
            role=role,
        )
        db_session.add(user)
        users[role] = user
    db_session.commit()

    owner_only = require_roles(UserRole.OWNER)
    assert owner_only(users[UserRole.OWNER]) is users[UserRole.OWNER]
    for denied in (UserRole.MANAGER, UserRole.SUPPLIER, UserRole.BUYER_VIEWER):
        with pytest.raises(HTTPException) as exc:
            owner_only(users[denied])
        assert exc.value.status_code == 403

    staff_only = require_roles(UserRole.OWNER, UserRole.MANAGER)
    assert staff_only(users[UserRole.OWNER]) is users[UserRole.OWNER]
    assert staff_only(users[UserRole.MANAGER]) is users[UserRole.MANAGER]
    for denied in (UserRole.SUPPLIER, UserRole.BUYER_VIEWER):
        with pytest.raises(HTTPException) as exc:
            staff_only(users[denied])
        assert exc.value.status_code == 403
