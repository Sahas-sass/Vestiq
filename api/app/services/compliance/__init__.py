"""Gap engine: runs the rules in /rules and scores how ready a factory is for its buyer."""

from app.services.compliance.engine import Readiness, evaluate

__all__ = ["Readiness", "evaluate"]
