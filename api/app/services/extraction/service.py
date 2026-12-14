import logging
from dataclasses import dataclass
from pathlib import Path

from app.core.config import settings
from app.models.enums import DocumentType
from app.services.extraction.fields import FieldValue, parse_value, specs_for
from app.services.extraction.llm import SUPPORTED_TYPES, LLMError, extract_with_llm
from app.services.extraction.offline import extract_offline

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ExtractionResult:
    fields: list[FieldValue]
    method: str | None = None  # "ai" or "offline"
    error: str | None = None


def extract(path: Path, content_type: str, doc_type: DocumentType) -> ExtractionResult:
    """Read a document with the AI model if configured, else with the offline PDF reader.

    Always returns one entry per known field, so a reviewer can type in whatever is missing.
    """
    specs = specs_for(doc_type)
    if not specs:
        return ExtractionResult(fields=[])

    raw: dict[str, tuple[str, float]] = {}
    method = None
    if settings.llm_api_key and content_type in SUPPORTED_TYPES:
        try:
            raw, method = extract_with_llm(path, content_type, specs), "ai"
        except LLMError as exc:
            logger.warning("AI extraction failed, using the offline reader: %s", exc)
    if not raw and content_type == "application/pdf":
        raw, method = extract_offline(path, doc_type), "offline"

    fields = []
    for spec in specs:
        value, confidence = raw.get(spec.name, ("", 0.0))
        try:
            text, number = parse_value(spec, value)
        except ValueError:
            text, number = None, None
        fields.append(FieldValue(spec.name, text, confidence if text else 0.0, number))

    if not any(f.text for f in fields):
        return ExtractionResult(
            fields=fields,
            error="We could not read this file. Type the values in from the document.",
        )
    return ExtractionResult(fields=fields, method=method)
