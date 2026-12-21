# Architecture

Last reviewed: 2026-12-20
Implementation baseline: `main` at `6c28b04`, after PR #24 merged on 2026-12-20. PRs #23 and #24 added isolated browser QA infrastructure without changing production behavior.

Status labels: **CONFIRMED** means an agreed requirement or decision; **IMPLEMENTED** means present in the reviewed `main` baseline; **PLANNED** means part of the intended work but not built; **OPEN** means awaiting a decision or external information.

## 1. Product and system goals

The website supports a plant-protection pharmacy in Gonbad-e Kavus, Golestan. Its purpose is to help farmers and orchardists discover products, understand the store's expertise, and contact the store easily. Orders and prices are handled by phone.

The site is a catalog and consultation service, not an online shop. It has no public prices, cart, online payment, customer accounts or order history. Product stock is represented only as available or unavailable. The experience is Persian and right-to-left, mobile-first, and designed for visitors who may have weak mobile connectivity.

| User | Main tasks | Typical device |
|---|---|---|
| Customer | Browse/search products, call, message, ask an expert or request a farm visit | Android phone; sometimes slow connection |
| Habibollah (staff) | Update availability, edit products, handle consultation requests | Phone |
| Moeid (developer) | Maintain and administer the project | Laptop |

## 2. Technology and operating model

| Area | Choice | State / reference |
|---|---|---|
| Backend | Python 3.13 or newer; Django 5.2 | In use (D18, D50) |
| Database | PostgreSQL 17 | Local Compose setup; production version subject to hosting (D4, D26) |
| Rendering | Server-rendered Django templates; no SPA | In use (D1) |
| Frontend | Tailwind CSS, RTL, mobile-first; small vanilla JS enhancements | In use (D1, D36) |
| Typography | Self-hosted, subsetted Vazirmatn, regular and bold | In use (D37) |
| Image processing | Pillow 13, WebP output, metadata removal | In use (D31, D50); see `../features/CATALOG.md` |
| Admin | Django admin plus a custom mobile stock page | In use (D2, D47) |
| Notifications | Store's Telegram bot after request persistence | In use (D42) |
| Settings/secrets | Environment variables via django-environ; optional local `.env` | In use (D25) |
| Tests | pytest, pytest-django and optional Playwright | Backend suite and isolated Chromium/Firefox browser suite in use |
| Local development | Django in a virtual environment; PostgreSQL in Docker Compose | In use (D21) |
| Production web tier | Nginx + Gunicorn + Django + PostgreSQL | Planned; hosting/domain open (D4) |

The project is a single Django monolith split into small applications. There is no task queue. A consultation request is saved before the notifier runs, so a notification failure does not lose the request; the admin inbox remains the source of truth.

## 3. Request and data flow overview

```text
Customer / staff browser
        |
        v
 Django URL routing and server-rendered views
        |
        +---------------------> Django templates + static CSS/JS
        |
        v
 PostgreSQL <--------------> Django models and admin
        |
        +---- saved consultation ----> Telegram notification adapter

Production (planned): browser -> Nginx/HTTPS -> Gunicorn/Django -> PostgreSQL
                                  Nginx serves static and uploaded media
```

No third-party scripts, fonts or remote image services are required by the public pages. Uploaded images are processed and stored locally.

## 4. Django applications

### `apps/core`

Shared project functionality:

- `SiteSettings`: one admin-managed row for store identity, address, hours, shared phone, messaging links, map links and the uploaded map image. Legacy farm-visit fee fields remain off; the fee is not shown on the public site.
- Persian text and digit normalization, Iranian phone normalization, and Jalali/Gregorian conversion and formatting.
- `WebPImageField` and the Pillow image pipeline used by product, expert, article and map uploads.
- `ClickEvent` and a redirect-through view/template tag for call and messaging tap counts (D44). The counter stores event kind, source page and timestamp, not customer identity.
- The DEBUG-only `seed_sample_data` command for clearly marked sample records.

### `apps/catalog`

Owns `ProductType`, `Crop`, `Pest`, `Product`, and `ProductImage`; the admin; Persian-aware search; product-list and product-detail views. The current product fields, partial dates, gallery, migrations and UX are documented in [`../features/CATALOG.md`](../features/CATALOG.md).

### `apps/consultations`

Owns `ConsultationRequest`, the public question and farm-visit forms, validation/rate limiting, thank-you flow, staff admin inbox and Telegram notification adapter. An expert question can carry one optional product relation (D53); farm-visit requests cannot. Details are in [`../features/CONSULTATIONS.md`](../features/CONSULTATIONS.md).

