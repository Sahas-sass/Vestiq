"""Generate the mock PDFs: three for the live demo, plus earlier months for the demo history.

Usage (repo root):  api/.venv/Scripts/python scripts/generate_sample_documents.py

Output is deterministic, so the SHA-256 of each file stays the same between runs.
All companies, account numbers, rates and certificates here are invented.
"""

from datetime import date, timedelta
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

OUT_DIR = Path(__file__).resolve().parents[1] / "samples" / "documents"
WIDTH = A4[0] - 36 * mm
NOTICE = "SPECIMEN - fictional data for the Vestiq demo. Not a genuine document."

FACTORY = "Demo Factory"
FACTORY_ADDRESS = "Colombo, Sri Lanka"
MILL = "Serendib Loop Textiles (Pvt) Ltd"
MILL_ADDRESS = "Lot 14, Industrial Zone, Biyagama, Sri Lanka"
CERT_NO = "SPECIMEN-GRS-2026-0417"

BODY = ParagraphStyle("body", fontName="Helvetica", fontSize=9, leading=12.5)
RIGHT = ParagraphStyle("right", parent=BODY, alignment=TA_RIGHT)
SMALL = ParagraphStyle(
    "small", parent=BODY, fontSize=7.5, leading=10, textColor=colors.HexColor("#555555")
)
CENTER = ParagraphStyle("center", parent=BODY, alignment=TA_CENTER, fontSize=10, leading=14)


def heading(text: str, color: str) -> Paragraph:
    style = ParagraphStyle(
        "h", fontName="Helvetica-Bold", fontSize=10, leading=14, spaceBefore=10, spaceAfter=4,
        textColor=colors.HexColor(color),
    )
    return Paragraph(text, style)


def title(text: str, color: str, size: int = 17, align: int = 0) -> Paragraph:
    style = ParagraphStyle(
        "t", fontName="Helvetica-Bold", fontSize=size, leading=size + 5, alignment=align,
        textColor=colors.HexColor(color),
    )
    return Paragraph(text, style)


def key_values(rows: list[tuple[str, str]]) -> Table:
    data = [[Paragraph(f"<b>{k}</b>", BODY), Paragraph(v, BODY)] for k, v in rows]
    table = Table(data, colWidths=[WIDTH * 0.36, WIDTH * 0.64])
    table.setStyle(
        TableStyle([
            ("LINEBELOW", (0, 0), (-1, -1), 0.4, colors.HexColor("#DDDDDD")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("TOPPADDING", (0, 0), (-1, -1), 3),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ])
    )
    return table


def grid(rows: list[list[str]], widths: list[float], color: str, total_row: bool = False) -> Table:
    table = Table(rows, colWidths=[WIDTH * w for w in widths])
    style = [
        ("FONT", (0, 0), (-1, -1), "Helvetica", 8.5),
        ("FONT", (0, 0), (-1, 0), "Helvetica-Bold", 8.5),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(color)),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CCCCCC")),
        ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]
    if total_row:
        style.append(("FONT", (0, -1), (-1, -1), "Helvetica-Bold", 8.5))
    table.setStyle(TableStyle(style))
    return table


def side_by_side(left: Paragraph, right: Paragraph) -> Table:
    table = Table([[left, right]], colWidths=[WIDTH * 0.58, WIDTH * 0.42])
    table.setStyle(
        TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ])
    )
    return table


def draw_notice(canvas, _doc) -> None:
    canvas.setFont("Helvetica-Oblique", 7.5)
    canvas.setFillColor(colors.HexColor("#999999"))
    canvas.drawCentredString(A4[0] / 2, 10 * mm, NOTICE)


def build(filename: str, doc_title: str, story: list) -> None:
    path = OUT_DIR / filename
    doc = SimpleDocTemplate(
        str(path), pagesize=A4, title=doc_title, author="Vestiq demo", invariant=1,
        leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=20 * mm,
    )
    doc.build(story, onFirstPage=draw_notice, onLaterPages=draw_notice)
    print(f"{path.relative_to(OUT_DIR.parents[1])}  {path.stat().st_size} bytes")


