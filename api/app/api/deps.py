from typing import Annotated

from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models import Tenant

DbSession = Annotated[Session, Depends(get_db)]

DEMO_TENANT_NAME = "Demo Factory"


def get_current_tenant(db: DbSession) -> Tenant:
    """Tenant that owns the request.

    Temporary: returns a shared demo tenant until JWT auth is wired in.
    """
    tenant = db.scalar(select(Tenant).where(Tenant.name == DEMO_TENANT_NAME))
    if tenant is None:
        tenant = Tenant(name=DEMO_TENANT_NAME, city="Colombo")
        db.add(tenant)
        db.commit()
    return tenant


CurrentTenant = Annotated[Tenant, Depends(get_current_tenant)]
