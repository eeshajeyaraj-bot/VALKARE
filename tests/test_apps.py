import importlib

import pytest
from django.apps import apps

MODULES = [
    "accounts", "patients", "appointments", "medical_records", "caching",
    "prediction", "monitoring", "notifications", "audit", "voice_assistant",
]


@pytest.mark.parametrize("name", MODULES)
def test_module_is_installed(name):
    assert apps.is_installed(f"apps.{name}")


@pytest.mark.parametrize("name", [m for m in MODULES if m != "monitoring"])
def test_module_has_a_services_module(name):
    assert importlib.import_module(f"apps.{name}.services")
