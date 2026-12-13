"""Create a demo factory and login for local development.

Usage (inside api/):  python -m app.seed
"""

from sqlalchemy import select

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models import Tenant, User
from app.models.enums import UserRole

DEMO_TENANT = "Demo Factory"
DEMO_EMAIL = "manager@demo.vestiq.lk"
DEMO_PASSWORD = "demo1234"


def main() -> None:
    with SessionLocal() as db:
        tenant = db.scalar(select(Tenant).where(Tenant.name == DEMO_TENANT))
        if tenant is None:
            tenant = Tenant(name=DEMO_TENANT, city="Colombo")
            db.add(tenant)

        user = db.scalar(select(User).where(User.email == DEMO_EMAIL))
        if user is None:
            db.add(
                User(
                    tenant=tenant,
                    email=DEMO_EMAIL,
                    full_name="Demo Manager",
                    hashed_password=hash_password(DEMO_PASSWORD),
                    role=UserRole.OWNER,
                )
            )
        db.commit()
    print(f"Demo login: {DEMO_EMAIL} / {DEMO_PASSWORD}")


if __name__ == "__main__":
    main()
