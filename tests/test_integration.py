"""Tests against REAL Valkey. Skipped automatically when none is running."""
import pytest
from django.conf import settings
from valkey import Valkey

from apps.monitoring import services

pytestmark = pytest.mark.integration


def _valkey_is_running() -> bool:
    try:
        client = Valkey.from_url(settings.VALKEY_URL, socket_connect_timeout=1)
        return bool(client.ping())
    except Exception:
        return False


requires_valkey = pytest.mark.skipif(
    not _valkey_is_running(), reason="Valkey is not running"
)


@requires_valkey
def test_real_valkey_check_passes():
    assert services.check_valkey() is True


@requires_valkey
def test_real_celery_broker_check_passes(settings):
    settings.CELERY_BROKER_URL = settings.VALKEY_URL
    from config.celery import app

    app.conf.broker_url = settings.VALKEY_URL
    assert services.check_celery_broker() is True


def test_valkey_check_fails_cleanly_when_nothing_is_listening(settings):
    settings.VALKEY_URL = "redis://127.0.0.1:1/0"  # nothing listens on port 1
    assert services.check_valkey() is False
