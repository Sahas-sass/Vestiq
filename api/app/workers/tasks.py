from app.workers.celery_app import celery_app


@celery_app.task(name="vestiq.ping")
def ping() -> str:
    """Smoke-test task to confirm the worker is wired up."""
    return "pong"
