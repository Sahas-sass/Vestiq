from fastapi import APIRouter
from pydantic import BaseModel, ConfigDict

from app.api.deps import CurrentTenant, DbSession, RequireTenantViewer
from app.services.ledger import check_ledger

router = APIRouter(prefix="/ledger", tags=["ledger"])


class LedgerCheckOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    valid: bool
    entries: int
    problem: str | None


@router.get("/verify", response_model=LedgerCheckOut)
def verify_ledger(db: DbSession, _user: RequireTenantViewer, tenant: CurrentTenant):
    """Recompute the factory's hash chain and report whether anything was changed."""
    return check_ledger(db, tenant.id)
