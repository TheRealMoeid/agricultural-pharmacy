# Browser testing

Last reviewed: 2026-12-20

The browser suite is an optional real-browser layer for behavior that Django's test client cannot verify, such as rendered layout, responsive overflow and navigation usability.

## Install

Activate the project virtual environment, then install the optional dependencies and browsers:

```powershell
pip install -r requirements/e2e.txt
python -m playwright install chromium firefox
```

Start the local PostgreSQL service and apply migrations:

```powershell
docker compose up -d db
python manage.py migrate
```

## Run

Start Django in one terminal:

```powershell
python manage.py runserver 127.0.0.1:8000
```

In a second terminal, activate the same virtual environment and run:

```powershell
pytest tests/e2e --browser chromium --base-url http://127.0.0.1:8000
pytest tests/e2e --browser firefox --base-url http://127.0.0.1:8000
```

The normal `pytest` command remains the backend suite. Browser tests are opt-in and do not make browser installation a prerequisite for everyday development.

## Isolation and CI

The browser runner does not use pytest-django database fixtures or access Django's ORM. It drives a separately running Django development server against the disposable/local development database. The CI workflow starts PostgreSQL, applies migrations, starts Django as a separate process, waits for the home page to respond, and then runs the browser tests.

The dedicated CI workflow runs separately on Chromium and Firefox using Python 3.13 and PostgreSQL 17. Playwright traces are retained on test failure.
