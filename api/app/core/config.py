from functools import lru_cache
from pathlib import Path
from urllib.parse import urlparse

from pydantic_settings import BaseSettings, SettingsConfigDict

# Repo root holds the shared .env (api/app/core/config.py -> parents[3])
ROOT_DIR = Path(__file__).resolve().parents[3]
_LOCAL_HOSTS = {"localhost", "127.0.0.1", "0.0.0.0", "::1"}


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(ROOT_DIR / ".env", ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Vestiq API"
    app_env: str = "development"
    api_prefix: str = "/api/v1"

    database_url: str = "postgresql+psycopg://vestiq:vestiq@localhost:5433/vestiq"
    redis_url: str = "redis://localhost:6379/0"
    # Run background tasks inside the API process instead of Celery + Redis (see app/local.py)
    tasks_inline: bool = False

    jwt_secret: str = "change-me"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 12  # one working shift
    cors_origins: str = "http://localhost:3000"
    # Address printed into passport QR codes. Empty = the address the page was opened on.
    public_web_url: str = ""
    upload_dir: str = "./storage/uploads"
    max_upload_bytes: int = 20 * 1024 * 1024

    demo_password: str = "demo1234"  # for the login created by app/seed.py

    # Google Gemini key. Without it, only PDFs with a text layer are read automatically.
    llm_api_key: str = ""
    llm_model: str = "gemini-3.5-flash-lite"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip().rstrip("/") for o in self.cors_origins.split(",") if o.strip()]

    def validate_production_settings(self) -> None:
        """Fail fast at startup if security-critical settings are unsafe in production."""
        if self.app_env != "production":
            return

        if self.jwt_secret.startswith("change-me") or len(self.jwt_secret) < 32:
            raise RuntimeError("Set JWT_SECRET to a random 32+ character value in production.")

        origins = self.cors_origin_list
        if not origins:
            raise RuntimeError(
                "Set CORS_ORIGINS to one or more explicit https:// origins in production."
            )
        for origin in origins:
            parsed = urlparse(origin)
            if (
                origin == "*"
                or parsed.scheme != "https"
                or not parsed.netloc
                or parsed.path != ""
                or parsed.hostname in _LOCAL_HOSTS
            ):
                raise RuntimeError(
                    f"Invalid production CORS origin '{origin}'. "
                    "Use explicit https:// origins without wildcards or localhost."
                )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