### `apps/pages`

Owns `Expert` and `FaqItem` models and serves the home, experts and contact/location pages. `FaqItem` remains in the code/admin, but no public FAQ page is planned. The contact page exposes the available call and message links and map information.

### `apps/articles`

Owns seasonal `Article` content and serves the article list/detail pages. Drafts are not public. The menu and home-page article entry appear only once at least one article is published (D11, D34, D46).

### `apps/staff_panel`

Provides the phone-oriented `/staff/stock/` page. Access requires login, staff status and the `catalog.change_product` permission. It reuses public catalog search and changes only the availability state. It has no models of its own (D47).

## 5. Data model overview

The full product field and image behavior is maintained in [`../features/CATALOG.md`](../features/CATALOG.md); the request flow is maintained in [`../features/CONSULTATIONS.md`](../features/CONSULTATIONS.md).

Principal models:

- **ProductType, Crop, Pest:** editable catalog reference lists. Names are normalized for comparison; slugs are stable; crops and pests have alternate names for search. `Pest` also covers diseases and weeds (D27).
- **Product:** product identity, required manufacturer and country of origin, optional importer, optional usage/composition/dosage/timing, availability, full and partial production/expiry dates, and the related image collection. No price or quantity is stored. D52 amends the original importer and expiry assumptions in D28/D29.
- **ProductImage:** ordered images related to a product, up to six. Lowest order is primary (D54).
- **ConsultationRequest:** kind, customer name and phone, message/address fields, optional crop, status, timestamps and notification outcome. It may have an optional `Product` relation for expert questions only (D53); deleting the product leaves the request intact.
- **Expert:** name and degree plus optional role, experience, specialty and photo. Empty optional fields are not shown; the two profiles use different optional fields as described above.
- **FaqItem:** question, answer and order; no public FAQ page is planned.
- **Article:** seasonal article text, optional cover image, publication state and Jalali publication date.
- **SiteSettings:** singleton-like site/contact/map/notification configuration.
- **ClickEvent:** call/message event kind, originating page and timestamp; no personal data.

There is intentionally no price, product quantity, per-batch inventory, customer account, order or payment model.

## 6. Important request flows

**Product discovery:** `/products/` filters by product type or performs Persian-aware search. The product detail page shows product facts and availability. Unavailable products remain visible. Product-list cards use the primary gallery image.

**Price and ordering:** the product page's primary action is a tracked call-to-ask-the-price link. No price is displayed or inferred.

**Product advice:** the distinct expert-question action opens the consultation form with product context. The server resolves the ID and attaches the relation; it is not accepted as a customer-editable posted field. A general question may omit product context.

**Farm visit:** a separate consultation kind requires a village/address. It cannot inherit product context. Visit fee is not displayed; it depends on the farm and is discussed after contact.

**Consultation notification:** validate and save the request first, then attempt Telegram notification and store the result. Notification failure does not remove the saved request or block the customer's confirmation.

**Stock update:** authorized staff use `/staff/stock/` to search products and set availability. The form works without JavaScript; a small script improves the interaction.

**New shipment:** staff enter the level of production/expiry date precision actually printed on the package. Full dates are entered in Jalali in the admin; package year/month-only values are Gregorian. See the date rules in `../features/CATALOG.md`.

## 7. Search

The public product search is implemented in `apps/catalog/search.py` (D38). It normalizes text at query time and requires every query word to match somewhere. Results rank trade/generic names above usage, then crop/pest names and their alternate names. `Product` does not store a single search key because the query spans several fields and relationships. Composition is intentionally excluded from search; changing that scope requires a separate decision.

The staff stock page reuses the public search. Search normalization handles Persian/Arabic letter variants, digits, zero-width non-joiner and alef forms while preserving the original stored/displayed spelling.

## 8. Frontend and accessibility

- Persian UI, `lang="fa"`, `dir="rtl"`; use logical start/end layout utilities.
- Mobile-first, touch-friendly controls and a persistent call bar on phones.
- The header hides on scroll down and returns on scroll up; without the script it remains visible (D48).
- Product detail behavior, gallery viewer, responsive ordering and progressive enhancement are specified in `../features/CATALOG.md`.
- JavaScript is limited to focused enhancements; core navigation/forms/actions retain server-side or ordinary-link fallbacks.
- Vazirmatn is self-hosted. No remote font or analytics script is loaded.

## 9. Notifications

