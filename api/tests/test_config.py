import pytest

from app.core.config import Settings, settings
from app.main import create_app

STRONG_SECRET = "s" * 48


@pytest.mark.parametrize(
    "jwt_secret",
    [
        "",
        "change-me",
        "change-me-even-when-longer-than-thirty-two-chars",
        "too-short-secret",
    ],
)
def test_production_rejects_weak_jwt_secret(jwt_secret):
    cfg = Settings(
        _env_file=None,
        app_env="production",
        jwt_secret=jwt_secret,
        cors_origins="https://app.vestiq.lk",
    )
    with pytest.raises(RuntimeError, match="JWT_SECRET"):
        cfg.validate_production_settings()


@pytest.mark.parametrize(
    "cors_origins",
    [
        "",
        "   ",
        "*",
        "http://app.vestiq.lk",
        "https://localhost:3000",
        "https://127.0.0.1:3000",
        "https://app.vestiq.lk/subpath",
        "https://app.vestiq.lk,http://insecure.vestiq.lk",
    ],
)
def test_production_rejects_unsafe_cors_origins(cors_origins):
    cfg = Settings(
        _env_file=None,
        app_env="production",
        jwt_secret=STRONG_SECRET,
        cors_origins=cors_origins,
    )
    with pytest.raises(RuntimeError, match="CORS"):
        cfg.validate_production_settings()


def test_production_accepts_strong_secret_and_https_origins(monkeypatch):
    cfg = Settings(
        _env_file=None,
        app_env="production",
        jwt_secret=STRONG_SECRET,
        cors_origins="https://app.vestiq.lk/, https://passport.vestiq.lk",
    )
    cfg.validate_production_settings()
    assert cfg.cors_origin_list == ["https://app.vestiq.lk", "https://passport.vestiq.lk"]

    monkeypatch.setattr(settings, "app_env", "production")
    monkeypatch.setattr(settings, "jwt_secret", STRONG_SECRET)
    monkeypatch.setattr(settings, "cors_origins", "https://app.vestiq.lk")
    assert create_app().title == settings.app_name


def test_development_allows_local_defaults():
    cfg = Settings(
        _env_file=None,
        app_env="development",
        jwt_secret="change-me",
        cors_origins="http://localhost:3000",
    )
    cfg.validate_production_settings()
