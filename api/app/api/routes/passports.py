import json
import re
import uuid
from typing import Literal

from fastapi import APIRouter, HTTPException, Request, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.api.deps import CurrentTenant, DbSession, RequireFactoryStaff, RequireTenantViewer
from app.core.config import settings
from app.models import ProductPassport
from app.schemas.passport import PassportIn, PassportOut, PublicPassportOut
from app.services.passport.export import passport_path, qr_image, to_jsonld
from app.services.passport.issue import PassportError, check_passport, issue_passport

router = APIRouter(prefix="/passports", tags=["passports"])
public_router = APIRouter(prefix="/public/passports", tags=["public passports"])


@router.post("", response_model=PassportOut, status_code=status.HTTP_201_CREATED)
def create_passport(
    body: PassportIn, db: DbSession, user: RequireFactoryStaff, tenant: CurrentTenant
) -> ProductPassport:
    try:
        passport = issue_passport(db, tenant, user, body)
        db.commit()
    except PassportError as exc:
        db.rollback()
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, str(exc)) from None
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status.HTTP_409_CONFLICT, "A passport for this GTIN and batch already exists."
        ) from None
    return passport


@router.get("", response_model=list[PassportOut])
def list_passports(
    db: DbSession, _user: RequireTenantViewer, tenant: CurrentTenant
) -> list[ProductPassport]:
    return list(
        db.scalars(
            select(ProductPassport)
            .where(ProductPassport.tenant_id == tenant.id)
            .order_by(ProductPassport.created_at.desc())
        )
    )


# --- Public: anyone with the link or QR code, no login ---


def _get_public(db: DbSession, passport_id: uuid.UUID) -> ProductPassport:
    passport = db.get(ProductPassport, passport_id)
    if passport is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Passport not found.")
    return passport


@public_router.get("/by-gtin/{gtin}/{batch_number}")
def find_by_gtin(gtin: str, batch_number: str, db: DbSession) -> dict[str, uuid.UUID]:
    """Resolve a GS1 Digital Link to a passport id."""
    passport_id = db.scalar(
        select(ProductPassport.id).where(
            ProductPassport.gtin == gtin.zfill(14), ProductPassport.batch_number == batch_number
        )
    )
    if passport_id is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Passport not found.")
    return {"id": passport_id}


@public_router.get("/{passport_id}", response_model=PublicPassportOut)
def public_passport(passport_id: uuid.UUID, db: DbSession) -> PublicPassportOut:
    passport = _get_public(db, passport_id)
    check = check_passport(db, passport)
    return PublicPassportOut(
        id=passport.id,
        data=passport.data,
        data_hash=passport.data_hash,
        verified=check.valid,
        ledger_entries=check.entries,
    )


@public_router.get("/{passport_id}/jsonld")
def passport_jsonld(passport_id: uuid.UUID, db: DbSession) -> Response:
    passport = _get_public(db, passport_id)
    return Response(
        json.dumps(to_jsonld(passport), indent=2, ensure_ascii=False),
        media_type="application/ld+json",
        headers={
            "Content-Disposition": f'attachment; filename="passport-{passport.batch_number}.jsonld"'
        },
    )


@public_router.get("/{passport_id}/qr.{kind}")
def passport_qr(
    passport_id: uuid.UUID, kind: Literal["svg", "png"], request: Request, db: DbSession
) -> Response:
    passport = _get_public(db, passport_id)
    return Response(
        qr_image(_web_base_url(request) + passport_path(passport), kind),
        media_type="image/svg+xml" if kind == "svg" else "image/png",
        headers={"Cache-Control": "no-store"},  # the address changes when a new tunnel starts
    )


def _web_base_url(request: Request) -> str:
    """Where the QR code should lead: PUBLIC_WEB_URL, or the site this page was opened on."""
    if settings.public_web_url:
        return settings.public_web_url.rstrip("/")
    host = request.headers.get("x-forwarded-host", "")
    if re.fullmatch(r"[A-Za-z0-9.-]+(:\d{1,5})?", host):
        local = host.split(":")[0] in {"localhost", "127.0.0.1"}
        return f"{'http' if local else 'https'}://{host}"
    return "http://localhost:3000"
