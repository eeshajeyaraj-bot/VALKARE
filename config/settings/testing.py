"""Automated tests. Fast and self-contained.

Uses in-memory SQLite unless DATABASE_URL is set (CI sets it to run the same
tests against real PostgreSQL). Never needs Valkey: tests that touch Valkey
either mock it or are marked 'integration'.
"""
from config.env import build_database_config

from .base import *  # noqa: F403

SECRET_KEY = "test-only-secret-key"
DEBUG = False
DATABASES = {"default": build_database_config(required=False)}
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]  # fast, tests only
CELERY_TASK_ALWAYS_EAGER = True
CHANNEL_LAYERS = {"default": {"BACKEND": "channels.layers.InMemoryChannelLayer"}}
