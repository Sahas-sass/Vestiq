import io
from urllib.parse import quote

import segno

from app.models import ProductPassport


def to_jsonld(passport: ProductPassport) -> dict:
    """schema.org Product with Vestiq terms for what schema.org has no words for."""
    d = passport.data
    product, emissions, cert = d["product"], d["emissions"], d["certificate"]
    result = {
        "@context": ["https://schema.org", {"dpp": "urn:vestiq:dpp:"}],
        "@type": "Product",
        "@id": f"urn:uuid:{passport.id}",
        "name": product["name"],
        "sku": product["sku"],
        "dpp:batchNumber": product["batch"],
        "dpp:batchQuantity": product["quantity"],
        "dpp:issuedAt": d["issued_at"],
        "manufacturer": {
            "@type": "Organization",
            "name": d["factory"]["name"],
            "address": {
                "@type": "PostalAddress",
                "addressLocality": d["factory"]["city"],
                "addressCountry": d["factory"]["country"],
            },
        },
        "material": [f"{m['percent']:g}% {m['name']}" for m in d["materials"]],
        "dpp:fabricOrigin": d["fabric_origin"],
        "dpp:carbonFootprint": {
            "dpp:scope2KgCO2e": emissions["scope2_kg"],
            "dpp:scope3KgCO2e": emissions["scope3_kg"],
            "dpp:perItemKgCO2e": emissions["per_item_kg"],
            "dpp:reportingMonth": emissions["month"],
            "dpp:coverage": emissions["coverage"],
            "dpp:factors": emissions["factors"],
        },
        "dpp:evidence": d["evidence"],
        "dpp:recordHash": passport.data_hash,
    }
    if product["gtin"]:
        result["gtin14"] = product["gtin"]
    if cert:
        result["hasCertification"] = {
            "@type": "Certification",
            "name": cert["standard"],
            "certificationIdentification": cert["number"],
            "expires": cert["valid_until"],
            "dpp:holder": cert["holder"],
        }
    return result


def passport_path(passport: ProductPassport) -> str:
    """GS1 Digital Link path (AI 01 = GTIN, AI 10 = batch) when the product has a GTIN."""
    if passport.gtin:
        return f"/01/{passport.gtin}/10/{quote(passport.batch_number, safe='')}"
    return f"/passports/{passport.id}"


def qr_image(url: str, kind: str) -> bytes:
    out = io.BytesIO()
    segno.make(url, error="m", micro=False).save(out, kind=kind, scale=10, border=4)
    return out.getvalue()
