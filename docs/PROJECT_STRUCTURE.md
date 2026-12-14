# PROJECT_STRUCTURE.md

What each file and directory in the repository is for.

Last updated: 2026-12-14 (phase 4, task 6b)

**Current state:** the repository contains `.gitignore`, `.gitattributes`, `README.md`, `CHANGELOG.md`, `.env.example`, `manage.py`, `compose.yml` and `pytest.ini` at the root, the Django skeleton (`config/`, `requirements/`), the `apps/core` app (text and phone helpers, the Jalali conversion, the image pipeline, `SiteSettings` with its admin, context processor and map image, and the `ClickEvent` tap counter with its redirect-through view and template tag), `apps/catalog` with `ProductType`, `Crop`, `Pest` and `Product`, each with admin, plus the search and the two catalog pages, `apps/pages` with `Expert` and `FaqItem`, their admin, and the home, experts and contact views, `apps/consultations` with `ConsultationRequest`, its admin inbox, the two public forms and the Telegram notifier, `apps/articles` with `Article`, its admin, the public article list and article pages and the context processor behind the menu link, `apps/staff_panel` with the stock page (views, urls, no models), and the documentation in `docs/`: `CLAUDE.md`, `ARCHITECTURE.md`, `PROJECT_STRUCTURE.md`, `DECISIONS.md` and two requirements documents. Everything else below is the **planned** layout. The staff page is the stock page. The public pages are the home page, the product list, the product page, the consultation forms, the experts page, the contact and location page, the articles list and the article page. The layout may be adjusted when each phase is built. **When a path is created, mark it as existing here in the same patch.**

Tags: **EXISTS** (in the repo now), **PLANNED** (approved scope, not created), **OPEN** (depends on an undecided question).

## 1. Overview

```
pharmacy-site/
├─ README.md                     EXISTS
├─ CHANGELOG.md                  EXISTS
├─ .gitignore                    EXISTS
├─ .gitattributes                EXISTS
├─ .env.example                  EXISTS
├─ manage.py                     EXISTS
├─ compose.yml                   EXISTS
├─ pytest.ini                    EXISTS
├─ requirements/                 EXISTS (base.txt and dev.txt; prod.txt PLANNED)
├─ config/                       EXISTS
├─ apps/                         EXISTS (core, catalog, pages, consultations, articles and staff_panel exist in part)
│  ├─ core/                      EXISTS (helpers, SiteSettings with the map image, the persian_digits and jalali_date filters, and the ClickEvent tap counter with its own view, urls and template tag)
│  ├─ catalog/                   EXISTS (reference models, Product, admin, search, the product list and the product page; phase 2's catalog views are complete)
│  ├─ consultations/             EXISTS (ConsultationRequest, admin inbox, the two public forms, the thank-you page and the Telegram notifier)
│  ├─ pages/                     EXISTS (Expert, FaqItem and admin; home, experts and contact views)
│  ├─ articles/                  EXISTS (Article and admin; the public list and article pages and the has_articles context processor)
│  └─ staff_panel/               EXISTS (the stock page and its toggle; views, urls, tests, no models)
├─ templates/                    EXISTS (base.html, partials/call_bar.html, pages/home.html, pages/experts.html, pages/contact.html, catalog/product_list.html, catalog/product_detail.html, catalog/product_not_found.html, consultations/form.html, consultations/thank_you.html, articles/article_list.html, articles/article_detail.html, articles/article_not_found.html, staff_panel/stock.html, staff_panel/_row.html, 404.html, 500.html; the rest PLANNED)
├─ static/                       EXISTS (css/, fonts/, img/ and js/)
├─ media/                        PLANNED (not in Git)
├─ tests/                        PLANNED
├─ docker/                       PLANNED
├─ scripts/                      EXISTS (tailwind.py, subset_fonts.py; deploy, backup and restore PLANNED)
└─ docs/                         EXISTS (details in section 12)
```

## 2. Root files

