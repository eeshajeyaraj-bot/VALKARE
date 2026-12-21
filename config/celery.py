"""Celery application (background jobs and scheduled jobs).

Run a worker:      celery -A config worker -l info
Run the scheduler: celery -A config beat -l info
"""
import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")

app = Celery("valkare")
# Read every setting that starts with CELERY_ from Django settings.
app.config_from_object("django.conf:settings", namespace="CELERY")
# Find tasks.py files inside installed Django apps.
app.autodiscover_tasks()
