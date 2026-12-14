from fastapi import APIRouter

from app.api.routes import auth, documents, health, insights, ledger, passports

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(documents.router)
api_router.include_router(ledger.router)
api_router.include_router(insights.router)
api_router.include_router(passports.router)
api_router.include_router(passports.public_router)