| Path | Purpose |
|---|---|
| `README.md` | What the project is, where the documentation is, how to set it up locally, run it and run the tests. Short. |
| `CHANGELOG.md` | What changed in each merged task. |
| `.gitignore` | Keeps out virtual environments, `.env`, `media/`, collected static files (`staticfiles/`), the Tailwind program that `scripts/tailwind.py` downloads (`.tools/`), caches, local databases, and `*.patch` files waiting to be applied. |
| `.gitattributes` | Forces LF line endings on every machine so patches apply cleanly (D24). |
| `.env.example` | The list of environment variables with safe example values. The real `.env` is never committed. |
| `pytest.ini` | pytest configuration: uses the dev settings, looks for tests under `apps/`, and rejects unknown markers. |
| `manage.py` | Django's command-line entry point. |

## 3. `requirements/`

Plain pip requirements files (D19).

| Path | Purpose |
|---|---|
| `requirements/base.txt` | EXISTS. Needed everywhere: Django 5.2, django-environ, the PostgreSQL driver, Pillow (added in task 7, for `Product.photo`). |
| `requirements/dev.txt` | EXISTS. Includes `base.txt` and adds pytest and pytest-django, plus fonttools and brotli (only for `scripts/subset_fonts.py` and the font test). |
| `requirements/prod.txt` | PLANNED. Production extras such as Gunicorn, added with the deployment work (phase 6). |

## 4. `config/`

Project-level Django configuration. No business logic. All of it exists since phase 1, task 2.

| Path | Purpose |
|---|---|
| `config/settings/base.py` | Settings shared by all environments: installed apps, middleware, templates, static and media, Persian locale, time zone, the configurable admin path, and the two Telegram settings (D42). Reads a local `.env` through django-environ (D25). |
| `config/settings/dev.py` | Local development: debug on, a throwaway secret key, local PostgreSQL by default. |
| `config/settings/prod.py` | Production: debug off, HTTPS-only cookies, HSTS, `CLIENT_IP_HEADER` for the form limit, and every secret or host setting required from the environment (it refuses to start if one is missing). |
| `config/urls.py` | Top-level URL routing. Includes each app's URLs, the non-default admin URL, and, since phase 4, task 1, `apps.core.urls` at `/click/` for tap counting (D44) and, since phase 4, task 3, `apps.articles.urls` at `/articles/` (D46). With `DEBUG` on only, also the preview routes `/__errors__/404/` and `/__errors__/500/` (D49). Since phase 4, task 6a, `/favicon.ico` redirects (302) to the tab icon (D51). |
| `config/__init__.py`, `config/settings/__init__.py` | Empty. They make the folders Python packages. |
| `config/wsgi.py` | Entry point for Gunicorn. Defaults to the prod settings. |
| `config/asgi.py` | Standard Django file, kept for completeness. |

## 5. `apps/`

Each app follows the usual Django layout. Files that an app does not need are not created. `apps/__init__.py` exists (empty). Every app below is still planned, except `core`, `catalog`, `pages`, `consultations` and `articles`, which exist in part.

Typical files in an app: `models.py`, `views.py`, `urls.py`, `forms.py`, `admin.py`, `apps.py`, `migrations/`, and `tests/`.

### `apps/core/`

Shared things used by the whole site. It is a Django app since task 5 and is listed in `INSTALLED_APPS`.

