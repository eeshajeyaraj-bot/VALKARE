"""Health checks. Each function returns True (working) or False (not working).

Error details are written to the server log but never returned to the browser,
so a public health page cannot leak connection strings or passwords.
"""
import logging

from django.conf import settings
from django.db import connection
from valkey import Valkey

logger = logging.getLogger(__name__)

OK = "ok"
UNAVAILABLE = "unavailable"


def check_database() -> bool:
    """Can Django connect to PostgreSQL and run a trivial query?"""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
        return True
    except Exception:
        logger.exception("Database health check failed")
        return False


def check_valkey() -> bool:
    """Does Valkey answer a PING?"""
    client = None
    try:
        client = Valkey.from_url(
            settings.VALKEY_URL, socket_connect_timeout=2, socket_timeout=2
        )
        return bool(client.ping())
    except Exception:
        logger.exception("Valkey health check failed")
        return False
    finally:
        if client is not None:
            client.close()


def check_celery_broker() -> bool:
    """Can Celery reach its message broker (Valkey by default)?"""
    from config.celery import app as celery_app

    try:
        with celery_app.connection_for_write() as conn:
            conn.ensure_connection(max_retries=1, timeout=3)
        return True
    except Exception:
        logger.exception("Celery broker health check failed")
        return False


def _label(is_ok: bool) -> str:
    return OK if is_ok else UNAVAILABLE


def run_readiness_checks() -> dict[str, str]:
    """Run every dependency check and return {'name': 'ok' | 'unavailable'}."""
    return {
        "database": _label(check_database()),
        "valkey": _label(check_valkey()),
        "celery_broker": _label(check_celery_broker()),
    }
