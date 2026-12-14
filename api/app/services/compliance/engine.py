from datetime import date
from functools import lru_cache
from typing import Literal

import yaml
from pydantic import BaseModel, Field, model_validator
from sqlalchemy.orm import Session

from app.core.config import ROOT_DIR
from app.models import Tenant
from app.models.enums import DocumentType
from app.services.compliance.checks import CHECKS, Facts
from app.services.ledger import check_ledger
from app.services.review import field_values, verified_documents

RULES_FILE = ROOT_DIR / "rules" / "espr_dpp.yaml"


class Rule(BaseModel):
    id: str
    check: str
    params: dict = Field(default_factory=dict)
    title: str
    reference: str
    severity: Literal["critical", "high", "medium", "low"]
    weight: int = Field(gt=0)
    blocks_passport: bool
    fix: str


class RuleSet(BaseModel):
    version: str
    rules: list[Rule]

    @model_validator(mode="after")
    def check_rules(self) -> "RuleSet":
        unknown = {r.check for r in self.rules} - set(CHECKS)
        if unknown:
            raise ValueError(f"Unknown checks: {sorted(unknown)}")
        if sum(r.weight for r in self.rules) != 100:
            raise ValueError("Rule weights must add up to 100.")
        return self

    def get(self, rule_id: str) -> Rule:
        return next(r for r in self.rules if r.id == rule_id)


class CheckResult(BaseModel):
    id: str
    title: str
    reference: str
    severity: str
    weight: int
    passed: bool
    detail: str
    fix: str | None
    blocks_passport: bool


class Readiness(BaseModel):
    score: int
    rules_version: str
    checks: list[CheckResult]

    @property
    def blocking(self) -> list[CheckResult]:
        return [c for c in self.checks if c.blocks_passport and not c.passed]


@lru_cache
def load_rules() -> RuleSet:
    return RuleSet.model_validate(yaml.safe_load(RULES_FILE.read_text(encoding="utf-8")))


def evaluate(db: Session, tenant: Tenant, today: date | None = None) -> Readiness:
    """Run every rule. Failed checks come first, the heaviest at the top."""

    def values(doc_type: DocumentType) -> list[dict]:
        return [field_values(d) for d in verified_documents(db, tenant.id, doc_type)]

    facts = Facts(
        today=today or date.today(),
        ledger_valid=check_ledger(db, tenant.id).valid,
        bills=values(DocumentType.UTILITY_BILL),
        invoices=values(DocumentType.FABRIC_INVOICE),
        certificates=values(DocumentType.CERTIFICATE),
        water_reports=len(verified_documents(db, tenant.id, DocumentType.WATER_REPORT)),
    )
    results = []
    for rule in load_rules().rules:
        passed, detail = CHECKS[rule.check](facts, **rule.params)
        results.append(
            CheckResult(
                **rule.model_dump(
                    include={"id", "title", "reference", "severity", "weight", "blocks_passport"}
                ),
                passed=passed,
                detail=detail,
                fix=None if passed else rule.fix,
            )
        )
    results.sort(key=lambda r: (r.passed, -r.weight))
    return Readiness(
        score=sum(r.weight for r in results if r.passed),
        rules_version=load_rules().version,
        checks=results,
    )
