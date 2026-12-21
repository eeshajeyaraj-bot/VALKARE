from channels.routing import ProtocolTypeRouter

from apps.monitoring.tasks import ping
from config.asgi import application
from config.celery import app


def test_celery_app_reads_django_settings():
    assert app.main == "valkare"
    assert app.conf.task_serializer == "json"
    assert app.conf.beat_schedule == {}  # Celery Beat is ready; schedule is empty for now


def test_celery_task_runs(settings):
    # testing settings run tasks immediately (no worker needed)
    assert ping.delay().get() == "pong"


def test_asgi_routes_http_and_websocket():
    assert isinstance(application, ProtocolTypeRouter)
    assert set(application.application_mapping) == {"http", "websocket"}


def test_channel_layer_is_configured():
    from channels.layers import get_channel_layer

    assert get_channel_layer() is not None