def electricity_bill(
    filename: str,
    month: date,
    number: str,
    readings: list[tuple[int, int]],  # previous and current for day, peak and off-peak
) -> None:
    color = "#7A1F2B"
    names = ["Day (05:30-18:30)", "Peak (18:30-22:30)", "Off-peak (22:30-05:30)"]
    rates = [20.50, 31.00, 15.00]  # illustrative LKR per kWh
    blocks = [(n, *r, rate) for n, r, rate in zip(names, readings, rates, strict=True)]
    month_end = (month + timedelta(days=31)).replace(day=1) - timedelta(days=1)
    rows = [["Time block", "Previous", "Current", "Units (kWh)", "Rate (LKR)", "Amount (LKR)"]]
    units = energy = 0
    for label, prev, curr, rate in blocks:
        used = curr - prev
        units += used
        energy += used * rate
        rows.append(
            [label, f"{prev:,}", f"{curr:,}", f"{used:,}", f"{rate:.2f}", f"{used * rate:,.2f}"]
        )
    rows.append(["Total", "", "", f"{units:,}", "", f"{energy:,.2f}"])
    demand, fixed = 165 * 1_500, 5_000
    total = energy + demand + fixed

    build(filename, f"Electricity bill - {month:%B %Y}", [
        side_by_side(
            title("Ceylon Electricity Board", color),
            Paragraph("<b>ELECTRICITY BILL</b><br/>Bulk supply - Industrial (I-2)", RIGHT),
        ),
        heading("Customer", color),
        key_values([
            ("Customer name", FACTORY),
            ("Service address", FACTORY_ADDRESS),
            ("Account number", "0401928374"),
            ("Meter number", "IND-558210"),
        ]),
        heading("Billing details", color),
        key_values([
            ("Invoice number", number),
            ("Billing period", f"{month} to {month_end}"),
            ("Bill date", str(month_end + timedelta(days=3))),
            ("Due date", str(month_end + timedelta(days=24))),
        ]),
        heading("Energy consumption", color),
        grid(rows, [0.26, 0.13, 0.13, 0.15, 0.14, 0.19], color, total_row=True),
        heading("Summary", color),
        key_values([
            ("Total consumption", f"{units:,} kWh"),
            ("Maximum demand", "165 kVA"),
            ("Energy charge", f"LKR {energy:,.2f}"),
            ("Demand charge", f"LKR {demand:,.2f}"),
            ("Fixed charge", f"LKR {fixed:,.2f}"),
            ("Total amount due", f"<b>LKR {total:,.2f}</b>"),
        ]),
        Spacer(1, 8),
        Paragraph("Rates shown are illustrative and do not represent a published tariff.", SMALL),
    ])


def fabric_invoice(
    filename: str,
    number: str,
    day: str,
    mill: tuple[str, str],  # name and address
    order: str,
    lines: list[tuple[str, int, float]],  # description, kg, USD per kg
    composition: str,
    certificate: str | None = None,
) -> None:
    color = "#1F4E5F"
    rows = [["Description", "HS code", "Net weight (kg)", "USD / kg", "Amount (USD)"]]
    weight = amount = 0
    for label, kg, price in lines:
        weight += kg
        amount += kg * price
        rows.append([label, "6006.22", f"{kg:,}", f"{price:.2f}", f"{kg * price:,.2f}"])
    rows.append(["Total", "", f"{weight:,}", "", f"{amount:,.2f}"])

    claim = []
    if certificate:
        claim = [
            ("Recycled content claim", "Global Recycled Standard (GRS)"),
            ("Supplier GRS certificate no.", certificate),
        ]

    build(filename, f"Commercial invoice {number}", [
        side_by_side(
            title(mill[0], color, size=14),
            Paragraph(f"<b>COMMERCIAL INVOICE</b><br/>{number}", RIGHT),
        ),
        Paragraph(mill[1], SMALL),
        heading("Invoice details", color),
        key_values([
            ("Invoice number", number),
            ("Invoice date", day),
            ("Supplier (mill)", mill[0]),
            ("Buyer", f"{FACTORY}, {FACTORY_ADDRESS}"),
            ("Purchase order", order),
            ("Delivery terms", "Delivered to factory, 30 days net"),
        ]),
        heading("Goods", color),
        grid(rows, [0.40, 0.12, 0.17, 0.13, 0.18], color, total_row=True),
        heading("Material declaration", color),
        key_values([
            ("Fibre composition", composition),
            ("Total net weight", f"{weight:,} kg"),
            ("Country of origin", "Sri Lanka"),
            *claim,
            ("Total invoice value", f"<b>USD {amount:,.2f}</b>"),
        ]),
        Spacer(1, 8),
        Paragraph(
            "Certificate copy is supplied separately by the mill on request."
            if certificate
            else "Conventional fabric. No recycled content is claimed.",
            SMALL,
        ),
    ])


