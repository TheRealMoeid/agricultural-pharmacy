# Project structure

Last reviewed: 2026-12-22
Application baseline: `067d230` (PR #26 merged on 2026-12-21; source commit `46a771e`, consultation-form CLS fix and recorded performance evidence).
Documentation baseline: `main` at `067d230`. The unmerged 04B local Android validation additions are mapped below from `phase5/04b-android-validation`.

Use [`../project/ARCHITECTURE.md`](../project/ARCHITECTURE.md) for component responsibilities and [`../INDEX.md`](../INDEX.md) for the documentation hierarchy.

## 1. Repository overview

```text
agricultural-pharmacy/
├── .github/
│   └── workflows/
│       ├── ci.yml
│       ├── browser-e2e.yml
│       └── performance-audit.yml
├── README.md
├── CHANGELOG.md
├── SECURITY.md
├── .gitignore
├── .gitattributes
├── .env.example
├── compose.yml
├── manage.py
├── pytest.ini
├── requirements/
├── config/
│   └── settings/
│       ├── e2e.py     # isolated browser/performance test settings
│       └── lan.py     # guarded private-LAN Android validation profile
├── apps/
│   ├── core/
│   ├── catalog/
│   ├── consultations/
│   ├── pages/
│   ├── articles/
│   └── staff_panel/
├── templates/
├── static/
├── scripts/
│   ├── tailwind.py
│   ├── subset_fonts.py
│   └── performance_audit.py
├── tests/
│   └── e2e/                # optional Playwright browser tests
├── media/                 # uploaded files; not committed to Git
└── docs/
    ├── CLAUDE.md
    ├── INDEX.md
    ├── project/
    ├── development/
    ├── features/
    ├── planning/
    └── requirements/
```

The tree is a useful map, not an exhaustive listing of every package initializer or test fixture. Feature-specific paths are described in the relevant feature documents.

## 2. Repository root

| Path | Purpose / state |
|---|---|
| `README.md` | Project introduction, local setup, run commands, tests and documentation entry point. |
| `.github/workflows/ci.yml` | GitHub Actions baseline CI: Python 3.13/3.14, PostgreSQL 17, migrations, Django checks and full pytest suite. |
| `CHANGELOG.md` | Historical delivery notes. Entries under `Unreleased` describe changes not yet included in a merged delivery to `main`. |
| `SECURITY.md` | Supported-version policy and private vulnerability reporting. |
| `.gitignore` | Excludes virtual environments, `.env`, uploaded `media/`, caches, local artifacts and generated files that should not be committed. |
| `.gitattributes` | Enforces LF line endings (D24). |
| `.env.example` | Safe template for environment variables; real secrets stay local/out of Git. |
| `compose.yml` | Local PostgreSQL 17 service; Django runs in the local virtual environment. |
| `manage.py` | Django management entry point. |
| `pytest.ini` | pytest/pytest-django configuration and test discovery. |

## 3. Dependencies and configuration

### `requirements/`

- `base.txt` — runtime dependencies including Django, django-environ, PostgreSQL driver and Pillow.
- `dev.txt` — base dependencies plus pytest, pytest-django and font tooling used by development scripts/tests.
- `e2e.txt` — optional Playwright and pytest-playwright dependencies for browser and performance audits.
- `prod.txt` — PLANNED production-only dependencies such as Gunicorn, to be added with deployment work.

### `config/`

- `settings/base.py` — shared apps, middleware, templates, locale/time zone, static/media configuration and environment-driven settings.
- `settings/dev.py` — local debug/development defaults.
- `settings/prod.py` — production security and required environment configuration.
- `settings/e2e.py` — isolated browser/performance test settings; requires a dedicated PostgreSQL database ending in `_e2e`.
- `settings/lan.py` — guarded local-network Android validation profile derived from E2E settings; requires one explicit RFC1918 IPv4 host and a local `_e2e` PostgreSQL database, keeps `.e2e-media/` and blank Telegram credentials, forces `DEBUG=True` for local serving and generates a fresh throwaway secret key.
- `urls.py` — project URL routing, including app routes, click tracking, articles, favicon redirect and DEBUG-only error previews.
- `wsgi.py` / `asgi.py` — application server entry points.

## 4. Django applications

### `apps/core/`

Shared functionality used across the site:

- `models.py` — `SiteSettings` and `ClickEvent`.
- `admin.py` — one-row site settings administration and read-only click-event list.
- `views.py` / `urls.py` — tracked click redirect endpoint.
- `phone.py` — Iranian phone-number normalization and derived formats.
- `text.py` — Persian letter/text/digit normalization.
- `constants.py` — names shared by the isolated browser and performance fixture commands.
- `jalali.py` / `forms.py` — Jalali/Gregorian conversion and Jalali admin date field.
- `images.py` / `fields.py` — upload validation, image processing and `WebPImageField`.
- `templatetags/persian.py` — Persian digit and Jalali date filters.
- `templatetags/clicks.py` — tracked call/message URL template tag.
- `management/commands/seed_sample_data.py` — DEBUG-only, clearly marked sample data loader/remover.
- `management/commands/prepare_browser_e2e.py` — guarded fake fixtures and a test-only staff account for the isolated E2E database.
- `management/commands/prepare_performance_e2e.py` — extends the isolated dataset to at least 200 synthetic products and ensures every product has a processed image at a unique URL, using twelve deterministic source variants.
- `tests/` — unit and integration coverage for helpers, settings, images, static assets, click tracking, the performance fixture safety guard and the local-network validation profile's host, database and secret isolation.

### `apps/catalog/`

- `models.py` — `ProductType`, `Crop`, `Pest`, `Product` and `ProductImage`.
- `admin.py` — reference data/product admin and stacked image inline with order, previews and image limit.
- `search.py` — Persian-aware catalog search.
- `views.py` / `urls.py` — product list/detail and friendly product not-found page.
- `migrations/` — includes `0005_real_product_data`, `0006_product_image_gallery` and `0007_product_expiry_month_product_production_month_and_more` after the earlier catalog migrations.
- `tests/` — model/admin/date/image/gallery/migration/search/list/detail tests.

The field rules, partial dates, image storage and page UX are maintained in [`../features/CATALOG.md`](../features/CATALOG.md), not duplicated here.

### `apps/consultations/`

- `models.py` — `ConsultationRequest`, including optional product context for expert questions.
- `forms.py` — question and farm-visit ModelForm behavior.
- `views.py` / `urls.py` — form, product resolution, save/notify redirect and thank-you view.
- `ratelimit.py` — visitor IP selection and cache-based submission limit.
- `notifications.py` — Telegram message formatting and API request.
- `admin.py` — staff inbox, status actions and request/product search.
- `tests/` — model, admin, forms, views, rate limit and notifications.

See [`../features/CONSULTATIONS.md`](../features/CONSULTATIONS.md) for data and trust-boundary details.

### `apps/pages/`

- `models.py` — `Expert` and `FaqItem`.
- `admin.py` — expert and FAQ item administration.
- `views.py` / `urls.py` — home, experts and contact/location pages.
- `tests/` — page rendering, header, navigation and query behavior.

`FaqItem` remains in the model/admin but there is no public FAQ page under the current decision.

### `apps/articles/`

- `models.py` / `admin.py` — seasonal articles and publication controls.
- `views.py` / `urls.py` — public article list and detail pages.
- Context processor — hides article navigation until at least one article is published.
- `tests/` — model/admin and public article behavior.

### `apps/staff_panel/`

- `views.py` / `urls.py` — mobile stock page and availability endpoint.
- `templates/staff_panel/` — stock list and row fragment.
- `tests/` — authorization, search, update, CSRF, no-JavaScript and query behavior.

This app has no model or migrations of its own.

## 5. Templates

The project templates are Persian and RTL.

- `templates/base.html` — shared page shell, header, navigation, call bar, footer, emblem, metadata and icons.
- `templates/partials/call_bar.html` — fixed mobile call bar.
- `templates/catalog/` — product list, product detail and catalog not-found page.
- `templates/consultations/` — question/farm-visit form and thank-you page.
- `templates/pages/` — home, experts and contact/location pages.
- `templates/articles/` — article list, article detail and article not-found page.
- `templates/staff_panel/` — stock page and row fragment.
- `templates/404.html`, `templates/500.html` — site error pages; the 500 page is standalone and avoids database/context access.

## 6. Static assets and uploaded media

### `static/`

- `static/css/input.css` — Tailwind source and shared CSS additions.
- `static/css/site.css` — generated stylesheet, committed to the repository; rebuild with `python scripts/tailwind.py build` after relevant template/style changes.
- `static/fonts/` — subsetted self-hosted Vazirmatn regular/bold and license.
- `static/img/` — store emblem, favicon and Apple touch icon.
- `static/js/header.js` — progressive header hide/show behavior.
- `static/js/stock.js` — asynchronous stock-row update enhancement.
- `static/js/product-call-bar.js` — product-page call-bar behavior.
- `static/js/product-gallery.js` — image viewer enhancement.

### `media/`

Uploaded product, expert, article and map images live under `media/` and are not committed to Git. Backups must include media. Product gallery image processing and storage are described in `../features/CATALOG.md`.

## 7. Scripts

- `scripts/tailwind.py` — installs/checks the pinned standalone Tailwind executable and supports build/watch.
- `scripts/subset_fonts.py` — generates the committed subsetted font files.
- `scripts/performance_audit.py` — collects mobile Chromium metrics under repeatable network and CPU emulation; writes JSON and Markdown reports.
- Deployment, backup and restore scripts remain planned unless their files are confirmed in the checkout.

## 8. Continuous integration and browser testing

### Continuous integration

`.github/workflows/ci.yml` runs for pull requests targeting `main`, pushes to `main`, and manual dispatch. It tests Python 3.13 and 3.14 against PostgreSQL 17, installs `requirements/dev.txt`, applies database migrations, runs Django system checks, checks for missing model migrations, and runs the full pytest suite. Post-merge CI for `main` commit `067d230` passed both Python backend matrix jobs; post-merge Browser E2E and Performance Audit runs also passed. CodeQL and language-analysis checks passed on PR #26. Check GitHub Actions for the latest results when diagnosing current CI status.

### Browser E2E

The optional `tests/e2e/` suite is run explicitly, separate from the backend `pytest` suite. It covers the product gallery, product-aware consultation submission, header scroll/focus behavior, and staff stock updates with and without JavaScript. The browser workflow runs Chromium and Firefox against a disposable PostgreSQL database. `config.settings.e2e` requires a database name ending in `_e2e`, writes generated images to `.e2e-media/`, and disables Telegram credentials. The fixture command is available only under that settings profile.

See [`BROWSER_TESTING.md`](BROWSER_TESTING.md) for local setup and cleanup.

### Performance audit

The optional `.github/workflows/performance-audit.yml` workflow runs `scripts/performance_audit.py` against the dedicated E2E database and at least 200 synthetic products. It uploads the raw JSON and Markdown report. `prepare_performance_e2e` is restricted to the same `config.settings.e2e` safety boundary. See [`PERFORMANCE_AUDIT.md`](PERFORMANCE_AUDIT.md) for methodology and interpretation limits.

### Physical Android validation

`config.settings.lan` extends the E2E safety profile with one explicit RFC1918 LAN host and a fresh throwaway secret key for a temporary private-network Android session. It requires a local PostgreSQL database whose name ends in `_e2e`, preserves `.e2e-media/` and blank Telegram credentials, and keeps `DEBUG=True` for local static/media serving. The procedure covers fixture preparation, deactivation of the fixture staff account, an address-scoped temporary Windows Firewall rule, the physical test workload and cleanup. No physical-device session has been recorded yet. See [`ANDROID_VALIDATION.md`](ANDROID_VALIDATION.md).

### Planned infrastructure

The following items remain planned, not part of the current application baseline:

- `docker/Dockerfile` and `docker/nginx/` — production container and Nginx configuration.
- `compose.prod.yml` — production/staging services.
- `scripts/deploy.sh`, `scripts/backup.sh` and `scripts/restore.sh` — deployment and backup/restore automation.

The hosting/domain choice remains open (D4).

## 9. Tests and verification

Tests primarily live under `apps/<app>/tests/`. Run the repository suite from the root with `pytest`; keep test claims scoped to the commands actually run. The PR #19 application baseline passed 1,081 tests locally on 2026-12-18; focused product-gallery tests passed 5. On the 04B branch, local verification on 2026-12-22 passed the full backend suite (1,141 tests, including 40 focused LAN-profile safety tests), reported no issues from `manage.py check`, and reported no changes from `makemigrations --check --dry-run`. The GitHub Actions workflow added in PR #20 runs the full suite against PostgreSQL 17 on Python 3.13 and 3.14. Both matrix jobs passed on the current `main` merge commit `067d230`; post-merge Browser E2E and Performance Audit runs also passed. See [`../planning/ROADMAP.md`](../planning/ROADMAP.md).

## 10. Documentation paths

| Path | Responsibility |
|---|---|
| `docs/CLAUDE.md` | AI coding-agent rules and documentation navigation. |
| `docs/INDEX.md` | Documentation tree, authoritative sources and reading paths. |
| `docs/project/ARCHITECTURE.md` | System architecture. |
| `docs/project/DECISIONS.md` | Decision log. |
| `docs/development/PROJECT_STRUCTURE.md` | This codebase map. |
| `docs/development/PERFORMANCE_AUDIT.md` | Automated performance audit methodology, baseline/post-fix evidence and real-device/staging limitations. |
| `docs/development/ANDROID_VALIDATION.md` | Private-LAN Android validation setup, test workload, evidence format and cleanup. |
| `docs/features/CATALOG.md` | Product/catalog feature details. |
| `docs/features/CONSULTATIONS.md` | Consultation and notification details. |
| `docs/planning/ROADMAP.md` | Phase/task progress and next steps. |
| `docs/requirements/ROUND_1.md` | Original Round 1 matched questions and answers, restored from Git history. |
| `docs/requirements/CLIENT_INPUTS.md` | Preserved client input from Round 3. |

## 11. Maintenance rules

- Update this map when a path is added, removed or moved.
- Mark a file as present only after checking the relevant branch/working tree.
- Do not describe branch-only files as part of `main` until the merge is verified.
- Keep detailed feature behavior in the feature documents; this file is a locator, not a second architecture or roadmap document.
