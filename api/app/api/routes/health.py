from fastapi import APIRouter
from redis import Redis
from sqlalchemy import text

from app.core.config import settings
from app.db.session import engine

router = APIRouter(tags=["health"])


def _check_db() -> str:
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return "ok"
    except Exception:
        return "unavailable"


def _check_redis() -> str:
    try:
        Redis.from_url(settings.redis_url, socket_connect_timeout=2).ping()
        return "ok"
    except Exception:
        return "unavailable"


@router.get("/health")
def health() -> dict:
    checks = {"database": _check_db()}
    if not settings.tasks_inline:  # Redis is not used in inline mode
        checks["redis"] = _check_redis()
    status = "ok" if all(v == "ok" for v in checks.values()) else "degraded"
    return {"status": status, "service": settings.app_name, "checks": checks}