def grs_certificate() -> None:
    color = "#1E6B45"
    build("grs_certificate_SPECIMEN-2026-0417.pdf", "Scope certificate (specimen)", [
        Spacer(1, 8),
        title("SCOPE CERTIFICATE", color, size=22, align=TA_CENTER),
        Paragraph("Global Recycled Standard (GRS) - Version 4.0", CENTER),
        Spacer(1, 10),
        Paragraph("Example Certification Body (fictional) declares that", CENTER),
        Spacer(1, 4),
        title(MILL, color, size=15, align=TA_CENTER),
        Paragraph(MILL_ADDRESS, CENTER),
        Spacer(1, 4),
        Paragraph("has been assessed against the standard for the scope stated below.", CENTER),
        heading("Certificate details", color),
        key_values([
            ("Certificate number", CERT_NO),
            ("Certificate holder", MILL),
            ("Standard", "Global Recycled Standard (GRS) 4.0"),
            ("Certification body", "Example Certification Body (fictional)"),
            ("Issue date", "2026-03-01"),
            ("Valid until", "2027-02-28"),
        ]),
        heading("Certified scope", color),
        key_values([
            ("Product categories", "Dyed fabrics, Greige fabrics"),
            ("Processes", "Knitting, Dyeing, Finishing"),
            ("Certified materials", "Recycled Cotton, Recycled Polyester"),
            ("Country", "Sri Lanka"),
        ]),
        Spacer(1, 12),
        Paragraph(
            "This scope certificate does not by itself prove that a delivered shipment is "
            "certified. Shipments are covered by transaction certificates.",
            SMALL,
        ),
    ])


if __name__ == "__main__":
    (OUT_DIR / "history").mkdir(parents=True, exist_ok=True)

    # Uploaded live during the demo
    electricity_bill(
        "ceb_electricity_bill_2026-11.pdf", date(2026, 11, 1), "CEB-2026-11-048213",
        [(812_450, 839_850), (226_310, 233_660), (401_275, 414_775)],
    )
    fabric_invoice(
        "recycled_fabric_invoice_SLT-2026-1187.pdf", "SLT-2026-1187", "2026-11-18",
        (MILL, MILL_ADDRESS), "PO-DF-20451",
        [("Single jersey 180 gsm, dyed - Navy", 1_500, 5.85),
         ("Single jersey 180 gsm, dyed - White", 900, 5.60)],
        "60% Recycled Cotton, 40% Recycled Polyester", CERT_NO,
    )
    grs_certificate()

    # Already verified when the demo starts (loaded by api/app/seed.py)
    history = [
        (date(2026, 8, 1), "039874", (30_300, 8_100, 15_000), "EKM-26-0802", "2026-08-12", 2_550),
        (date(2026, 9, 1), "042655", (29_400, 7_900, 14_600), "EKM-26-0915", "2026-09-10", 2_480),
        (date(2026, 10, 1), "045431", (28_700, 7_700, 14_200), "EKM-26-1031", "2026-10-14", 2_420),
    ]
    meter = [812_450, 226_310, 401_275]  # November's opening readings, minus the units since
    meter = [m - sum(h[2][i] for h in history) for i, m in enumerate(meter)]
    for number, (month, bill_no, units, invoice_no, day, kg) in enumerate(history):
        readings = [(m, m + u) for m, u in zip(meter, units, strict=True)]
        meter = [current for _, current in readings]
        electricity_bill(
            f"history/ceb_electricity_bill_{month:%Y-%m}.pdf", month,
            f"CEB-{month:%Y-%m}-{bill_no}", readings,
        )
        fabric_invoice(
            f"history/fabric_invoice_{invoice_no}.pdf", invoice_no, day,
            ("Example Knit Mills (Pvt) Ltd", "Unit 3, Industrial Estate, Horana, Sri Lanka"),
            f"PO-DF-{20310 + number * 47}", [("Single jersey 180 gsm, dyed", kg, 5.20)],
            "60% Cotton, 40% Polyester",
        )