- `apps.py`: EXISTS. App configuration.
- `models.py`: `SiteSettings` EXISTS (single row, see `ARCHITECTURE.md`), with `map_image` since phase 3, task 3 (D43). `ClickEvent` EXISTS since phase 4, task 1 (D16, resolved as D44): `kind` (call, whatsapp, telegram, rubika), `page_path`, `created_at` -- no personal data.
- `admin.py`: EXISTS. The settings page: one screen, no list, no add, no delete. The «نقشه» fieldset holds the map image and the two map links. Since phase 4, task 1, also a read-only `ClickEventAdmin`: nobody can add or edit an event, only look and filter by kind.
- `views.py`: EXISTS (phase 4, task 1, D44). `track_click(request, kind)`: looks up the real destination from `SiteSettings`, logs one `ClickEvent`, and redirects with a plain 302. A kind whose setting is empty goes to the home page instead of logging anything.
- `urls.py`: EXISTS (phase 4, task 1). Mounts `track_click` at `/click/<kind>/`, included from `config/urls.py` with the `core` namespace.
- `migrations/`: EXISTS. `0001_initial.py` creates `SiteSettings`; `0002_sitesettings_map_image.py` adds the map image (task 3); `0003_clickevent.py` creates `ClickEvent` (task 1 of phase 4).
- `context_processors.py`: EXISTS. Puts the settings into every template as `site`, so the call bar always has the number.
- `phone.py`: EXISTS. Iranian mobile numbers: `normalize_iran_mobile()` (any typing to 09XXXXXXXXX), `to_international()`, `format_display()` and the form validator.
- `text.py`: EXISTS. Persian text normalization at three levels: `normalize_letters()` (yeh, kaf, kashida, vowel marks), `normalize_text()` (also whitespace and invisible characters) and `normalize_for_search()` (also ASCII digits, no ZWNJ, alef forms folded into ا, case-folded), plus `normalize_digits()`. Used by search and form validation.
- `jalali.py`: EXISTS (task 8). Gregorian/Jalali conversion, hand-written (D23, D30), not a third-party package. Since phase 3, task 2, also `format_jalali_datetime()` (moved here from `apps/consultations/admin.py`, D42), the "1405-01-01 15:30" stamp the admin inbox and the Telegram notification both use.
- `forms.py`: EXISTS (task 8). `JalaliDateField`, a form field that reads/shows Jalali text for a model `DateField`.
- `images.py`: EXISTS (task 9). `load_image()` (check, decode, rotate), `encode_webp()` (shrink and convert to WebP within a byte budget), `process_image()`, the upload validator and `ImageRejected` (D31).
- `fields.py`: EXISTS (task 9). `WebPImageField`, an `ImageField` that stores every new upload as a main WebP image plus a thumbnail when the model is saved, and `WebPFieldFile`, whose `thumb_url` templates use for lists. Fields with `thumb_side=None` (expert photos, the map image) store the main file only.
- `tests/`: EXISTS. `test_text.py`, `test_phone.py`, `test_jalali.py` and `test_images.py` (no database), `test_site_settings.py`, `test_admin.py`, `test_context_processor.py` and `test_jalali_form_field.py` (these use the database or Django's form machinery), and `test_map_image.py` (task 3: the field's numbers, that it is optional, and that the admin shows it).
- `management/commands/seed_sample_data.py`: EXISTS (task 12, D35). Loads clearly fake sample data for development, marked "[نمونه]", and removes it again with `--clear`. DEBUG only. Tested in `tests/test_seed_sample_data.py`.
- `tests/test_static_assets.py` and `tests/test_tailwind_script.py`: EXISTS (phase 2, task 1). They check the built CSS (made by the pinned version, up to date when the program is installed, small, nothing from other sites, only templates scanned), the fonts (small WOFF2, every Persian letter people type is in them, license present) and the Tailwind script (platform choice, checksums, a failed download leaves nothing behind).
- `templatetags/persian.py`: EXISTS. `persian_digits` (task 3; 12 becomes ۱۲, used for the result count on the product list) and `jalali_date` (task 4; a stored Gregorian date to Jalali Persian digits, `۱۴۰۴/۰۱/۰۱`, built on `jalali.py` from task 8). Tested in `tests/test_templatetags.py`.
- `templatetags/clicks.py`: EXISTS (phase 4, task 1, D44). `{% load clicks %}{% click_url 'call' %}`: the href for a tracked button, built from the current request's path.
- `tests/test_click_tracking.py`: EXISTS (phase 4, task 1). `ClickEvent`, the redirect view for every kind (including an empty setting and an unknown kind), the template tag (including percent-encoding a Persian path), and the read-only admin.
- `tests/test_error_pages.py`: EXISTS (phase 4, task 5). The 404 page (menu, call bar, tracked link with the missing path, the button only from 48rem up, the header's call button left off (and kept on other pages), the label gap and left-to-right number, even spacing, a Persian path, very long paths, no echoed markup, the friendly product and article pages left alone), the 500 page (a real crash through Django's handler, zero queries, standalone, the three actions and the leaf, inline critical styles, no technical detail, the typed-in number pinned to the settings default) and the DEBUG-only preview routes.
- `tests/test_images_formats.py`: EXISTS (phase 4, task 5b, D50). `Image.open()` is given only JPEG, PNG and WebP; the three formats still load; GIF, BMP, TIFF and a file that looks like an XBM get the one combined message. No crafted or malicious files.
- `tests/test_branding.py`: EXISTS (phase 4, task 6a, D51). The three image files (formats, transparent or opaque, size guards), the header box matching the emblem's shape, the tab icon and touch icon links and one description on seven pages, the emblem only in the header (and not an `<img>`), and the `/favicon.ico` redirect.

