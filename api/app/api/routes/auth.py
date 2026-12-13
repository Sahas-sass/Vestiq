from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select

from app.api.deps import CurrentUser, DbSession
from app.core.security import create_access_token, hash_password, verify_password
from app.models import Tenant, User
from app.models.enums import UserRole
from app.schemas.auth import RegisterIn, TokenOut, UserOut

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=TokenOut, status_code=status.HTTP_201_CREATED)
def register(body: RegisterIn, db: DbSession) -> TokenOut:
    """Create a factory (tenant) and its first user, the owner."""
    if db.scalar(select(User).where(User.email == body.email)) is not None:
        raise HTTPException(status.HTTP_409_CONFLICT, "An account with this email already exists.")

    tenant = Tenant(name=body.company_name.strip(), city=body.city)
    user = User(
        tenant=tenant,
        email=body.email,
        full_name=body.full_name.strip(),
        hashed_password=hash_password(body.password),
        role=UserRole.OWNER,
    )
    db.add_all([tenant, user])
    db.commit()
    return TokenOut(access_token=create_access_token(user.id, tenant.id))


@router.post("/login", response_model=TokenOut)
def login(form: Annotated[OAuth2PasswordRequestForm, Depends()], db: DbSession) -> TokenOut:
    """OAuth2 password flow: send `username` (the email) and `password` as form fields."""
    user = db.scalar(select(User).where(User.email == form.username.strip().lower()))
    if user is None or not verify_password(form.password, user.hashed_password):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Incorrect email or password.")
    if not user.is_active:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "This account is disabled.")
    return TokenOut(access_token=create_access_token(user.id, user.tenant_id))


@router.get("/me", response_model=UserOut)
def me(user: CurrentUser) -> User:
    return user
