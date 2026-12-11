import enum


class SupplierTier(str, enum.Enum):
    TIER_1 = "tier_1"  # cut & sew
    TIER_2 = "tier_2"  # fabric mills
    TIER_3 = "tier_3"  # yarn, dye houses, raw material


class UserRole(str, enum.Enum):
    OWNER = "owner"
    MANAGER = "manager"
    SUPPLIER = "supplier"
    BUYER_VIEWER = "buyer_viewer"


class DocumentType(str, enum.Enum):
    UTILITY_BILL = "utility_bill"
    FUEL_RECEIPT = "fuel_receipt"
    FABRIC_INVOICE = "fabric_invoice"
    CERTIFICATE = "certificate"
    WATER_REPORT = "water_report"
    SPREADSHEET = "spreadsheet"
    OTHER = "other"


class DocumentStatus(str, enum.Enum):
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    NEEDS_REVIEW = "needs_review"
    VERIFIED = "verified"
    FAILED = "failed"
