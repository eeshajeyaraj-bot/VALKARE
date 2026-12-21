from celery import shared_task


@shared_task
def ping() -> str:
    """Tiny task used only to prove that Celery workers are wired up."""
    return "pong"
