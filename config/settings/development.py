"""Local development on your own computer."""
from config.env import build_database_config, get_bool

from .base import *  # noqa: F403

DEBUG = get_bool("DJANGO_DEBUG", True)
if not SECRET_KEY:  # noqa: F405
    # Convenience for local work only. Production refuses to start like this.
    SECRET_KEY = "dev-only-insecure-key-do-not-use-in-production"

DATABASES = {"default": build_database_config(required=True)}
