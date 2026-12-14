# ARCHITECTURE.md

Architecture of the agricultural pharmacy website. This document describes what was agreed in the technical plan and says clearly which parts are settled, which are planned detail, and which are still open. Where a component is partly built, its section says what exists.

Last updated: 2026-12-14 (phase 4, task 6b: product fields, D52)

Status tags:

- **CONFIRMED**: Moeid approved it.
- **PLANNED**: inside the approved scope, details may still change when we get to it.
- **OPEN**: undecided. Do not build around it without asking.

---

## 1. Goals and shape of the system

The site exists to help a plant-protection pharmacy in Gonbad-e Kavus sell more. Sales happen by phone, so the site's job is to show what the store carries, show who the experts are, and make calling or messaging the store as easy as possible. **[CONFIRMED]**

What it is not: a shop. No prices, no cart, no payment, no customer accounts. **[CONFIRMED]**

Who uses it:

| User | What they do | Device |
|---|---|---|
| Customer (farmer, orchardist) | Browse products, search by crop or pest, call, message, send a question or a farm-visit request | Mostly mid-range Android phones, often a slow connection |
| Habibollah (staff) | Flip products between available and unavailable, edit products, answer requests | His phone |
| Moeid (developer, superuser) | Everything, including deployment | Laptop |

## 2. Technology stack

| Layer | Choice | Status |
|---|---|---|
| Language and framework | Python, Django | CONFIRMED (D1) |
| Database | PostgreSQL 17, in development and in production | CONFIRMED (D1, D26). The production version depends on hosting (D4) |
| Rendering | Server-rendered Django templates, no single-page app | CONFIRMED (D1) |
| Styling | Tailwind CSS, RTL, mobile first | CONFIRMED (D1) |
| Interactivity | Small amount of vanilla JS or HTMX | CONFIRMED (D1) |
| Font | Vazirmatn, self-hosted, cut down, two weights | CONFIRMED (D37) |
| Admin | Django admin plus a custom mobile stock page | CONFIRMED (D2) |
| Images | Pillow 13 (`Pillow>=13.0.0,<14`): checked, resized and converted to WebP on upload; only JPEG, PNG and WebP are opened | CONFIRMED (D31, D50) |
| Web server | Nginx in front of Gunicorn | PLANNED |
| Packaging | Docker Compose (Nginx, Django/Gunicorn, PostgreSQL) | PLANNED |
| Python and Django versions | Python 3.13 or newer (development runs 3.14), Django 5.2 LTS. Move to newer versions when they are ready | CONFIRMED (D18, D50) |
| Dependency tooling | pip with `requirements/` files | CONFIRMED (D19) |
| Local development | Django in a virtualenv, PostgreSQL in Docker Compose | CONFIRMED (D21) |
| Testing | pytest with pytest-django. Browser smoke tests with Playwright come later | CONFIRMED (pytest is in place) |
| Settings and secrets | Environment variables read with django-environ, optional local `.env` file | CONFIRMED (D25) |
| Persian strings | Written directly in templates and model labels, no gettext | CONFIRMED (D20) |
| Tailwind build tooling | Standalone program (no Node.js), pinned version, built CSS committed | CONFIRMED (D36) |
| Hosting and domain | Not chosen | OPEN (D4), only blocks deployment |

Why this stack: Moeid knows Python best and will maintain the site alone. Django's admin, forms, migrations and auth cover most of what is needed. With 50 to 200 products there is no reason for anything heavier, and server-rendered pages stay light on slow mobile connections and work well for Persian search engines.

Deliberately left out at the start: Redis, task queues, a JavaScript framework, a CDN, third-party scripts and third-party fonts.

## 3. System overview

```
 Customer / Habibollah (browser)
              |
              v
        Nginx (HTTPS, static files, media files)
              |
              v
     Gunicorn + Django application
        |                |
        v                v
   PostgreSQL      Notification adapter ---> SMS | Telegram | WhatsApp
                   (channel not chosen yet, D3)

   Daily backup job: database dump + media ---> storage off the web server
```

It is one Django project (a monolith) split into small apps. Everything runs in one process group. There is no queue: when a request form is submitted, it is saved first and the notification is sent right after with a short timeout. A failed notification never loses the request, because the staff inbox is the source of truth.

