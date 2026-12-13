from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.core.config import settings


def create_app() -> FastAPI:
    if settings.app_env == "production" and (
        settings.jwt_secret.startswith("change-me") or len(settings.jwt_secret) < 32
    ):
        raise RuntimeError("Set JWT_SECRET to a random 32+ character value in production.")
    app = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        description="ESG & carbon compliance engine with Digital Product Passport generation.",
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(api_router, prefix=settings.api_prefix)
    return app


app = create_app()
