"""Small helpers for reading settings from environment variables.

All secrets and per-machine values live in the environment (or a local
.env file), never in the code. That is what lets you switch between local
PostgreSQL and Supabase without changing any Python.
"""
import os

import dj_database_url
from django.core.exceptions import ImproperlyConfigured

TRUE_VALUES = {"1", "true", "yes", "on"}


def get_bool(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None or value.strip() == "":
        return default
    return value.strip().lower() in TRUE_VALUES


def get_list(name: str, default: str = "") -> list[str]:
    raw = os.getenv(name, default)
    return [item.strip() for item in raw.split(",") if item.strip()]


def get_int(name: str, default: int) -> int:
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default
    try:
        return int(raw)
    except ValueError as exc:
        raise ImproperlyConfigured(f"{name} must be a whole number.") from exc


def build_database_config(required: bool = True) -> dict:
    """Build Django's DATABASES['default'] from DATABASE_URL.

    - Local Docker PostgreSQL and Supabase PostgreSQL both use DATABASE_URL.
    - DATABASE_SSL_REQUIRE=True forces SSL (Supabase needs this).
    - DATABASE_USE_POOLER=True is for Supabase's pooled connections
      (transaction mode), which cannot use persistent connections or
      server-side cursors.
    - If required=False (tests only) a throw-away SQLite file is used when
      DATABASE_URL is empty.
    """
    url = os.getenv("DATABASE_URL", "").strip()
    if not url:
        if required:
            raise ImproperlyConfigured(
                "DATABASE_URL is not set. Copy .env.example to .env and fill it in."
            )
        return {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}

    use_pooler = get_bool("DATABASE_USE_POOLER", False)
    config = dj_database_url.parse(
        url,
        conn_max_age=0 if use_pooler else 60,
        ssl_require=get_bool("DATABASE_SSL_REQUIRE", False),
    )
    if use_pooler:
        config["DISABLE_SERVER_SIDE_CURSORS"] = True
    return config
