# VALKARE architecture (Phase 00)

VALKARE is a **modular Django monolith**: one project, split into ten apps under `apps/`.

| App | Purpose | Phase |
|---|---|---|
| accounts | users, roles, permissions | 01 |
| patients | patient management | 02 |
| appointments | doctors and appointments | 03 |
| medical_records | medical records | 04 |
| caching | Valkey caching engine | 05 |
| prediction | hybrid predictive caching | 06 |
| monitoring | health checks now; analytics later | 07 |
| notifications | real-time notifications | 08 |
| audit | security and audit logs | 09 |
| voice_assistant | VALKARE Voice Intelligence | 10 |

## Rules these modules will follow
- **PostgreSQL is the permanent source of truth.** Valkey only holds temporary copies.
- **Business logic lives in `services.py`** inside each app. Views and APIs stay thin.
- **Every patient-data request is authenticated and authorized before any cached data is returned.**
- **Voice Intelligence only calls approved service functions**, never the database directly.
- Only fictional data is used in development and tests.

## Configuration
`config/settings/` has `base.py` (shared) plus `development.py`, `production.py` and `testing.py`.
Everything environment-specific comes from environment variables (see `.env.example`), so moving from local
PostgreSQL to Supabase means editing `.env`, not Python.

## Health endpoints (`monitoring` app)
| URL | Meaning |
|---|---|
| `/health/live/` | the web app is running |
| `/health/database/` | PostgreSQL answers a query |
| `/health/valkey/` | Valkey answers PING |
| `/health/ready/` | app + database + Valkey + Celery broker all work (503 if not) |

Failures return only `unavailable`; details go to the server log so passwords never leak.

## Out of scope in Phase 00
Authentication, patients, appointments, medical records, caching logic, prediction, dashboards, notifications and voice AI.
