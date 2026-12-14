"""Run the API without Docker: SQLite file, background tasks inside the API process.

Usage (inside api/):  python -m app.local [--reset] [--reload] [--port 8000]
"""

import argparse
import os
import secrets
import shutil
from pathlib import Path

LOCAL_DIR = Path(__file__).resolve().parents[1] / "storage" / "local"


def configure_environment() -> None:
    """Must run before any other app module is imported, because settings load on import."""
    LOCAL_DIR.mkdir(parents=True, exist_ok=True)
    os.environ.update(
        APP_ENV="development",
        DATABASE_URL=f"sqlite:///{(LOCAL_DIR / 'vestiq.sqlite3').as_posix()}",
        UPLOAD_DIR=str(LOCAL_DIR / "uploads"),
        TASKS_INLINE="true",
        JWT_SECRET=_local_secret(),
    )


def _local_secret() -> str:
    """A strong random signing key, so a shared demo link cannot be used to forge logins."""
    path = LOCAL_DIR / "jwt_secret"
    if not path.exists():
        path.write_text(secrets.token_urlsafe(48), encoding="utf-8")
    return path.read_text(encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the Vestiq API without Docker.")
    parser.add_argument("--reset", action="store_true", help="delete local data first")
    parser.add_argument("--reload", action="store_true", help="restart when code changes")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()

    if args.reset and LOCAL_DIR.exists():
        shutil.rmtree(LOCAL_DIR)
    configure_environment()

    import uvicorn

    import app.models  # noqa: F401  (registers all models on Base.metadata)
    from app.db.base import Base
    from app.db.session import engine
    from app.seed import main as seed

    # Alembic migrations are Postgres-specific, so create the tables from the models.
    Base.metadata.create_all(engine)
    seed()
    engine.dispose()

    uvicorn.run(
        "app.main:app",
        host="127.0.0.1",
        port=args.port,
        reload=args.reload,
        reload_dirs=["app"] if args.reload else None,
    )


if __name__ == "__main__":
    main()