The store's own Telegram bot is the implemented notification channel (D42). Bot credentials and chat ID come from environment settings. The request is committed before the notification attempt. The result is recorded as sent, failed or not attempted, with a reason that must not contain the bot token. The customer's successful form submission must not depend on Telegram being reachable.

## 10. Security and privacy

- Customer phone numbers are visible to logged-in staff only and are excluded from model string representations and logs.
- Consultation forms use a honeypot, Iranian mobile validation, field limits and a per-visitor submission limit (D12, D41). Behind Nginx, the configured client-IP header must be overwritten by the proxy, not trusted as a visitor-supplied value.
- Product context is resolved server-side from the query string and never trusted from a customer-posted product ID (D53).
- Image uploads are accepted only from authorized staff/admin paths; the application image pipeline allows JPEG, PNG and WebP, applies orientation, removes metadata and writes WebP variants (D31, D50).
- Secrets are supplied through environment variables and are never committed.
- The standalone 500 page intentionally avoids database queries and settings access; its phone number is manually synchronized with the site setting (D49).
- The repository's disclosure instructions are in the root [`../../SECURITY.md`](../../SECURITY.md).

## 11. Performance approach

The target is a usable site on a weak mobile connection.

- Product images use a main WebP variant (800 px max long side, target 50 KB) and a thumbnail (320 px, target 12 KB). These are existing D31 targets, not a measured guarantee for every uploaded image. Gallery storage and lazy loading are described in `../features/CATALOG.md`.
- Product queries use `select_related`/`prefetch_related` to avoid per-row query growth.
- Fonts are self-hosted and subsetted; CSS is built from templates and committed.
- JavaScript is first-party, page-specific where practical, and has no external runtime dependencies.
- The current committed bundle inventory and repeatable browser-emulated measurements are documented in `../development/PERFORMANCE_AUDIT.md`. CI measurements use a synthetic catalog and Django's development server; they are comparative evidence, not field data or production TTFB.
- Do not add application caching or relax asset quality limits without measurement. Final user-experience budgets require a real Android device and a deployed staging environment.

## 12. Testing and verification

The project uses pytest and pytest-django for backend and integration coverage. An optional Playwright suite under `tests/e2e/` verifies browser-only behavior: responsive overflow, the product gallery, product-aware consultation submission, header scroll/focus behavior, and staff stock updates with and without JavaScript. It is separate from the normal `pytest` command.

Historical local verification on the PR #19 application baseline (2026-12-18):

- `pytest`: **1,081 passed**.
- `pytest apps/catalog/tests/test_product_gallery.py -q`: **5 passed**.
- `python manage.py check`: no issues.
- `python manage.py makemigrations --check --dry-run`: no changes detected.

These are historical local results, not the current main-branch test count and not a claim that GitHub Actions ran. Post-merge CI for `6c28b04` passed the Python 3.13 and 3.14 backend jobs and the Chromium and Firefox browser jobs. The browser workflow uses a separate PostgreSQL database through `config.settings.e2e`, requires an explicit `*_e2e` database, writes uploads to `.e2e-media/` and disables Telegram credentials. The Playwright runner drives a separately running Django server and does not use pytest-django database fixtures. See [`../development/BROWSER_TESTING.md`](../development/BROWSER_TESTING.md) for the local workflow and [`../development/PERFORMANCE_AUDIT.md`](../development/PERFORMANCE_AUDIT.md) for performance measurements. Phase 4 task 6c remains unimplemented pending source materials; see [`../planning/ROADMAP.md`](../planning/ROADMAP.md).

## 13. Deployment

Production deployment is not complete. Hosting/domain choice is parked under D4. The intended architecture is Nginx + Gunicorn/Django + PostgreSQL, with a staging copy for staff trial, daily off-server database/media backups and a tested restore (D17).

Nginx must:

- terminate HTTPS and serve `/static/` and `/media/` efficiently;
- set the real client-IP header used by consultation rate limiting, overwriting any incoming value;
- allow image uploads of at least 10 MB;
- gzip HTML;
- provide an error page for 502/504 responses that never reach Django.

The committed Tailwind output means deployment does not need Node.js or the Tailwind executable. Deployment, backups, restore and hosting specifics remain planned/open; see D4 and the roadmap.

## 14. Explicitly out of scope

- Public product prices, online ordering, cart, online payment and customer accounts.
- Quantity or per-batch inventory management.
- Multiple languages.
- Third-party fonts, image services or public analytics scripts.
- A public FAQ page unless the owner changes the decision.

## 15. Decision source

[`DECISIONS.md`](DECISIONS.md) is the authoritative decision log. This architecture document does not maintain a second D-number status index.
