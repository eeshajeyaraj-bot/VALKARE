import os
import subprocess
import sys
from pathlib import Path

import pytest
from django.template.loader import render_to_string

ROOT = Path(__file__).resolve().parents[1]


def _import_settings(module: str, **env) -> subprocess.CompletedProcess:
    """Import a settings module in a clean process with a controlled environment."""
    clean = {k: v for k, v in os.environ.items() if not k.startswith(("DJANGO_", "DATABASE_"))}
    clean.update(env)
    return subprocess.run(
        [sys.executable, "-c", f"import {module}"],
        cwd=ROOT, env=clean, capture_output=True, text=True,
    )


@pytest.fixture
def no_dotenv(tmp_path):
    """Hide a developer's real .env so tests don't depend on it."""
    env_file = ROOT / ".env"
    backup = None
    if env_file.exists():
        backup = env_file.read_text()
        env_file.unlink()
    yield
    if backup is not None:
        env_file.write_text(backup)


def test_production_rejects_a_weak_secret_key(no_dotenv):
    result = _import_settings(
        "config.settings.production",
        DJANGO_SECRET_KEY="short", DJANGO_ALLOWED_HOSTS="example.com",
        DATABASE_URL="postgresql://u:p@localhost/db",
    )
    assert result.returncode != 0
    assert "DJANGO_SECRET_KEY" in result.stderr


def test_production_requires_database_url(no_dotenv):
    result = _import_settings(
        "config.settings.production",
        DJANGO_SECRET_KEY="x" * 60, DJANGO_ALLOWED_HOSTS="example.com",
    )
    assert result.returncode != 0
    assert "DATABASE_URL" in result.stderr


def test_development_requires_database_url(no_dotenv):
    result = _import_settings("config.settings.development")
    assert result.returncode != 0
    assert "DATABASE_URL" in result.stderr


def test_production_starts_with_valid_configuration(no_dotenv):
    result = _import_settings(
        "config.settings.production",
        DJANGO_SECRET_KEY="x" * 60, DJANGO_ALLOWED_HOSTS="example.com",
        DATABASE_URL="postgresql://u:p@localhost/db",
    )
    assert result.returncode == 0, result.stderr


def test_supabase_style_settings_need_no_code_changes(no_dotenv):
    code = (
        "from config.env import build_database_config as b;"
        "c=b();"
        "assert c['HOST']=='aws-0-x.pooler.supabase.com', c;"
        "assert c['OPTIONS']['sslmode']=='require', c;"
        "assert c['DISABLE_SERVER_SIDE_CURSORS'] is True, c;"
        "assert c['CONN_MAX_AGE']==0, c"
    )
    env = {k: v for k, v in os.environ.items() if not k.startswith("DATABASE_")}
    env.update(
        DATABASE_URL="postgresql://postgres.abc:pw@aws-0-x.pooler.supabase.com:6543/postgres",
        DATABASE_SSL_REQUIRE="True", DATABASE_USE_POOLER="True",
        DJANGO_SETTINGS_MODULE="config.settings.testing",
    )
    result = subprocess.run([sys.executable, "-c", code], cwd=ROOT, env=env,
                            capture_output=True, text=True)
    assert result.returncode == 0, result.stderr


def test_base_template_renders():
    assert "<title>VALKARE</title>" in render_to_string("base.html")


def test_static_and_template_directories_exist(settings):
    assert (settings.BASE_DIR / "templates").is_dir()
    assert (settings.BASE_DIR / "static").is_dir()


def test_production_requires_allowed_hosts(no_dotenv):
    result = _import_settings(
        "config.settings.production",
        DJANGO_SECRET_KEY="x" * 60, DATABASE_URL="postgresql://u:p@localhost/db",
    )
    assert result.returncode != 0
    assert "DJANGO_ALLOWED_HOSTS" in result.stderr
