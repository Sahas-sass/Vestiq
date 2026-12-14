"""The checks that rules in /rules refer to by name.

Each takes the factory's facts and the rule's params, and returns (passed, detail).
"""

from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import date, timedelta

from app.services.carbon.fibres import is_complete, parse_composition

Values = dict[str, str | None]


@dataclass(frozen=True)
class Facts:
    """Confirmed values of the factory's verified documents, oldest first."""

    today: date
    ledger_valid: bool
    bills: list[Values] = field(default_factory=list)
    invoices: list[Values] = field(default_factory=list)
    certificates: list[Values] = field(default_factory=list)
    water_reports: int = 0


def _recent(values: list[Values], key: str, today: date, max_age_days: int) -> str | None:
    """Newest date in `key`, if it is recent enough."""
    newest = max((v[key] for v in values), default=None)
    oldest_allowed = (today - timedelta(days=max_age_days)).isoformat()
    return newest if newest and newest >= oldest_allowed else None


def recent_electricity_bill(facts: Facts, max_age_days: int):
    newest = _recent(facts.bills, "period_end", facts.today, max_age_days)
    if newest is None:
        return False, "No recent bill verified."
    return True, f"Bill covers up to {newest}."


def recent_fabric_invoice(facts: Facts, max_age_days: int):
    newest = _recent(facts.invoices, "invoice_date", facts.today, max_age_days)
    if newest is None:
        return False, "No recent fabric invoice verified."
    return True, f"Latest invoice is from {newest}."


def find_certificate(
    invoice: Values, certificates: list[Values], today: date, standards: list[str]
) -> tuple[Values | None, str]:
    """The certificate backing an invoice's recycled fibres, or None and the reason."""
    wanted = {s.key for s in parse_composition(invoice["fibre_composition"]) if s.recycled}
    reason = "no matching certificate is verified"
    for cert in certificates:
        if not _same(cert["certificate_number"], invoice["certificate_number"]):
            continue
        covered = {
            s.key
            for material in (cert["certified_materials"] or "").split(",")
            for s in parse_composition(f"100% {material.strip()}")
        }
        if not _same(cert["certificate_holder"], invoice["supplier_name"]):
            reason = "the certificate belongs to another company"
        elif not any(s.lower() in (cert["standard"] or "").lower() for s in standards):
            reason = "the certificate is not for a recycled standard"
        elif not cert["issue_date"] <= invoice["invoice_date"] <= cert["valid_until"]:
            reason = "the certificate was not valid on the invoice date"
        elif cert["valid_until"] < today.isoformat():
            reason = f"the certificate expired on {cert['valid_until']}"
        elif not wanted <= covered:
            reason = "the certificate does not cover every recycled fibre"
        else:
            return cert, ""
    return None, reason


def recycled_claims_certified(facts: Facts, standards: list[str]):
    if not facts.invoices:
        return False, "No fabric invoice verified."
    claims = [
        i
        for i in facts.invoices
        if any(s.recycled for s in parse_composition(i["fibre_composition"]))
    ]
    if not claims:
        return True, "No recycled fabric claimed so far."
    for invoice in claims:
        cert, reason = find_certificate(invoice, facts.certificates, facts.today, standards)
        if cert is None:
            number = invoice["invoice_number"]
            return False, f"Invoice {number} claims recycled fibre, but {reason}."
    return True, "Every recycled claim has a valid certificate."


def fibre_composition_complete(facts: Facts):
    if not facts.invoices:
        return False, "No fabric invoice verified."
    for invoice in facts.invoices:
        if not is_complete(parse_composition(invoice["fibre_composition"])):
            return False, f"Invoice {invoice['invoice_number']} is incomplete."
    return True, "Stated on every fabric invoice."


def country_of_origin_stated(facts: Facts):
    if not facts.invoices:
        return False, "No fabric invoice verified."
    for invoice in facts.invoices:
        if not invoice["country_of_origin"]:
            return False, f"Missing on invoice {invoice['invoice_number']}."
    return True, "Stated on every fabric invoice."


def audit_trail_intact(facts: Facts):
    if facts.ledger_valid:
        return True, "Every verified record matches its fingerprint."
    return False, "A verified record was changed."


def months_of_electricity(facts: Facts, months: int):
    count = len({b["period_end"][:7] for b in facts.bills})
    return count >= months, f"{count} {'month' if count == 1 else 'months'} verified."


def wastewater_report_on_file(facts: Facts):
    return facts.water_reports > 0, "On file." if facts.water_reports else "Not uploaded yet."


def _same(a: str | None, b: str | None) -> bool:
    return bool(a and b) and a.strip().casefold() == b.strip().casefold()


CHECKS: dict[str, Callable[..., tuple[bool, str]]] = {
    f.__name__: f
    for f in (
        recent_electricity_bill,
        recent_fabric_invoice,
        recycled_claims_certified,
        fibre_composition_complete,
        country_of_origin_stated,
        audit_trail_intact,
        months_of_electricity,
        wastewater_report_on_file,
    )
}
