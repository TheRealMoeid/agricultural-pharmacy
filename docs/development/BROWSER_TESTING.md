# Browser testing

Last reviewed: 2026-12-20

The optional Playwright suite covers browser behavior that Django's test client cannot verify: rendered layout, responsive overflow, interactive gallery controls, product-aware consultation submission, header visibility and the staff stock page's JavaScript enhancement and no-JavaScript fallback.

## Isolation and safety

Browser tests use a dedicated settings profile, PostgreSQL database and media directory:

- `config.settings.e2e` requires an explicit PostgreSQL `DATABASE_URL` whose database name ends in `_e2e`. It refuses the normal development database.
- Generated uploads go to `.e2e-media/`, not the normal `media/` directory.
- Telegram credentials are forcibly blank in this settings profile. Consultation tests therefore cannot notify the real store.
- `prepare_browser_e2e` creates only fake catalog records and a test-only staff account in that isolated database.
- The Playwright test process does not use Django ORM fixtures. Django runs in a separate server process, avoiding database setup inside Playwright's asyncio-backed runner.

Do not change these isolation checks to point browser tests at a real or ordinary development database.

## One-time local database setup

Start the local PostgreSQL service:

```powershell
docker compose up -d db
```

Create a separate database once (skip this if it already exists):

```powershell
docker compose exec db createdb -U pharmacy -O pharmacy pharmacy_e2e
```

## Install

Activate the project virtual environment and install the optional dependencies and browsers:

```powershell
pip install -r requirements/e2e.txt
python -m playwright install chromium firefox
```

## Run locally

In the first PowerShell terminal, configure the isolated database, migrate it, prepare fake data and start Django:

```powershell
$env:DJANGO_SETTINGS_MODULE = "config.settings.e2e"
$env:DATABASE_URL = "postgres://pharmacy:pharmacy@127.0.0.1:5432/pharmacy_e2e"

python manage.py migrate --noinput
python manage.py prepare_browser_e2e
python manage.py runserver 127.0.0.1:8000
```

In a second terminal, activate the same virtual environment and set the same two environment variables before running the browser suite:

```powershell
$env:DJANGO_SETTINGS_MODULE = "config.settings.e2e"
$env:DATABASE_URL = "postgres://pharmacy:pharmacy@127.0.0.1:5432/pharmacy_e2e"

python -m pytest tests/e2e --ds=config.settings.e2e --browser chromium --base-url http://127.0.0.1:8000
python -m pytest tests/e2e --ds=config.settings.e2e --browser firefox --base-url http://127.0.0.1:8000
```

The normal `pytest` command remains the backend suite. Browser tests are opt-in and do not make browser installation a prerequisite for everyday development.

## Cleanup

Stop the Django server, then remove the dedicated browser-test database and generated media when they are no longer needed:

```powershell
docker compose exec db dropdb -U pharmacy pharmacy_e2e
Remove-Item -Recurse -Force .e2e-media
```

## CI

The `.github/workflows/browser-e2e.yml` workflow creates the same `pharmacy_e2e` database, applies migrations, prepares fake fixtures, starts Django as a separate process and runs the suite in independent Chromium and Firefox jobs. Playwright traces are retained on test failure.

For synthetic mobile/network-emulated performance measurements, use [`PERFORMANCE_AUDIT.md`](PERFORMANCE_AUDIT.md). The performance fixture command shares the isolated database and media-safety requirements described above. For a temporary physical Android session over a private LAN, use [`ANDROID_VALIDATION.md`](ANDROID_VALIDATION.md); it derives from these E2E safeguards and includes deactivation of the fixture staff account before serving to the phone.
