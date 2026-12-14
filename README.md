# Agricultural pharmacy website

A Persian-language catalog and consultation website for داروخانه گیاه‌پزشکی مهندس غیادی, a plant-protection pharmacy in Gonbad-e Kavus, Golestan.

The site shows the store's products and experts and makes it easy to call or message the store. It has no prices, cart, online payment or customer accounts. Customers order by phone.

## Status

Early development. The documentation, the Django skeleton, the local database setup, the site settings, the full catalog data model (product types, crops, pests, products), the experts and FAQ models, the consultation request model with its admin inbox, the Telegram notification adapter and the articles model are in place. The public pages so far are the home page, the product list at `/products/` (type filter, Persian-aware search) and the product page at `/products/<slug>/`, with the call-to-ask-the-price button and Jalali dates, the two consultation forms at `/consultation/`, the experts page at `/experts/`, and the contact and location page at `/contact/` (call button, WhatsApp/Telegram/Rubika, address, hours and map). The articles list at `/articles/` and the article pages appear in the menu once the first article is published. A new request is announced in the store's own Telegram chat through a bot. Staff can mark products available or unavailable from their phone at `/staff/stock/`. Unknown addresses and crashes show site-styled 404 and 500 pages. The header carries the store emblem, which is also the tab icon.

## Notifications

A submitted consultation request is always saved first, then the store is told about it over Telegram, so the admin inbox stays the source of truth even if a message never goes out.

To receive them locally, set these two in your `.env` (see `.env.example`):

```
DJANGO_TELEGRAM_BOT_TOKEN=123456789:AA...
DJANGO_TELEGRAM_CHAT_ID=-1001234567890
```

Get the token from [@BotFather](https://t.me/BotFather) (`/newbot`), then start a chat with your new bot (or add it to a group) and get the chat id -- the simplest way is to send it any message and read `https://api.telegram.org/bot<token>/getUpdates`.

With either value left empty or missing, nothing is sent: the request is still saved, and its notification result is recorded as "not attempted". This is the normal state for local development without a bot configured.

## Running it locally

You need Python 3.13 or newer (3.14 works too), Git, and Docker (Docker Desktop on Windows or macOS). Django runs on your machine in a virtualenv, and only PostgreSQL runs in Docker.

```
python -m venv .venv
.venv\Scripts\activate            # Windows (PowerShell or cmd)
source .venv/bin/activate         # macOS and Linux

pip install -r requirements/dev.txt

docker compose up -d db           # starts PostgreSQL in the background
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

The admin is then at http://localhost:8000/admin/ (the path comes from `DJANGO_ADMIN_URL`). The first thing in it is "تنظیمات سایت" (site settings), already filled in with the store's details.

No `.env` file is needed for local work: the defaults in `config/settings/dev.py` match `compose.yml`. Copy `.env.example` to `.env` only if you want to change something.

Useful commands:

| Command | What it does |
|---|---|
| `docker compose ps` | Shows whether the database is running and healthy |
| `docker compose stop db` | Stops the database and keeps its data |
| `docker compose down -v` | Removes the database container **and all its data**. Use it to start from scratch |
| `docker compose logs db` | Shows the database log, useful when something fails to connect |

If port 5432 is already used on your machine (for example by a local PostgreSQL), change the first number in the `ports` line of `compose.yml` to another port, such as 5433, and set `DATABASE_URL` in `.env` with the same port.

## Staff accounts

The stock page at `/staff/stock/` is for staff who may change products. In the admin, make a user, tick "staff status" and give it the "Can change product" permission (catalog). With only one of the two the page answers 403. Anyone not logged in is sent to the admin login and brought back.

## Error pages

The 404 and 500 pages only show with `DEBUG` off. To look at them while developing, open http://localhost:8000/__errors__/404/ and http://localhost:8000/__errors__/500/. These two addresses exist only with `DEBUG` on.

The 500 page has the store's phone number typed into `templates/500.html` (it must not touch the database). If the number is changed in the admin, change it in that file too.

## Sample data

To try the site with something in it, load clearly fake data (every name starts with "[نمونه]"):

```
python manage.py seed_sample_data           # load it, safe to repeat
python manage.py seed_sample_data --clear   # remove it again, nothing else is touched
```

It only runs with `DEBUG` on, which is the case locally and never in production.

## Styles

The CSS is built with the Tailwind standalone program, so no Node.js or npm is needed. The built file, `static/css/site.css`, is committed: running or deploying the site needs nothing extra. Only when you change how a template looks:

```
python scripts/tailwind.py install   # once: downloads the pinned version (about 110 MB)
python scripts/tailwind.py watch     # rebuilds while you work
python scripts/tailwind.py build     # final build; commit static/css/site.css
```

A test fails if `site.css` is out of date. Use only normal and bold text in templates: those are the two weights of the font.

## Running the tests

With the virtualenv active, run this from the repository root:

```
pytest
```

The text and phone tests need no database. The rest (site settings, catalog, admin) need `docker compose up -d db` to be running. pytest-django creates and removes its own test database, so your development data is not touched.

## Documentation

Everything lives in `docs/`. Start with `docs/CLAUDE.md`, which holds the current state, decisions and next steps.

| File | What it covers |
|---|---|
| `docs/CLAUDE.md` | Project reference: state, progress, decisions, open questions, next steps |
| `docs/ARCHITECTURE.md` | Stack, components, data model, flows, security, deployment |
| `docs/PROJECT_STRUCTURE.md` | What each file and directory is for |
| `docs/DECISIONS.md` | Log of approved decisions |
| `docs/AGRICULTURAL_PHARMACY_REQUIREMENTS.md` | Round 1 requirements |
| `docs/REQUIREMENTS_ROUND_3_UPDATE.md` | Round 3 requirements (the newest one wins where rounds differ) |

## Planned stack

Python 3.13, Django 5.2 LTS, PostgreSQL, server-rendered templates, Tailwind CSS (RTL), Docker Compose for deployment.
