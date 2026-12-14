import json
from decimal import Decimal
from functools import lru_cache

from pydantic import BaseModel

from app.core.config import ROOT_DIR

FACTORS_FILE = ROOT_DIR / "data" / "emission_factors" / "factors.json"


class EmissionFactor(BaseModel):
    id: str
    label: str
    scope: int
    unit: str
    kg_co2e_per_unit: Decimal
    source: str
    url: str
    note: str


class FactorSet(BaseModel):
    version: str
    notes: str
    factors: list[EmissionFactor]

    def get(self, factor_id: str) -> EmissionFactor | None:
        return next((f for f in self.factors if f.id == factor_id), None)


@lru_cache
def load_factors() -> FactorSet:
    return FactorSet.model_validate(json.loads(FACTORS_FILE.read_text(encoding="utf-8")))
