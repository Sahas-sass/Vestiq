from collections import defaultdict
from datetime import date
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Document, EmissionRecord
from app.models.enums import DocumentType
from app.services.carbon.factors import EmissionFactor, load_factors
from app.services.carbon.fibres import is_complete, parse_composition


class CarbonError(Exception):
    """Emissions cannot be calculated; the message is shown to the user."""


def build_records(doc: Document) -> list[EmissionRecord]:
    """Emission records for the confirmed values of a document."""
    fields = {f.field_name: f for f in doc.fields}

    if doc.doc_type == DocumentType.UTILITY_BILL:
        factor = load_factors().get("lk_grid_electricity")
        kwh = fields["electricity_kwh"].value_numeric
        return [_record(doc, factor, kwh, fields["period_end"].value_text)]

    if doc.doc_type == DocumentType.FABRIC_INVOICE:
        shares = parse_composition(fields["fibre_composition"].value_text)
        if not is_complete(shares):
            raise CarbonError(
                "Fibre composition must add up to 100%, like 60% Recycled Cotton, 40% Polyester."
            )
        weight = fields["net_weight_kg"].value_numeric
        by_fibre: dict[str, Decimal] = defaultdict(Decimal)
        for share in shares:
            factor = load_factors().get(share.key)
            if factor is None or factor.scope != 3:
                raise CarbonError(f"We have no emission factor for {share.name} yet.")
            by_fibre[factor.id] += weight * share.percent / 100
        invoice_date = fields["invoice_date"].value_text
        return [
            _record(doc, load_factors().get(factor_id), kg, invoice_date)
            for factor_id, kg in by_fibre.items()
        ]

    return []


def _record(doc: Document, factor: EmissionFactor, activity: Decimal, day: str) -> EmissionRecord:
    places = Decimal("0.0001")
    return EmissionRecord(
        tenant_id=doc.tenant_id,
        month=date.fromisoformat(day).replace(day=1),
        scope=factor.scope,
        factor_id=factor.id,
        factor_version=load_factors().version,
        factor_value=factor.kg_co2e_per_unit,
        activity_value=activity.quantize(places),
        activity_unit=factor.unit,
        co2e_kg=(activity * factor.kg_co2e_per_unit).quantize(places),
    )


def monthly_emissions(db: Session, tenant_id, months: int = 6) -> list[dict]:
    """Tonnes CO2e per scope for the latest months that have data, oldest first."""
    totals: dict[date, dict[int, Decimal]] = defaultdict(lambda: defaultdict(Decimal))
    for r in db.scalars(select(EmissionRecord).where(EmissionRecord.tenant_id == tenant_id)):
        totals[r.month][r.scope] += r.co2e_kg / 1000
    return [
        {
            "month": month,
            "scope2": round(float(totals[month][2]), 3),
            "scope3": round(float(totals[month][3]), 3),
        }
        for month in sorted(totals)[-months:]
    ]
