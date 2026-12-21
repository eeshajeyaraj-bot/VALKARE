from django.http import JsonResponse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET

from . import services


def _status_response(checks: dict[str, str], ready_word: str) -> JsonResponse:
    healthy = all(value == services.OK for value in checks.values())
    return JsonResponse(
        {"status": ready_word if healthy else "degraded", "checks": checks},
        status=200 if healthy else 503,
    )


@never_cache
@require_GET
def live(request):
    """Is the web application itself running? (No dependencies checked.)"""
    return JsonResponse({"status": "ok", "service": "valkare"})


@never_cache
@require_GET
def database(request):
    checks = {"database": services._label(services.check_database())}
    return _status_response(checks, "ok")


@never_cache
@require_GET
def valkey(request):
    checks = {"valkey": services._label(services.check_valkey())}
    return _status_response(checks, "ok")


@never_cache
@require_GET
def ready(request):
    """Is the app AND everything it depends on working?"""
    return _status_response(services.run_readiness_checks(), "ready")
