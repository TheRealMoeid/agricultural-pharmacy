# Browser testing

Last reviewed: 2026-12-20

The browser suite is an optional real-browser layer for behavior that Django's test client cannot verify, such as rendered layout, responsive overflow and navigation usability.

## Install

Activate the project virtual environment, then install the optional dependencies and browsers:

```powershell
pip install -r requirements/e2e.txt
python -m playwright install chromium firefox
```

Start the local PostgreSQL service before running database-backed browser tests:

```powershell
docker compose up -d db
```

## Run

```powershell
pytest tests/e2e --browser chromium
pytest tests/e2e --browser chromium --browser firefox
```

The normal `pytest` command remains the backend suite. Browser tests are opt-in and do not make browser installation a prerequisite for everyday development.

CI runs this suite separately on Chromium and Firefox using Python 3.13 and PostgreSQL 17.