### `apps/catalog/`

Products and how people find them. It is a Django app since task 6 and is listed in `INSTALLED_APPS`.

- `apps.py`: EXISTS. App configuration.
- `models.py`: `ProductType`, `Crop` and `Pest` EXIST, built on two shared abstract bases (`ReferenceItem`, `SearchTag`). `Product` EXISTS since task 7.
- `admin.py`: EXISTS. The three reference lists have a search box that ignores typing style; `Product` has filters, a dual-list widget for crops and pests, and a plain search box.
- `migrations/`: EXISTS. `0001_initial.py` creates the three reference tables, `0002_product.py` creates `Product`, `0003` and `0004` adjust its date and photo fields, `0005_real_product_data` fits it to the real products (D52).
- `tests/`: EXISTS. `test_models.py`, `test_admin.py` (reference lists), `test_product.py`, `test_product_admin.py`, `test_product_jalali_admin.py` (task 8), `test_product_photo.py` (task 9) `test_product_real_data.py` (task 6b, D52) and `conftest.py` with shared fixtures (all use the database).
- `search.py`: EXISTS (phase 2, task 2, D38). `search(query, products=None)`: Persian-aware, every word of the query has to match somewhere, ranked (trade/generic name, then usage text, then crop/pest names and alternates). Kept separate from views, as planned, so it is tested on its own, with no database-level search feature needed at this catalog's size.
- `tests/test_search.py`: EXISTS (phase 2, task 2). Typing style, ranking, the starting-queryset argument, and a query-count check that guards the crops/pests prefetch.
- `views.py` and `urls.py`: EXISTS. `product_list` (task 3, D39) and `product_detail` (task 4, D40) at `/products/` and `/products/<str:slug>/`, namespace `catalog`. `product_detail` renders `catalog/product_not_found.html` (HTTP 404) for a missing or mistyped slug instead of Django's bare one.
- `tests/test_product_list.py`: EXISTS (phase 2, task 3). The filters, the chips, the cards and their badges, thumbnails, the order, the empty states, the call button, the 100-character cap on the query, and a query-count check that the list does not become one query per product.
- `tests/test_product_detail.py`: EXISTS (phase 2, task 4). The Persian slug (the regression `<str:slug>` exists to avoid), the not-found page, every field shown and the ones left out when empty, the date lines shown only when entered, the call-to-ask-the-price button's size, the back link with and without a preserved type, and a query count pinned at exactly 5.

### `apps/consultations/`

Customer requests and how the store is told about them. It is a Django app since task 11 and is listed in `INSTALLED_APPS`.

