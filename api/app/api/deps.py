from collections.abc import Callable
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import InvalidTokenError, decode_access_token
from app.db.session import get_db
from app.models import Tenant, User
from app.models.enums import UserRole

DbSession = Annotated[Session, Depends(get_db)]

oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.api_prefix}/auth/login")

_UNAUTHORIZED = HTTPException(
    status.HTTP_401_UNAUTHORIZED,
    "Not authenticated.",
    headers={"WWW-Authenticate": "Bearer"},
)


def get_current_user(db: DbSession, token: Annotated[str, Depends(oauth2_scheme)]) -> User:
    try:
        user_id = decode_access_token(token)
    except InvalidTokenError:
        raise _UNAUTHORIZED from None
    user = db.get(User, user_id)
    if user is None or not user.is_active:
        raise _UNAUTHORIZED
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def get_current_tenant(user: CurrentUser) -> Tenant:
    """Tenant that owns the request. Every data query must filter by its id."""
    return user.tenant


CurrentTenant = Annotated[Tenant, Depends(get_current_tenant)]


def require_roles(*allowed_roles: UserRole) -> Callable[[User], User]:
    """Return a dependency that ensures the current user holds one of `allowed_roles`."""
    allowed = frozenset(allowed_roles)

    def _check_role(user: CurrentUser) -> User:
        if user.role not in allowed:
            raise HTTPException(
                status.HTTP_403_FORBIDDEN,
                "Insufficient permissions for this action.",
            )
        return user

    return _check_role


RequireOwner = Annotated[User, Depends(require_roles(UserRole.OWNER))]
RequireFactoryStaff = Annotated[
    User, Depends(require_roles(UserRole.OWNER, UserRole.MANAGER))
]
RequireDocumentUploader = Annotated[
    User, Depends(require_roles(UserRole.OWNER, UserRole.MANAGER, UserRole.SUPPLIER))
]
RequireDocumentViewer = Annotated[
    User,
    Depends(
        require_roles(
            UserRole.OWNER,
            UserRole.MANAGER,
            UserRole.SUPPLIER,
            UserRole.BUYER_VIEWER,
        )
    ),
]
# Factory-wide figures: everyone in the tenant except suppliers, who only see their own uploads
RequireTenantViewer = Annotated[
    User,
    Depends(require_roles(UserRole.OWNER, UserRole.MANAGER, UserRole.BUYER_VIEWER)),
]
