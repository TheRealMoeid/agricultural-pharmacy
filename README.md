# Agricultural pharmacy website

A Persian-language catalog and consultation website for داروخانه گیاه‌پزشکی مهندس غیادی, a plant-protection pharmacy in Gonbad-e Kavus, Golestan.

The site shows the store's products and experts and makes it easy to call or message the store. It has no prices, cart, online payment or customer accounts. Customers order by phone.

## Current status

The development/integration branch reviewed for this documentation update is `phase4/08-product-image-gallery`. It contains the phase 4 branding and real-product-data work (tasks 6a and 6b), product-aware expert inquiries (task 7), the product image gallery (task 8), and the partial-date follow-up merged through PR #18. This is a branch-specific status statement; it does **not** mean these changes have been merged into `main`.

The catalog test suite on that branch passed: **316 passed**. `python manage.py check` reported no issues, and `python manage.py makemigrations --check --dry-run` reported no model changes requiring a migration. The last recorded local working tree for the branch was clean and up to date with its remote.

The remaining visual pass (task 6c) depends on receiving real product photographs and the store-map screenshot. Product facts and crop/pest tags also need to be completed from the real product list and package labels.

## Notifications

A submitted consultation request is saved first, then the store is notified over Telegram. The admin inbox remains the source of truth even if a notification fails.

To receive notifications locally, set these two values in your `.env` (see `.env.example`):

```text
DJANGO_TELEGRAM_BOT_TOKEN=123456789:AA...
DJANGO_TELEGRAM_CHAT_ID=-1001234567890
```

Get the token from [@BotFather](https://t.me/BotFather), then start a chat with the bot (or add it to a group) and obtain the chat ID. When either setting is empty, nothing is sent; the request is still stored and marked as not attempted.

## Running it locally

You need Python 3.13 or newer, Git, and Docker (Docker Desktop on Windows or macOS). Django runs on your machine in a virtual environment; PostgreSQL runs in Docker.

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements/dev.txt
docker compose up -d db
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

The admin is at `http://localhost:8000/admin/` (the path comes from `DJANGO_ADMIN_URL`). No `.env` file is needed for local work: defaults in `config/settings/dev.py` match `compose.yml`.

On macOS and Linux, activate the virtual environment with `source .venv/bin/activate`.

If port 5432 is already in use, change the host-side port in `compose.yml` to another port, such as `5433:5432`, and set `DATABASE_URL` in `.env` to use the same host port.

## Useful commands

| Command | What it does |
|---|---|
| `docker compose ps` | Shows whether PostgreSQL is running and healthy. |
| `docker compose stop db` | Stops the database but keeps its data. |
| `docker compose down -v` | Removes the database container and **all its data**. |
| `python manage.py migrate` | Applies database migrations. |
| `python manage.py check` | Runs Django system checks. |
| `python manage.py makemigrations --check --dry-run` | Checks whether model changes need a migration. |
| `pytest` | Runs the test suite. |

## Running the tests

With the virtual environment active, run `pytest` from the repository root.

The text and phone tests do not need PostgreSQL. Database-backed tests, including site settings, catalog and admin tests, require the PostgreSQL service to be running:

```powershell
docker compose up -d db
pytest
```

pytest-django creates and removes a separate test database, so your development data is not touched.

## Staff accounts

The stock page at `/staff/stock/` is for staff who may change product availability. In the admin, create a user, enable staff status and grant the `catalog.change_product` permission. Both are required; otherwise the page returns 403.

## Error pages

The 404 and 500 pages appear with `DEBUG` off. During development, `/__errors__/404/` and `/__errors__/500/` preview them. These routes exist only with `DEBUG` on.

The standalone 500 page has the store's phone number typed into `templates/500.html` because it must not query the database. If the number changes in site settings, update that template too.

## Sample data

```powershell
python manage.py seed_sample_data
python manage.py seed_sample_data --clear
```

The command loads clearly fake data (names begin with `[نمونه]`), is safe to repeat and only runs with `DEBUG` on.

## Styles

The CSS is built with the pinned Tailwind standalone program; Node.js and npm are not needed.

```powershell
python scripts/tailwind.py install
python scripts/tailwind.py watch
python scripts/tailwind.py build
```

Commit the rebuilt `static/css/site.css` whenever a template change introduces new Tailwind classes. A test checks whether the committed CSS is current.

Security reporting policy: [`SECURITY.md`](SECURITY.md).

## Documentation

Start with [`docs/INDEX.md`](docs/INDEX.md) for the documentation map. AI coding-agent instructions live in [`docs/CLAUDE.md`](docs/CLAUDE.md). See the index for the authoritative reference for each topic.

## Stack

Python 3.13+, Django 5.2 LTS, PostgreSQL 17, server-rendered Django templates, Tailwind CSS with RTL support, and Docker Compose for the database and deployment environment.
