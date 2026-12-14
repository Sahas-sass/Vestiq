"""Reads structured fields out of uploaded documents."""

from app.services.extraction.service import ExtractionResult, extract

__all__ = ["ExtractionResult", "extract"]