## 4. Components and what each one is responsible for

All are **PLANNED** unless a section says part of it exists. App names refine the approved structure slightly (see PROJECT_STRUCTURE.md).

### `core`
Things used everywhere. **Built so far (phase 1, tasks 4, 5, 8 and 9):** the text helpers, the phone helpers, `SiteSettings` with its admin, the context processor, the Jalali/Gregorian date conversion (`jalali.py`) and the `JalaliDateField` form field (`forms.py`) used by the admin (D23), and the photo handling (`images.py`, `fields.py`): every new upload is checked and stored as two small WebP files, a main image and a thumbnail (D31). The rest is PLANNED.
- `SiteSettings`: a single row. It starts with the details the client confirmed (store name, address, hours, the shared number) and holds:
  - the shared phone number (D5), stored as 09XXXXXXXXX whatever way it was typed. The `tel:` link, the WhatsApp link (`wa.me`) and the display form are derived from it;
  - the Telegram username (the link is built from it) and the Rubika link, pasted as Rubika gives it, because its link format has not been verified. A button is shown only while its field is filled in;
  - the Google Maps link, and the name and link of one Iranian map app (D10). The static map image field is not built yet (it can reuse `WebPImageField`);
  - the notification channel (D3, default "none", meaning the staff inbox only);
  - the farm-visit fee text with its show/hide switch, off by default (D9).
