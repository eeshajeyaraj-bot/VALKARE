# VALKARE

An intelligent healthcare data access and management platform built with Python and Django:
patient and appointment management, Valkey-powered caching, predictive prefetching,
real-time monitoring, and a conversational voice assistant.

> **Status: Phase 00 — Foundation only.** The project skeleton, database/Valkey wiring,
> Celery, Channels and health checks exist. No patient features yet.
> Only **fictional** patient data may ever be used in development and testing.

## What you need installed
- Python 3.12 or newer
- Docker Desktop (runs PostgreSQL and Valkey for you)
- Git, and VS Code (recommended)

## Run VALKARE locally (first time)

```bash
# 1. Get the code and open the folder
git clone https://github.com/eeshajeyaraj-bot/VALKARE.git
cd VALKARE
git checkout phase-00-foundation

# 2. Create an isolated Python environment and install the dependencies
python -m venv .venv
source .venv/bin/activate          # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 3. Create your private settings file
cp .env.example .env               # Windows PowerShell: copy .env.example .env
#    Open .env and set DJANGO_SECRET_KEY (command is written inside the file).

# 4. Start PostgreSQL and Valkey
docker compose up -d
docker compose ps                  # both should say "healthy"

# 5. Create the (empty) Django tables and start the site
python manage.py migrate
python manage.py runserver
```

Open <http://127.0.0.1:8000/health/ready/>. You should see
`{"status": "ready", "checks": {"database": "ok", "valkey": "ok", "celery_broker": "ok"}}`.

| Command | What it does |
|---|---|
| `python -m venv .venv` | makes a private folder of Python packages for this project only |
| `pip install -r requirements.txt` | installs everything listed in `requirements.txt` |
| `docker compose up -d` | starts the database and Valkey in the background |
| `python manage.py migrate` | creates Django's built-in tables in PostgreSQL |
| `python manage.py runserver` | starts the website on port 8000 |
| `docker compose down` | stops the services (data is kept; add `-v` to wipe it) |

### Background jobs (optional in Phase 00)
Open two more terminals (virtual environment active in each):
```bash
celery -A config worker -l info      # runs background tasks
celery -A config beat -l info        # runs scheduled tasks (none yet)
```
On Windows add `--pool=solo` to the worker command.

## Run the tests
```bash
pytest -v
```
Tests use a throw-away in-memory database, so they run even without Docker.
Two tests talk to a real Valkey and are skipped automatically if it isn't running.
To run everything against real PostgreSQL, keep Docker running with your `.env` in place.

## Using Supabase instead of local PostgreSQL
1. In Supabase open **Project Settings → Database** and copy the connection string.
2. In `.env`, comment out the local `DATABASE_URL` and use the Supabase one.
3. Set `DATABASE_SSL_REQUIRE=True`. If the URL uses port `6543` (transaction pooler) also set `DATABASE_USE_POOLER=True`.
4. Run `python manage.py migrate`.

No Python code changes are needed. For `migrate`, Supabase's direct connection (port `5432`) is the safest choice.

## Project layout
```
config/        project settings (base / development / production / testing), Celery, ASGI
apps/          the ten VALKARE modules (accounts, patients, ... voice_assistant)
templates/     HTML templates          static/   CSS and JavaScript
tests/         automated tests         docs/     architecture notes
docker-compose.yml   local PostgreSQL + Valkey
```
See [docs/architecture.md](docs/architecture.md) for the rules the modules follow.

## Security notes
- `.env` is ignored by Git. Never commit passwords, keys or real patient data.
- `.env.example` contains placeholders only.
- Production settings refuse to start with a weak secret key, no `DATABASE_URL`, or no allowed hosts.
