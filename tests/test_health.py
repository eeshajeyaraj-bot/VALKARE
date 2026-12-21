from unittest.mock import patch

import pytest
from django.test import Client

SERVICES = "apps.monitoring.services"


def test_live_reports_ok_without_touching_dependencies():
    response = Client().get("/health/live/")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "valkare"}


@pytest.mark.django_db
def test_database_check_passes_with_a_working_database():
    response = Client().get("/health/database/")
    assert response.status_code == 200
    assert response.json()["checks"] == {"database": "ok"}


def test_database_check_returns_503_when_database_is_down():
    with patch(f"{SERVICES}.connection.cursor", side_effect=RuntimeError("secret-host")):
        response = Client().get("/health/database/")
    assert response.status_code == 503
    assert response.json()["checks"] == {"database": "unavailable"}
    assert "secret-host" not in response.content.decode()  # no leaked details


def test_valkey_check_passes_when_ping_succeeds():
    with patch(f"{SERVICES}.Valkey.from_url") as from_url:
        from_url.return_value.ping.return_value = True
        response = Client().get("/health/valkey/")
    assert response.status_code == 200
    assert response.json()["checks"] == {"valkey": "ok"}


def test_valkey_check_returns_503_when_valkey_is_down():
    with patch(f"{SERVICES}.Valkey.from_url", side_effect=ConnectionError("secret-pw")):
        response = Client().get("/health/valkey/")
    assert response.status_code == 503
    assert response.json()["checks"] == {"valkey": "unavailable"}
    assert "secret-pw" not in response.content.decode()


@pytest.mark.django_db
def test_ready_is_200_when_everything_is_available():
    with patch(f"{SERVICES}.check_valkey", return_value=True), patch(
        f"{SERVICES}.check_celery_broker", return_value=True
    ):
        response = Client().get("/health/ready/")
    assert response.status_code == 200
    assert response.json() == {
        "status": "ready",
        "checks": {"database": "ok", "valkey": "ok", "celery_broker": "ok"},
    }


@pytest.mark.django_db
def test_ready_is_503_when_the_celery_broker_is_down():
    with patch(f"{SERVICES}.check_valkey", return_value=True), patch(
        f"{SERVICES}.check_celery_broker", return_value=False
    ):
        response = Client().get("/health/ready/")
    assert response.status_code == 503
    body = response.json()
    assert body["status"] == "degraded"
    assert body["checks"]["celery_broker"] == "unavailable"


def test_health_endpoints_only_allow_get():
    assert Client().post("/health/live/").status_code == 405