- `apps.py`: EXISTS. App configuration.
- `models.py`: EXISTS. `ConsultationRequest` (D33).
- `admin.py`: EXISTS. The staff inbox: read-only customer details, status filter, tap-to-call phone, Jalali time, search that ignores digit and letter typing style, and the two actions that switch requests between new and handled.
- `migrations/`: EXISTS. `0001_initial.py` creates the table (it depends on the catalog's latest migration, because of the crop).
- `forms.py`: EXISTS (phase 3, task 1, D41). `ConsultationForm`, one ModelForm for both kinds (the kind decides the fields and which are required), with the honeypot field `website`.
- `views.py` and `urls.py`: EXISTS. `consultation` (the form, GET and POST) and `thank_you`, mounted at `/consultation/` by `config/urls.py` (namespace `consultations`). Since phase 3, task 2, `consultation` also calls `_notify()` after a successful save, D42.
- `ratelimit.py`: EXISTS (phase 3, task 1). `client_ip()` and `over_limit()`: 5 submissions per visitor per hour, counted in Django's cache.
- `notifications.py`: EXISTS (phase 3, task 2, D42). `send_consultation_notification()`, `format_message()` and `post_to_telegram()`: one plain HTTPS call to the Telegram Bot API, no new dependency. `is_configured()` turns the whole thing off when either setting is empty.
- `tests/`: EXISTS. `test_models.py` and `test_admin.py`, and, since phase 3, task 1, `test_forms.py`, `test_views.py`, `test_ratelimit.py` and `conftest.py` (empties the cache, and, since task 2, forces notifications off and blocks the network, before every test). `test_notifications.py` (task 2) covers the message, the three stored outcomes, and the HTTP call itself with the network faked.
- Staff inbox views: the admin is the inbox for now; a one-tap page belongs to the staff panel (phase 4).

### `apps/pages/`

Mostly static content. It is a Django app since task 10 and is listed in `INSTALLED_APPS`.

- `apps.py`: EXISTS. App configuration.
- `models.py`: EXISTS. `Expert` (photo through `WebPImageField`, no thumbnail, D32) and `FaqItem`. A blank field is simply not shown on the page, which is how the two expert profiles differ (D43).
- `admin.py`: EXISTS. Both lists have an editable order column; experts are searchable.
- `migrations/`: EXISTS. `0001_initial.py` creates both tables.
- `views.py` and `urls.py`: EXISTS. `home` (phase 4, task 2, D45) is the real home page at `/`, replacing the phase 2 placeholder; `experts` and `contact` (phase 3, task 3, D43) are at `/experts/` and `/contact/`, namespace `pages`. `experts` passes every expert in admin order; `home` and `contact` need no context of their own, the settings come from the context processor. There is no FAQ view and none is planned (decided 2026-11-03).
- `tests/`: EXISTS. `test_models.py`, `test_admin.py`, `conftest.py` (uploads go to a temporary folder), and `test_pages_views.py` (task 3: the home page's links, the experts page's order, filled and blank fields, placeholder, empty state and query count, and every show/hide rule on the contact page). `test_header.py` (the header call button never shrinks, task 4; the sticky header, its `data-hide` class, the script and the built classes, task 4b).

### `apps/articles/`

Seasonal articles. It is a Django app since task 12 and is listed in `INSTALLED_APPS`.

- `apps.py`: EXISTS. App configuration.
- `models.py`: EXISTS. `Article` (four seasons, plain-text body, optional cover image through `WebPImageField`, `published()` queryset method, D34).
- `admin.py`: EXISTS. A tick box in the list publishes an article; Jalali date entry; filters by publication and season.
- `migrations/`: EXISTS. `0001_initial.py` creates the table.
- `tests/`: EXISTS. `test_models.py`, `test_admin.py` and `conftest.py` (uploads go to a temporary folder), and, since phase 4, task 3, `test_views.py` (the list, seasons, the article page, the not-found page, the paragraph splitter, the menu link, the context processor and the query counts).
- `views.py` and `urls.py`: EXISTS (phase 4, task 3, D46). `article_list` at `/articles/` and `article_detail` at `/articles/<str:slug>/`, namespace `articles`. Only published articles are shown; a draft or missing slug renders `article_not_found.html` with a 404. `split_paragraphs()` turns the plain-text body into paragraphs.
- `context_processors.py`: EXISTS (task 3). `articles_nav` puts a lazy `has_articles` into every template (registered in `config/settings/base.py`); the header menu and the home page read it, so the section stays hidden until the first article is published (D11).

### `apps/staff_panel/`

The mobile page Habibollah uses most. It is a Django app since phase 4, task 4 and is listed in `INSTALLED_APPS`. It has no models and no migrations.

- `apps.py`: EXISTS. App configuration.
- `views.py`: EXISTS (D47). `stock` (the list and search, at `/staff/stock/`) and `set_availability` (POST only, `/staff/stock/<pk>/availability/`), both behind `stock_staff_only`: logged in (else the admin login), staff with `catalog.change_product` (else 403).
- `urls.py`: EXISTS. Mounted at `/staff/` by `config/urls.py` (namespace `staff_panel`).
- `tests/`: EXISTS. `test_views.py`: who may enter, the list, search, the toggle (explicit state, idempotent, only two fields written, CSRF, bad values), the no-script redirect and the one-row answer for the script, and a query count that does not grow with the number of products.

## 6. `templates/`

Django templates, all in Persian and RTL.

| Path | Purpose |
|---|---|
| `base.html` | EXISTS. Page shell (the header menu is a `nav` block that the home page empties, and the header's call button is a `header_call` block that the 404 page empties): `<html lang="fa" dir="rtl">`, a sticky header (it leaves on scroll down and returns on scroll up, D48) with the text logo, links to the product list, the experts page, the consultation forms and the contact page (and the articles list once something is published), a call button (wide screens), footer with address and hours (no phone number, the call bar and the header button carry it), and the call bar. Since phase 4, task 6a (D51) the header has the store emblem beside the store name (a decorative background span, not an image), and the head has a `meta_description` block and the tab icon and touch icon links. |
| `partials/` | `call_bar.html` EXISTS: the bar fixed to the bottom of the screen on phones. The message buttons are not a partial, they live in `pages/contact.html` (task 3). PLANNED: form field, messages. |
| `catalog/` | `product_list.html` (task 3), `product_detail.html` and `product_not_found.html` (task 4) EXIST. |
| `consultations/` | `form.html` and `thank_you.html` EXIST (phase 3, task 1); neither shows anything about the notification (D42). PLANNED: staff inbox. |
| `pages/` | `home.html` EXISTS as the real home page (phase 4, task 2, D45): a one-line pitch and four cards linking to the products, experts, consultation and contact pages, plus, once an article is published, a full-width articles card under them (`tests/test_home_articles_card.py`). It empties `base.html`'s `nav` block, so the header menu is hidden on this page only. `experts.html` and `contact.html` EXIST (phase 3, task 3, D43). No FAQ template is planned. |
| `articles/` | `article_list.html`, `article_detail.html` and `article_not_found.html` EXIST (phase 4, task 3, D46). |
| `staff_panel/` | `stock.html` (the page: search box, count, list, empty state; it empties the `nav` block and is `noindex`) and `_row.html` (one product row, used by the page and sent alone to the script after a tap) EXIST (phase 4, task 4, D47). |
| `404.html` | EXISTS (phase 4, task 5, D49). Extends `base.html`, so it has the menu, the call bar and the site settings. A card with a leaf icon, a message, the tracked call button (from 48rem up, phones have the bar; the header's own call button is left off this page) and quiet links to the products and the home page. Found by Django by name, with `DEBUG` off. |
| `500.html` | EXISTS (phase 4, task 5, D49). Standalone: extends nothing, no context variables, no queries, no tracked link, no reversed address. The typed-in store number as a plain `tel:` link (edit it here when the number changes), a try-again link, a home link, the same leaf; `site.css` linked for the font and an inline style element for the critical look. Django renders it with no context. |

## 7. `static/`

Files we ship ourselves. Nothing is loaded from other websites.

| Path | Purpose |
|---|---|
| `static/css/` | EXISTS. `input.css` is the Tailwind input (theme, the two `@font-face` rules, only `templates/` scanned). `site.css` is the built, minified result and **is committed** (D36), so nothing needs to build it on the server. Rebuild with `python scripts/tailwind.py build`. |
| `static/js/` | EXISTS. `header.js` (phase 4, task 4b, D48): plain ES5 that hides the sticky header when the visitor scrolls down and shows it when they scroll up a little; the header works without it. `stock.js` (phase 4, task 4, D47): plain ES5 that sends the stock page's button forms in the background and swaps in the row the server returns; the page works without it. Button tap counting (D44) needed no script: it is a server-side redirect. |
| `static/fonts/` | EXISTS. `Vazirmatn-Regular.woff2` and `Vazirmatn-Bold.woff2`, cut down by `scripts/subset_fonts.py` (D37), and `OFL.txt`, the font's license, which has to stay with them. |
| `static/img/` | EXISTS (phase 4, task 6a, D51). `logo-emblem.webp` (the header emblem), `favicon-32.png` (transparent) and `apple-touch-icon.png` (opaque white), all cut from the supplied logo PNG. The full logo with the store name is not used yet. The map image is not here: it is uploaded through the admin and lands in `media/map/` (D43). |

## 8. `media/` (not in Git)

Files uploaded through the admin: product photos (`products/`), expert photos (`experts/`), article images, and the store's map screenshot (`map/`, since task 3). Kept out of Git and included in the daily backup. Served by Nginx in production.

## 9. `tests/`

Most tests live next to their app in `apps/<app>/tests/`. This top-level folder is for tests that cross apps. Run everything with `pytest` from the repository root. `pytest.ini` points it at `apps/` for now, and `tests/` is added to `testpaths` when it exists.

| Path | Purpose |
|---|---|
| `tests/e2e/` | PLANNED. Playwright smoke tests with a mobile viewport. |

## 10. `docker/`

| Path | Purpose |
|---|---|
| `docker/Dockerfile` | PLANNED. Builds the Django image. |
| `docker/nginx/` | PLANNED. Nginx configuration. |
| `compose.yml` | EXISTS, at the repository root. Local development stack: PostgreSQL 17 only (D21, D26), bound to localhost with a health check and a named data volume. Django runs outside it. |
| `compose.prod.yml` | PLANNED. Production and staging stack. |

Hosting is undecided (D4), so production details here wait for that decision.

## 11. `scripts/`

Small scripts, kept simple. They are Python where they have to run on Windows too.

| Path | Purpose |
|---|---|
| `scripts/tailwind.py` | EXISTS (D36). Downloads the pinned Tailwind program into `.tools/` after checking its checksum (`install`), then builds (`build`) or watches (`watch`) the stylesheet. |
| `scripts/subset_fonts.py` | EXISTS (D37). One-time step that cuts Vazirmatn down to the characters the site uses. Reproduces the committed font files byte for byte. |
| `scripts/deploy.sh` | PLANNED. Pull, migrate, collect static files, restart. |
| `scripts/backup.sh` | PLANNED. Daily database dump and media copy to storage off the web server. |
| `scripts/restore.sh` | PLANNED. Restore from a backup. Tested once before launch. |

## 12. `docs/`

Written alongside the code, not before it.

| Path | Purpose |
|---|---|
| `docs/CLAUDE.md` | EXISTS. Current state, decisions, constraints, open questions and next steps. The first thing to read in any new conversation. Updated with every task. |
| `docs/ARCHITECTURE.md` | EXISTS. Stack, components, data model, flows, security, deployment, and which parts are confirmed, planned or open. |
| `docs/PROJECT_STRUCTURE.md` | EXISTS. This file. |
| `docs/DECISIONS.md` | EXISTS. Log of approved decisions (D-numbers) and their outcome. |
| `docs/AGRICULTURAL_PHARMACY_REQUIREMENTS.md` | EXISTS. Round 1 requirements: the questions and the father's answers, matched. |
| `docs/REQUIREMENTS_ROUND_3_UPDATE.md` | EXISTS. Round 3 requirements. The newest round wins where they differ. |
| `docs/DATA_MODEL.md` | PLANNED. Final field-by-field model. |
| `docs/DEPLOYMENT.md` | PLANNED. Server setup, deploy, rollback, backup and restore. |
| `docs/ADMIN_GUIDE_FA.md` | PLANNED. Persian guide with screenshots for Habibollah: stock toggle, adding a product, handling requests. |
| `docs/CONTENT_GUIDE.md` | PLANNED. Field-by-field rules for entering products, and photo tips. |

The three project documents (`CLAUDE.md`, `ARCHITECTURE.md`, `PROJECT_STRUCTURE.md`) were first delivered at the repository root. Moeid moved them into `docs/`, and that is where they live now.

## 13. Changes from the approved plan

Small refinements made while writing these documents. None changes the agreed scope. Moeid can veto any of them.

- The `requests` app is named `consultations`, so it is not confused with the well-known `requests` HTTP library.
- The `staff` app is named `staff_panel`, so it is not confused with Django's `is_staff` flag.
- A `core` app was added to hold site settings, Persian text helpers, the Jalali filter and button counting. In the plan these had no home.
- `CLAUDE.md`, `ARCHITECTURE.md` and `PROJECT_STRUCTURE.md` live in `docs/`, together with `DECISIONS.md` and the requirements documents.
- The `locale/` folder from the plan is left out: Persian strings sit directly in templates and model labels, no gettext (D20).

## 14. Rules for keeping this file accurate

- When a task creates a path, change its tag from PLANNED to EXISTS in the same patch.
- If a planned path is dropped or renamed, update this file and `CLAUDE.md` in the same patch.
- Do not describe a file as existing unless it is in `main`.