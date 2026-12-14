"""Figures for the dashboard: emissions and buyer readiness."""

from datetime import date

from fastapi import APIRouter
from pydantic import BaseModel

from app.api.deps import CurrentTenant, DbSession, RequireTenantViewer
from app.services.carbon.calculator import monthly_emissions
from app.services.carbon.factors import FactorSet, load_factors
from app.services.compliance import Readiness, evaluate

router = APIRouter(tags=["insights"])


class MonthlyEmissionsOut(BaseModel):
    month: date
    scope2: float  # tonnes CO2e
    scope3: float


class EmissionsOut(BaseModel):
    months: list[MonthlyEmissionsOut]
    factors: FactorSet


@router.get("/emissions", response_model=EmissionsOut)
def emissions(db: DbSession, _user: RequireTenantViewer, tenant: CurrentTenant) -> dict:
    return {"months": monthly_emissions(db, tenant.id), "factors": load_factors()}


@router.get("/readiness", response_model=Readiness)
def readiness(db: DbSession, _user: RequireTenantViewer, tenant: CurrentTenant) -> Readiness:
    return evaluate(db, tenant)