- The admin shows the settings as one page: the list view redirects straight to the single row, and it cannot be deleted or duplicated.
- A context processor that makes those settings available in every template, so the sticky call bar always has the number.
- Persian text normalization helpers (`text.py`), used by search and by form validation.
- A template filter library, `templatetags/persian.py`: `persian_digits` (used for the result count on the list) and, built in task 4, `jalali_date` (`gregorian_to_jalali()` from `jalali.py`, formatted as `۱۴۰۴/۰۱/۰۱` for the product page's date lines).
- Iranian mobile number helpers (`phone.py`): accept any common way of typing a number, give back one canonical form, and derive the international and display forms.
- Jalali/Gregorian conversion (`jalali.py`, built in task 8): a hand-written port of the standard published algorithm, not a third-party package (D23, D30). Used today by `JalaliDateField` (`forms.py`) for admin entry and display; a template filter for public pages is still PLANNED, for when there are public pages to show dates on.
- Click counting for call and message buttons (D16). Mechanism OPEN.
- A development command, `seed_sample_data` (D35), that loads clearly fake sample data, marked "[نمونه]", and removes it again with `--clear`. It refuses to run unless DEBUG is on.

### `catalog`
Products and how people find them. **Built so far (phase 1, tasks 6 to 7, and phase 2, tasks 2 to 4):** `ProductType`, `Crop`, `Pest` and `Product`, each with an admin page, the public search (`search.py`, D38), the product list view and the product page (`views.py`, `urls.py`, D39, D40). Phase 2's catalog views are complete.
- Models: `Product`, `ProductType`, `Crop`, `Pest`.
- `Product` stores no search key of its own (see section 5); the public search built in phase 2 normalizes at query time instead.
- The three reference lists share one base: the name is cleaned on save, a stored comparison key (`normalize_for_search()` of the name) is unique, and the slug is made once from the name (D27). Crops and pests also have `search_keys()`, the set of keys the entry answers to, for the search work in phase 2.
- The admin search box on these lists uses the same normalization, so Habibollah finds an entry however he types it.
- Product list at `/products/` (built, D39): the type filter is a row of plain links (types that have products), the search box is a GET form, and both keep each other's state. The queryset is `select_related("product_type")`, ordered available first and then by trade name, filtered by type, and passed to `search()`. Unavailable products stay visible with a text badge. Cards use `photo.thumb_url` in a fixed square box with `loading="lazy"`. The number of queries does not depend on the number of products (a test guards it). No pagination: with 200 products the page is about 185 KB of HTML and about 7 KB gzipped.
- Product page at `/products/<str:slug>/` (built, D40; `<str:slug>` because slugs are Persian, not `<slug:slug>`). Shows trade and generic name, type, availability, the full-size photo or placeholder, usage/dosage/timing when filled in, manufacturer/importer/country, crops and pests, and each date line only when that date was entered (D7). The call-to-ask-the-price button matches the call bar's size and weight. A missing or mistyped slug renders a friendly Persian not-found page (still HTTP 404) instead of Django's bare one, keeping the call button in front of the customer. The list's cards link here, keeping the chosen type as `?from_type=<slug>` so the "back to products" link returns to the same filtered list. `select_related`/`prefetch_related` keep this to a fixed 5 queries regardless of how many crops or pests a product has.
- Persian-aware search (section 8): built, see `search.py` below.

### `consultations`
Everything a customer can send or ask. **Built so far (phase 1, task 11, and phase 3, tasks 1 and 2):** the `ConsultationRequest` model and its admin, which is the staff inbox (D33), the two public forms with the thank-you page (D41), and the Telegram notification adapter (D42).
- Model: `ConsultationRequest`, covering both "ask an expert" and "farm visit".
- Staff inbox (built): the admin list shows time (Jalali, store time), name, kind, a tap-to-call phone and status, with new requests first. Customer details are read-only; the status can be changed on the request page or with the two actions "رسیدگی شد" and "برگرداندن به جدید". Requests cannot be added from the admin.
- The two forms (built, D41): `/consultation/?kind=question` or `?kind=farm_visit`, one at a time, switched by plain links. A valid request is stored and the visitor is redirected to `/consultation/thank-you/`, so a refresh never sends it twice. Spam protection (D12): a honeypot field (a filled one gets the normal thank-you page and nothing is stored), Iranian mobile validation, and a limit of 5 submissions per visitor per hour. The limit is a small counter in Django's cache (`ratelimit.py`), not `django-ratelimit`, whose system check refuses every cache except memcached and Redis; it is per process, so with several Gunicorn workers the real limit is a few times higher. Past the limit the visitor gets HTTP 429, keeps what was typed and sees the call button. The farm-visit form says the fee depends on the farm and is told after the call; no fee is shown.
- Notification adapter (built, D42, section 9): `apps/consultations/notifications.py`. A saved request is turned into a Persian message and posted to the store's own Telegram bot; the result (sent, failed, or not attempted when no bot is configured) is stored in `notification_status` and `notification_detail`.

### `pages`
Mostly static content. **Built so far (phase 1, task 10):** the `Expert` and `FaqItem` models with their admin pages. The views and templates are PLANNED, for phase 2 and 4.
- Models: `Expert`, `FaqItem`. Both clean their text on save (as the catalog does) and refuse a required value that is only spaces.
- Expert photos use `WebPImageField` with their own numbers and no thumbnail (D32).
- Views: home, experts, contact and location, FAQ.
- The FAQ page exists only if there is at least one `FaqItem`; without questions from the client it is simply not linked.

### `articles`
Seasonal articles by the experts. **Built so far (phase 1, task 12, and phase 4, task 3):** the `Article` model and its admin, and the public pages: the list at `/articles/` (season chips, thumbnails, one query) and the article page at `/articles/<str:slug>/` (D46).
- Model: `Article` with one of four seasons, a plain-text body and an optional cover image (D34).
- `Article.objects.published()` gives the published articles, newest first. The section is built from the start but hidden from navigation until that returns something (D11).
- The header menu and the home page show a link only while a lazy `has_articles` context variable (`published().exists()`, `apps/articles/context_processors.py`) is true, which costs one query on pages that show the menu. A draft or missing slug gets a friendly 404 page with the call button (D46).
- Admin: a tick box in the list publishes an article; the date is typed in Jalali and filled in if left empty when publishing.

### `staff_panel`
The custom mobile page for Habibollah. **Built (phase 4, task 4, D47).**
- `/staff/stock/`: a searchable list of every product (the public search, D38), alphabetical, with one large available/unavailable button per row. No price, no quantity, no photos (D7).
- Access: logged in, `is_staff` and the `catalog.change_product` permission. Not logged in goes to the admin login (`LOGIN_URL = "admin:login"`) and back; staff without the permission get a 403.
- `POST /staff/stock/<pk>/availability/` takes the wanted state (`available` = 1 or 0), not a flip, writes only `is_available` and `updated_at`, and is CSRF protected.
- Works without JavaScript (the server redirects back to the same row, search kept). `static/js/stock.js` makes it faster: it posts the same form in the background and swaps in the one row the server returns.
- `noindex`, no public menu, no models of its own.

## 5. Data model

Planned fields. Types and constraints are finalized when the models are written in phase 1.

**Product** (D6, D7, D8, D28, D29) — built in task 7
- Trade name, generic (active-ingredient) name, slug. Trade name and generic name are required.
- Product type (foreign key, `PROTECT`, so an in-use type cannot be deleted)
- Usage (multi-line text, letters unified but line breaks kept), dosage, timing (both optional)
- Photo (optional; a `WebPImageField`: on save, checked and stored as WebP in two sizes, 800 px and a 320 px thumbnail for lists, each held to a size budget, D31). `product.photo.thumb_url` gives the thumbnail's URL.
- Manufacturer and country of origin (plain text, required, D28); importer optional (D52)
- Composition (optional, multi-line); dosage is multi-line (D52)
- Production date, expiry date (both optional, stored as Gregorian; nothing shown if both are empty, D7). Expiry may stand alone, and must be after production when both are given. Without a full date there can be an expiry year or a shelf life in months (D52).
- `is_available` (the only stock information; no quantity, no price). Defaults to available (D28).
- Crops and pests (many-to-many)
- Created and updated timestamps

**ProductType**: name, slug, order, comparison key. A table rather than a fixed list, so types can be added without code changes. Expected starting types: fungicide, insecticide, herbicide, biological, booster fertilizer. The exact list comes from the client.

**Crop** and **Pest**: name, slug, alternate names (free text, one per line, used for search), comparison key. `Pest` covers pests, diseases and weeds (D27).

In all three, the comparison key is a stored column with a unique constraint, so two spellings of the same name cannot both exist. Whether `Product` stores a key too is still decided when its model is written.

**ConsultationRequest** (built in task 11, D33)
- Kind: question or farm visit
- Name and phone (required; the phone is stored as 09XXXXXXXXX), message (up to 2000 characters)
- Optional crop (foreign key to the catalog's `Crop`, emptied if the crop is deleted)
- Village or address (farm visits)
- A question needs its message; a farm visit needs the village or address
- Status: new or handled
- Created time
- Notification result: not attempted, sent or failed, plus a free-text reason
- The phone is never part of `__str__()`, so it does not reach logs.

**Expert** (built in task 10): name and degree (required), role, experience and specialty (optional text), photo (optional, D32), order. Which lines appear for whom is controlled by which fields are filled in: a field left empty is not shown. Rahmatollah has degree, experience and role. Habibollah has degree and specialty only. Lower `order` comes first.

**Article** (built in task 12, D34): title and body (required, plain text), slug, season (spring, summer, autumn or winter, required), optional cover image (main image and thumbnail, D31 numbers), published flag (off by default), publication date (Jalali in the admin; filled with today's date when published without one; the database requires a date on a published article), created and updated times.

**FaqItem** (built in task 10): question, answer (several lines allowed), order. Only used if the client provides questions.

**SiteSettings**: see `core` above. A single row.

**ClickEvent** (only if D16 ends up as an own-database counter): kind (call, WhatsApp, Telegram, Rubika), page path, created time. No personal data.

Not in the model, on purpose: price, quantity, customer accounts, orders, batch tracking.

## 6. Key flows

**Customer finds a product.** Opens the product list, filters by type or searches by name, crop or pest, opens the product page. The page shows the details, an availability badge, and a "call to ask the price" button. Unavailable products stay visible and are marked as unavailable.

**Customer contacts the store.** Taps the sticky call bar (a `tel:` link), or a message button, or fills in a form. A tap on a call or message button is counted (D16).

**Customer sends a request.** The form is validated (phone format, length, honeypot, rate limit), the request is saved, the notification adapter is called, and the result is stored on the request. The customer sees a confirmation either way.

**Habibollah updates stock.** Opens `/staff/stock/` on his phone (logging in through the admin login if needed), finds the product with the search box, taps the button. The change is saved at once and the row updates without a page load; the public pages show it on their next load.

**Habibollah handles a request.** Opens the inbox, reads the request, calls the customer, marks it handled.

**A new shipment arrives.** Habibollah edits the product's production and expiry dates in the admin (D7). He types them in Jalali and they are stored as Gregorian (D13, D23).

## 7. Frontend and design

- Persian only, RTL throughout. Layout uses logical (start/end) spacing so RTL is the default, not an override. **[PLANNED]**
- Mobile first, large tap targets, high contrast. **[CONFIRMED]**
- Official, professional, green. Uncluttered. No brand logos, no certificate images. **[CONFIRMED]**
- A sticky call bar on mobile and a call button in the header on desktop, on every page. **[CONFIRMED]** Built in phase 2, task 1 (`templates/base.html` and `templates/partials/call_bar.html`). Layout uses the logical Tailwind utilities, so right to left is the default. The header also links to the product list (phase 2, task 3).
- The header is sticky and leaves when the visitor scrolls down and returns when they scroll up a little, on every screen size (D48). `static/js/header.js` only toggles one class; without it the header stays in view. **[CONFIRMED]** Built in phase 4, task 4b.
- Error pages (D49): `templates/404.html` extends the base template (menu, call bar and the tracked call button all work, because Django renders it with the request; the card's own call button shows from 48rem up, since phones have the bar, and the header's own call button is left off through the `header_call` block of the base template, so wide screens show only one); `templates/500.html` is standalone: no database access, no context variables, no reversed addresses, a typed-in `tel:` number (editing the store number in the admin means editing this file too), a try-again link with an empty `href`, a home link `/`, and inline critical styles in case `site.css` fails. Both are found by name, with `DEBUG` off. In development, `/__errors__/404/` and `/__errors__/500/` show them. The 400, 403 and CSRF pages are not styled yet. **[CONFIRMED]** Built in phase 4, task 5.
- Store logo in the header: the emblem beside the store name, which stays real text. The emblem is a decorative background, not an image element, and is also the tab icon (transparent PNG, with an opaque touch icon for iPhones). The full logo with the store name is not shown anywhere yet (D14, D51). **[CONFIRMED]** Built in phase 4, task 6a.
- No requests to other websites: font, scripts and images are all served by us. **[CONFIRMED]**
- Lazy-loaded images (built on the product list, phase 2, task 3), small CSS bundle. **[PLANNED]**
- Map: static image plus links, no embed (D10). **[CONFIRMED]**
- Dates shown in the Jalali calendar (D13). **[CONFIRMED]**

## 8. Search

**[PLANNED]** Postgres is enough at this size. The detail that matters is Persian text.

- Normalize both what is stored and what is typed, with `apps/core/text.py` (built and tested in phase 1, task 4). The comparison key is made by `normalize_for_search()`:
  - Arabic ي/ى and ك become the Persian ی and ک. Kashida and vowel marks are removed.
  - Persian and Arabic-Indic digits become ASCII digits.
  - ZWNJ is removed, so "قارچ‌کش" and "قارچکش" give the same key. A real space is kept, so the search code must split the query into words and look for each word on its own. This is how "قارچ کش" still finds "قارچکش".
  - Latin letters are case-folded, so "Mancozeb" matches "mancozeb".
  - آ, أ and إ become plain ا, because people often type ا for آ (the madda is awkward on phone keyboards), so "اب" finds "آب" (water). The price is that a few different words share a key, for example آفت (pest) and افت (drop), which is harmless in a catalog this small. ة is not folded into ه.
- The key is only for comparing. Text shown or stored is never replaced by it, so "آب" stays "آب" on the page. Whether the key is stored in a column or computed per query is decided when the product model is written. **[PLANNED]**
- Match against trade name, generic name, usage text, and the names and alternate spellings of crops and pests.
- Until crop/pest tags exist for the products, search works on names and usage text only (D8).
- Crops and pests keep their own comparison key in a column (built in task 6), and `search_keys()` also returns the keys of their alternate names.
- `Product` itself does not get a stored key (decided in task 7): its search has to match several text fields plus two related lists at once, which a single column does not fit well. `search.py`, in phase 2, normalizes at query time instead, reusing `normalize_for_search()`.
- Built in phase 2, task 2: `search.py`'s `search(query, products=None)` splits the query into words, requires every word to match somewhere, and ranks results (trade/generic name, then usage text, then crop/pest names and alternates, D38), rather than only filtering. It loads products with `crops` and `pests` prefetched and compares in Python, which this catalog's size (50 to 200 products) makes simple and fast without a database-level search feature.
- This is the most important thing to test (see section 11), and it is: `apps/catalog/tests/test_search.py`.

## 9. Notifications

**Channel: Telegram, resolved (D3, D42).** Built in phase 3, task 2.

- `apps/consultations/notifications.py`: `send_consultation_notification(consultation)` formats a Persian message (kind, name, phone, the crop if set, the address or message text depending on what is filled in, and the Jalali time) and sends it to the store's own Telegram bot (`TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`, both from the environment, D42).
- With either setting empty nothing is attempted and the request is stored as not-attempted -- the normal state for a development machine with no bot.
- The request is saved first (D33). The notification runs after, in `apps/consultations/views.py`'s `_notify()`, wrapped so that any failure of its own -- unreachable, a bad answer, Telegram's own refusal, or a bug in the notifier -- is stored on the request and never reaches the customer; the thank-you page (D41) is shown regardless.
- The bot token never reaches a log line, an exception shown anywhere, or the stored reason.
- SMS and WhatsApp senders are not built; Telegram is the only channel for now, chosen as the cheapest to run.

Things to know when choosing: SMS is the most dependable for non-technical staff. Telegram is the easiest to build. Neither is decided.

## 10. Security and privacy

Mostly **[CONFIRMED]** as part of the approved plan (D12, D17); the exact settings are PLANNED.

- HTTPS only, secure cookies, HSTS, Django's CSRF protection.
- Admin on a non-default URL, strong passwords, two kinds of account: Moeid as superuser, Habibollah as limited staff. Habibollah's account is staff with the "Can change product" permission, which is what the stock page (D47) requires; the rest of his admin permissions are set by hand when his account is made.
- Forms: honeypot, per-IP rate limiting, Iranian mobile number validation, length limits. No Google reCAPTCHA because it often fails from Iran (D12). Built in phase 3, task 1 (D41). Behind Nginx the limit tells visitors apart by the header named in `CLIENT_IP_HEADER` (production default `HTTP_X_REAL_IP`).
- Customer phone numbers are personal data. They appear only to logged-in staff, never on public pages, never in logs.
- Upload validation for type and size. Images are re-encoded on upload. Pillow only opens JPEG, PNG and WebP (`formats=` in `apps/core/images.py`), so the readers for other formats never run on an upload (D50). Uploads come only from logged-in staff through the admin; no public form takes a file.
- Dependencies: Pillow is the package that reads untrusted files, so it is kept on a patched release. When Dependabot reports an alert, the lower bound in `requirements/` is raised to the fixed version (D50).
- Secrets live in environment variables, never in the repository.
- Daily backups of database and media to somewhere other than the web server. One restore is tested before launch (D17).

## 11. Performance

**[PLANNED]**, except the photo handling, which is built (D31).

Many visitors are in villages with weak mobile coverage (Moeid, 2026-10-25), so the site is designed for a slow connection first and a fast one second.

- Target: usable on a slow mobile connection.
- Photos (built, D31): WebP in two sizes, each held to a byte budget (main image about 50 KB, thumbnail about 12 KB), with metadata removed.
- Product lists show the thumbnail (`photo.thumb_url`) and never the main photo; the product page shows the main one. Images use `loading="lazy"` and carry their width and height, so the page does not jump around while they arrive. (Phase 2, with the templates.)
- Nginx serves `/media/` and `/static/` with a long cache lifetime. Photo names are random and a replaced photo gets a new name, so a cached file never goes stale, and a returning visitor downloads nothing twice.
- No third-party scripts, fonts or other outside requests (already confirmed). The Vazirmatn font is served as WOFF2, cut down to the characters the site uses and in as few weights as possible, with `font-display: swap` so text appears at once. (Built in phase 2, task 1: two weights, about 22 KB each, D37.)
- Small CSS bundle (about 8 KB, built from the templates only, D36) and very little JavaScript.
- Indexes on product type, availability and the search fields.
- Caching of pages only if measurements show a need.
- Measure, do not guess: Lighthouse and the browser's network throttling ("Slow 3G" in the developer tools), plus a real phone on a poor connection, before launch.

## 12. Testing

**[PLANNED]**

- **Unit and integration** (pytest with Django): models and constraints, the Persian search normalization, form validation and rate limiting, stock toggle permissions, notification adapter with a fake sender, and that a failed notification still saves the request.
- **Browser smoke tests** (Playwright, mobile viewport): home to product to call button, each form, the staff toggle.
- **Manual**: a real Android phone (also on a weak connection), RTL layout check, Lighthouse on key pages with the network throttled, and Habibollah trying the stock page himself on staging.
- **Acceptance**: walk through the Round 3 requirements item by item.

## 13. Deployment

**[PLANNED]**, except hosting and domain, which are **OPEN (D4)**.

- Docker Compose with Nginx, Gunicorn/Django and PostgreSQL.
- A staging copy, used for Habibollah's trial before going live.
- Nginx must set `proxy_set_header X-Real-IP $remote_addr;` (an overwrite, never a pass-through of a header the visitor sent). The form limit (D41) reads the visitor's address from it; without it every visitor would look like the proxy and one person could block everyone.
- Nginx must accept uploads of at least 10 MB (`client_max_body_size`), because phone photos are several MB before they are shrunk (D31), must serve `/media/` and `/static/` with a long cache lifetime (section 11), and must gzip HTML: the product list is about 185 KB raw and about 7 KB gzipped at 200 products (D39).
- Errors that never reach Django (Gunicorn down, 502 and 504) need an Nginx `error_page`; the static 500 page from D49 can be reused for that. Not done yet.
- Deploy by pulling from Git and running a short script: migrate, collect static files, restart.
- The built stylesheet (`static/css/site.css`) is committed, so the image and the server never need Tailwind or Node (D36).
- No CI at the start. It can be added later.
- Iran-based hosting is faster for local customers; foreign hosting can be easier to buy. A .ir domain needs an Iranian owner's registration details. None of this is decided, and prices should be checked when we get there.

## 14. Decision index

| ID | Topic | Status |
|---|---|---|
| D1 | Stack | CONFIRMED |
| D2 | Admin approach | CONFIRMED |
| D4 | Hosting and domain | OPEN |
| D5 | Shared contact number (09112747628) | CONFIRMED |
| D6 | Producer, importer, country as per-product text | CONFIRMED |
| D7 | Dates: one set per product, nothing shown if empty | CONFIRMED, batch rule to confirm with client |
| D8 | Crop/pest tags | CONFIRMED that they will exist; readiness date OPEN |
| D9 | Farm-visit fee: hidden by default, switch in settings | CONFIRMED: the fee differs per farm and is told after the call, so it is never shown |
| D10 | Map: static image plus links | CONFIRMED |
| D11 | Articles built, hidden at launch | CONFIRMED |
| D12 | Spam protection without reCAPTCHA | CONFIRMED |
| D13 | Jalali date display | CONFIRMED |
| D14 | Logo placeholder until the SVG is ready | CONFIRMED |
| D15 | All four consultation options | CONFIRMED |
| D16 | Count taps on call and message buttons | CONFIRMED; mechanism OPEN |
| D17 | Daily off-server backups | CONFIRMED |
| D18 | Django 5.2 LTS on Python 3.13, upgrade later | CONFIRMED |
| D19 | pip with `requirements/` files | CONFIRMED |
| D20 | Persian written directly in templates, no gettext | CONFIRMED |
| D21 | Local workflow: virtualenv plus PostgreSQL in Docker Compose | CONFIRMED |
| D22 | Tailwind build tooling | CONFIRMED, settled as D36 |
| D23 | Dates typed in Jalali in the admin, stored as Gregorian | CONFIRMED |
| D24 | LF-only repository (`.gitattributes`) | CONFIRMED |
| D25 | Settings and secrets from environment variables via django-environ | CONFIRMED |
| D26 | PostgreSQL 17 in development and production | CONFIRMED |
| D27 | Reference lists: unique comparison key, stable slugs, alternate names as text, `Pest` includes diseases and weeds | CONFIRMED |
| D28 | Product: manufacturer/importer/country required, usage/dosage/timing/photo optional, default available | CONFIRMED |
| D29 | Product: expiry date requires a production date, expiry strictly after production | CONFIRMED |
| D30 | Jalali date conversion hand-written, not a third-party package; known 1-day limitation around the 1403/1404 boundary | CONFIRMED |
| D31 | Product photos: content-checked, stored as a small WebP main image plus a thumbnail, each within a size budget, metadata dropped, original not kept | CONFIRMED |
| D32 | Expert photos: same field and checks as D31, one WebP of at most 480 px and about 30 KB, no thumbnail | CONFIRMED |
| D33 | Consultation requests: required fields per kind, crop optional, new/handled status, notification result stored, read-only admin inbox | CONFIRMED |
| D34 | Articles: four seasons, plain-text body, optional cover image, draft by default, Jalali publication date filled in on publish, `published()` for public pages | CONFIRMED |
| D35 | `seed_sample_data`: clearly fake, marked sample data for development; DEBUG only; repeatable; `--clear` removes exactly the marked rows; no photos | CONFIRMED |
| D36 | Tailwind standalone program, pinned, checksum-verified, only templates scanned; built CSS committed | CONFIRMED |
| D37 | Vazirmatn cut down to Persian, digits and basic Latin, two weights, about 22 KB each, `font-display: swap` | CONFIRMED |
| D38 | Public product search: every query word must match somewhere, ranked trade/generic name above usage text above crop/pest tags, Python-side over prefetched products | CONFIRMED |
| D39 | Public product list at `/products/`: `type` and `q` GET parameters, type filter as plain links, no pagination, available first then trade name, unavailable products visible with a text badge, thumbnails lazy-loaded in a fixed square box, empty state with the call button, query count independent of the number of products | CONFIRMED |
| D40 | Product page at `/products/<str:slug>/`: friendly Persian not-found page on a missing slug, each date line shown only when that date is entered, call-to-ask-the-price button sized like the call bar, back link preserves the type filter, fixed query count | CONFIRMED |
| D41 | Consultation forms at `/consultation/`: one form at a time by `?kind=`, honeypot, hand-written 5-per-hour limit per visitor in Django's cache, thank-you page after a redirect, 429 page that keeps what was typed, no fee shown | CONFIRMED |
| D42 | Telegram notification adapter: a saved request formats a Persian message with kind, name, phone, crop, address/text and Jalali time, sent to the store's own bot; empty settings mean not-attempted, never an error; failures of the notifier itself never reach the customer | PROPOSED in phase 3, task 2, CONFIRMED once merged |
| D43 | Experts page, contact and location page, static map image | CONFIRMED |
| D44 | Tap counting: own-database `ClickEvent` and a redirect-through view (resolves D16) | CONFIRMED |
| D45 | The real home page: one-line pitch and four cards, header menu left off it | CONFIRMED |
| D46 | Public articles pages: list with season chips, article page, friendly not-found page, menu and home links only once something is published | CONFIRMED |
| D47 | Staff stock page at `/staff/stock/`: staff with the change-product permission, search, one button per product that posts the wanted state, works without JavaScript and is sped up by a small script | CONFIRMED |
| D48 | Sticky header on every page that leaves on scroll down and returns on a small scroll up, by a small script; without it the header stays visible | CONFIRMED |
| D49 | Site-styled error pages by Django's convention: `404.html` extends the base template, `500.html` is standalone with the store number typed in and inline fallback styles; dev-only preview routes | CONFIRMED |
| D50 | Pillow 13 or newer, kept on a patched release; uploads are opened with only JPEG, PNG and WebP enabled; one combined message for "not an image" and "wrong format"; supported Python is 3.13 or newer | CONFIRMED |
| D51 | The emblem as header logo (a decorative background beside the store name) and tab icon (transparent PNG, opaque touch icon), a default page description, and a `/favicon.ico` redirect | PROPOSED in phase 4, task 6a, CONFIRMED once merged |
| D52 | Product fields fitted to the real product notes | PROPOSED in phase 4, task 6b, CONFIRMED once merged |

## 15. Out of scope and future ideas

- Online ordering and payment: possible later, not part of this project.
- Prices on the site: the client decided against them.
- Customer accounts and order history.
- Multiple languages.
- Per-batch stock tracking.
