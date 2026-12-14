# CLAUDE.md

Project reference for the agricultural pharmacy website. Read this first in every new conversation. Update it at the end of every task, in the same patch as the work.

Last updated: 2026-12-14 (phase 4, task 6b: real product fields, D52)

Status tags used in this file and in the other docs:

- **CONFIRMED**: Moeid approved it, or it comes straight from the client's answers.
- **PLANNED**: part of the approved scope, not built yet. Details may still be refined.
- **OPEN**: undecided or waiting on information. Do not build around it without asking.

---

## 1. The project

A website for داروخانه گیاه‌پزشکی مهندس غیادی, a plant-protection pharmacy in Gonbad-e Kavus, Golestan. Moeid is building it for his father's store.

It is a **catalog and consultation site**. It shows products and experts and makes it easy to call or message the store. There are no prices, no cart, no online payment and no customer accounts. Customers order by phone. The site is Persian only.

The one problem the site has to solve, in the client's words: **increase sales**. Because sales happen by phone, calling must be the easiest action on every page.

Online selling is a possible future step, not part of this project.

## 2. People

| Who | Role |
|---|---|
| Moeid | Developer. Final-semester Computer Engineering student. Also designs the store logo. |
| Rahmatollah Ghayyadi | Store owner and the source of the requirement answers. Also an expert on the site: BSc agronomy and plant breeding, 30 years at the Agricultural Jihad office (retired), plus 8 years in retail. The site shows his degree, experience and role. |
| Habibollah Ghayyadi | Store staff, BSc plant protection. Manages the site from his phone: stock status, product edits. Prepares the product information. The site shows only his degree and specialty, not his experience. |

Habibollah is not technical. Anything he has to do in the admin must work on a phone and take as few taps as possible.

## 3. Working agreement

- **Plan before code.** The technical plan is approved. No application code is written until Moeid says to start.
- **Patch files only.** Every change is delivered as a `.patch` file (plain `git diff` format, applied with `git apply`). Moeid's flow per task: create a branch, apply the patch, commit, merge into `main` when the task is done.
  - One patch per task. Each patch must apply cleanly to `main` as it stands after the previous task was merged.
  - Each delivery comes with a suggested branch name, a commit message, and the apply command.
  - Do not assume anything is in the repo beyond what earlier patches delivered. If unsure whether `main` has changed, ask.
- **Approvals.** Any decision that needs Moeid's approval gets a D-number and is flagged in the reply. Once code starts, approved decisions are also recorded in `docs/DECISIONS.md`.
- **Language.** Moeid writes in English and Persian. Documentation is in English. Everything customers see is Persian. The guide for Habibollah is in Persian.
- **Style.** Moeid prefers natural-sounding writing over anything that reads like generated text.
- **Where things live.** All documentation is in `docs/`, including this file. The repository is LF-only (`.gitattributes`, D24), and patches are generated with LF line endings. Moeid's working copy may show CRLF on Windows, so each delivery says how to check it applies (`git apply --check`).
- **Keep this file honest.** When something changes, move it between the CONFIRMED, PLANNED and OPEN lists. Do not leave stale statements.

## 4. Progress

| Phase | Content | Status |
|---|---|---|
| 0 | Documentation: `CLAUDE.md`, `ARCHITECTURE.md`, `PROJECT_STRUCTURE.md` | Merged into `main` (now under `docs/`) |
| 1 | Project skeleton, settings, data model, Django admin | Merged into `main` |
| 2 | Catalog: product list, product page, filters, search | Merged into `main` |
| 3 | Consultation flows, notifications, experts page, contact and location page | Merged into `main` |
| 4 | Tap counting, remaining pages, staff stock page, design polish | In progress, see the task list below |
| 5 | Tests, performance pass, staging trial with Habibollah | Not started |
| 6 | Deployment, backups, handover guide | Not started (blocked by D4, hosting) |

### Phase 1 tasks (approved)

One patch and one branch per task. Each task also updates `CLAUDE.md` and `PROJECT_STRUCTURE.md`.

| # | Branch | Content | Status |
|---|---|---|---|
| 1 | `phase1/01-repo-basics` | `.gitignore`, `.gitattributes`, README stub, CHANGELOG, `docs/DECISIONS.md`, docs updated for D18 to D24 | Merged into `main` |
| 2 | `phase1/02-django-skeleton` | `manage.py`, `config/` with split settings, `.env.example`, `requirements/`, empty `apps/` package | Merged into `main` |
| 3 | `phase1/03-dev-database` | `compose.yml` with PostgreSQL for local development, README run steps | Merged into `main` |
| 4 | `phase1/04-persian-text` | pytest-django setup, `apps/core/text.py` (Persian normalization) with tests | Merged into `main` |
| 4b | `phase1/04b-search-alef-folding` | Small fix after task 4: the search key folds آ, أ, إ into ا, so "اب" finds "آب" | Merged into `main` |
| 5 | `phase1/05-site-settings` | `SiteSettings` model, admin, context processor | Merged into `main` |
| 6 | `phase1/06-catalog-reference` | `ProductType`, `Crop`, `Pest`, admin, tests | Merged into `main` |
| 7 | `phase1/07-product-model` | `Product` model, admin, tests | Merged into `main` |
| 8 | `phase1/08-jalali-dates` | Jalali entry and display of production and expiry dates in the admin (D23), with tests | Merged into `main` |
| 9 | `phase1/09-image-uploads` | Upload validation, resize, WebP conversion for the product photo | Merged into `main` |
| 10 | `phase1/10-pages-models` | `Expert` and `FaqItem` models, admin | Merged into `main` |
| 11 | `phase1/11-consultations-model` | `ConsultationRequest` model, admin inbox with a "mark handled" action | Merged into `main` |
| 12 | `phase1/12-articles-and-seed-data` | `Article` model, admin, and a management command that loads clearly fake sample data | Merged into `main` |

### Phase 2 tasks (proposed)

Same rules as phase 1: one patch and one branch per task, and each task also updates `CLAUDE.md` and `PROJECT_STRUCTURE.md`.

| # | Branch | Content | Status |
|---|---|---|---|
| 1 | `phase2/01-tailwind-and-base-template` | Tailwind standalone program (D36), self-hosted cut-down Vazirmatn (D37), `base.html` with the call bar and a placeholder home page | Merged into `main` |
| 2 | `phase2/02-product-search` | `catalog/search.py`: the Persian-aware search, built and tested on its own, no views | Merged into `main` |
| 3 | `phase2/03-product-list` | Product list at `/products/` with the type filter and the search box, thumbnails, availability badges, empty state (D39). Also fixes one Windows-only test | Merged into `main` |
| 4 | `phase2/04-product-detail` | Product page at `/products/<slug>/`, the "call to ask the price" button, the Jalali date filter, a friendly not-found page, and list cards that link to it (D40) | Merged into `main` |

### Phase 3 tasks (proposed)

Same rules as before: one patch and one branch per task, and each task also updates `CLAUDE.md` and `PROJECT_STRUCTURE.md`.

| # | Branch | Content | Status |
|---|---|---|---|
| 1 | `phase3/01-consultation-forms` | The ask-an-expert and farm-visit forms at `/consultation/`, honeypot, a submission limit, validation, the thank-you page (D41) | Merged into `main` |
| 2 | `phase3/02-telegram-notifications` | The notification interface, a fake sender for tests and the Telegram bot sender; the result stored on the request (D42) | Merged into `main` |
| 3 | `phase3/03-experts-and-contact` | The experts page, the contact and location page with the message buttons (WhatsApp, Telegram, Rubika) and the map links, and the static map image field (D43) | Merged into `main` |

### Phase 4 tasks (proposed)

Same rules as before: one patch and branch per task, and each task also updates `CLAUDE.md` and `PROJECT_STRUCTURE.md`.

| # | Branch | Content | Status |
|---|---|---|---|
| 1 | `phase4/01-tap-counting` | Resolves D16: a small own-database tap counter (`ClickEvent`) and a redirect-through view for the call/WhatsApp/Telegram/Rubika buttons (D44) | Merged into `main` |
| 2 | `phase4/02-real-home-page` | The real home page, replacing the placeholder: a one-line pitch and four cards linking to products, experts, consultation and contact, without the header menu (D45) | Merged into `main` |
| 3 | `phase4/03-articles-public` | Public articles list at `/articles/` and article page at `/articles/<slug>/`, with the menu and home page links shown only once something is published (D11, D46) | Merged into `main` |
| 4 | `phase4/04-staff-stock-page` | The custom mobile stock page for Habibollah at `/staff/stock/`: search, one big available/unavailable button per product, saved without a reload and working without JavaScript, staff with the change-product permission only (D2, D47) | Merged into `main` |
| 4b | `phase4/04b-header-on-scroll` | The header is sticky on every page, leaves when the visitor scrolls down and returns when they scroll up a little: a small script and new Tailwind classes (D48). Also records the landscape call-button fix made during task 4 | Merged into `main` |
| 5 | `phase4/05-error-pages` | Site-styled 404 page (extends the base template) and a standalone 500 page that needs no database, found by Django by name; dev-only preview routes (D49) | Merged into `main` |
| 5b | `phase4/05b-pillow-upgrade` | Pillow 13 or newer to close the 56 Dependabot alerts, and uploads opened with only JPEG, PNG and WebP enabled (D50) | Merged into `main` |
| 6a | `phase4/06a-branding` | The store emblem as header logo and tab icon, favicon files, a default page description and a `/favicon.ico` redirect (D51) | Done, merges with this patch |
| 6b | `phase4/06b-real-content-fit` | Fit the models and the product page to the real product notes (section 8, "Real product data"); needs Moeid's decisions first | Done, merges with this delivery |
| 6c | `phase4/06c-visual-pass` | A visual pass once real product photos and the map screenshot are uploaded | Not started |

## 5. Confirmed requirements

From the client's answers in rounds 1 to 3. Where rounds differ, the newest wins.

- Customers are mostly farmers and orchardists.
- Many visitors are in villages with weak mobile coverage (Moeid, 2026-10-25), so every page has to load fast on a slow connection. Photos are small by design (D31), and the other performance measures are listed in `docs/ARCHITECTURE.md`, section 11.
- The store sells chemical and biological pesticides (fungicides, insecticides, herbicides) and booster fertilizers. Free consultation is central to the business.
- Look: official and professional, green. Uncluttered. No brand logos and no certificates.
- No prices anywhere. Habibollah only sets each product **available / unavailable**. Customers call for price and ordering.
- No cart, no online payment, no customer registration.
- About 50 to 200 products. Filter by product type, search by crop and pest.
- Each product shows: trade name, generic (active-ingredient) name, type, usage, dosage, timing, photo, manufacturer, importer, country of origin (all three as plain text), production date and expiry date, availability.
- Both experts are introduced first on the site. See section 2 for what each one shows.
- Store name with a logo at the top of the site. Moeid designs the logo.
- Articles come after launch, written by the experts and themed by season. The site needs room for them from the start.
- Shipping is by post or Tipax/freight, and the customer pays.
- Farm visits are only within Gonbad-e Kavus county and are paid.
- The store is closed only on Fridays.
- One phone number is shared by the call, WhatsApp, Telegram and Rubika buttons: **09112747628** (international form 989112747628).

## 6. Confirmed technical decisions

IDs come from the approved technical plan.

| ID | Decision |
|---|---|
| D1 | Django + PostgreSQL, server-rendered pages, Tailwind CSS in RTL, light vanilla JS or HTMX. No single-page app. |
| D2 | Django admin for occasional edits, plus one custom mobile "stock page" for Habibollah's frequent job (search plus one big available/unavailable toggle per product). |
| D5 | One shared number in site settings feeds all contact buttons (number above). |
| D6 | Manufacturer, importer and country of origin are plain text fields on each product, not shared tables. |
| D7 | One set of production/expiry dates per product, no per-batch tracking. If no dates are entered, show no date line (do not hide the product). If two batches are in stock, enter the earlier expiry. Still to confirm with the client, see section 8. |
| D8 | Crop/pest tags will exist for products. Until the tags are filled in, search falls back to type filter plus free text. |
| D9 | Farm-visit fee: a show/hide switch and a free-text field in site settings. Hidden by default. Decided 2026-11-03: the fee differs for every farm and is told after the call, so it is never shown and the switch stays off. |
| D10 | Map: a static location image plus "open in maps" links (Google Maps and one Iranian map app). No embedded map. |
| D11 | Articles: model, admin and templates are built, but the section stays hidden from navigation until the first article is published. |
| D12 | Spam protection on forms: honeypot field, per-IP rate limiting, phone and length validation. No Google reCAPTCHA. A self-hosted challenge only if spam appears. The limit is a small counter written in the project, see D41. |
| D13 | Dates are stored as Gregorian and displayed in the Jalali calendar. |
| D14 | Text logo placeholder during development, Moeid's SVG swapped in before launch. |
| D15 | All four consultation options: call button, ask-an-expert form, farm-visit form, message buttons. |
| D16 | Measure the site's goal by counting taps on call and message buttons. Resolved in phase 4, task 1, see D44. |
| D17 | Daily backups of database and media, stored somewhere other than the web server. Restore tested once before launch. |
| D18 | Django 5.2 LTS on Python 3.13. Move to newer versions (for example the next Django LTS and a newer Python) when they are ready. |
| D19 | Dependency tooling: plain pip with `requirements/base.txt`, `dev.txt` and `prod.txt`. |
| D20 | Persian text is written directly in templates and model labels. No gettext. |
| D21 | Local workflow: Django in a virtualenv on Moeid's machine, only PostgreSQL in Docker Compose. Full containers wait for deployment. |
| D22 | The Tailwind build tooling was to be decided at the start of phase 2. Decided: see D36. |
| D23 | Production and expiry dates are typed in Jalali in the admin and stored as Gregorian. The conversion is written and tested in the project. |
| D24 | The repository is LF-only, enforced with `.gitattributes`, so patches apply cleanly. |
| D25 | Settings and secrets come from environment variables, read with the `django-environ` package, plus an optional local `.env` file. |
| D26 | PostgreSQL 17, in local development and on the server. If hosting (D4) forces a different version on the server, this gets revisited. |
| D27 | Reference lists (product types, crops, pests): names cleaned on save, a stored unique comparison key blocks spelling variants, slugs made once and kept, alternate names as free text one per line, `Pest` covers pests, diseases and weeds. CONFIRMED (task 6 merged). |
| D28 | `Product`: manufacturer, importer and country of origin are required (the client confirmed every product names them); usage, dosage, timing and photo stay optional; new products default to available. CONFIRMED (task 7 merged). |
| D29 | `Product`: an expiry date cannot be entered without a production date (DB-enforced, friendly message); expiry must be strictly after production when both are given. CONFIRMED (task 7 merged). |
| D30 | Jalali date entry and display in the admin (D23) uses a hand-written port of the standard Jalali/Gregorian algorithm, not a third-party package. CONFIRMED (task 8 merged). Has a known one-day limitation around 20-21 March 2025, see `docs/DECISIONS.md`. |
| D31 | Product photos, built for slow connections: real JPEG/PNG/WebP only (by content), max 10 MB and 40 megapixels; orientation applied, metadata dropped; stored as two WebP files under a random name, a main image (at most 800 px, about 50 KB budget) and a thumbnail for lists (at most 320 px, about 12 KB budget), quality lowered and the picture shrunk as needed to fit; original not kept. CONFIRMED (task 9 merged). The numbers are estimates, see `docs/DECISIONS.md`. The server's Nginx needs `client_max_body_size` of at least 10 MB. |
| D32 | Expert photos reuse `WebPImageField` with their own numbers: at most 480 px on the longest side, about 30 KB budget, and no thumbnail (nothing lists small expert pictures). Everything else is as D31. CONFIRMED (task 10 merged). The numbers are estimates, see `docs/DECISIONS.md`. |
| D33 | `ConsultationRequest`: kind is question or farm visit; name and phone always required (phone stored as 09XXXXXXXXX); a question needs its text, a farm visit needs the village or address and its text is optional; optional crop (deleting a crop keeps the request); status new or handled; the result of the notification is stored on the request. The admin is the inbox: customer details are read-only, only the status changes, nobody adds requests there, new requests sort first, and two actions switch between new and handled. The phone is never part of `__str__()`. CONFIRMED (task 11 merged). Details in `docs/DECISIONS.md`. |
| D34 | `Article`: season is one of four (spring, summer, autumn, winter) and required; title and a plain-text body (a blank line starts a new paragraph, no Markdown or HTML); optional cover image with the product photo numbers (D31); a draft until the publish box is ticked; the publication date is typed in Jalali and filled with today's date (store time) if left empty when publishing, with the database enforcing that a published article has a date; slug made once from the title. `Article.objects.published()` (newest first) is what public pages will use, and the section stays hidden until it returns something (D11). The admin list has a one-tick publish box and filters by publication and season. CONFIRMED (task 12 merged). Details in `docs/DECISIONS.md`. |
| D35 | `python manage.py seed_sample_data` loads clearly fake sample data for development (every name starts with "[نمونه]"), is safe to repeat, and `--clear` removes exactly those rows. It refuses to run unless DEBUG is on. No photos are created. CONFIRMED (task 12 merged). Details in `docs/DECISIONS.md`. |
| D36 | Tailwind CSS runs as the standalone program (no Node.js or npm), pinned to one version (4.3.3), downloaded by `python scripts/tailwind.py install` into `.tools/` (not in Git) and checked against the checksum published with the release. Only the templates are scanned for classes. The built, minified `static/css/site.css` is committed, so the server and the Docker image never need Tailwind. CONFIRMED (task 1 merged; the standalone program was approved by Moeid on 2026-10-28). Details in `docs/DECISIONS.md`. |
| D37 | Vazirmatn 33.0.3 (SIL Open Font License, `OFL.txt` kept next to the files), self-hosted and cut down by `scripts/subset_fonts.py` to Persian letters, digits, punctuation and basic Latin: two weights, regular and bold, about 22 KB each (the full font is about 50 KB), `font-display: swap`, only the regular weight preloaded. CONFIRMED (task 1 merged). Details in `docs/DECISIONS.md`. |
| D38 | The public product search (`apps/catalog/search.py`, function `search()`). Persian-aware, like the reference-list admin search: a query is split into words and every word has to match somewhere, with typing style, digits, the half space and the forms of alef not mattering (`normalize_for_search()`). It matches the trade name, the generic name, the usage text, and the name or an alternate name of any of the product's crops or pests. Results are ranked, not just filtered: a product ranks by the best tier any query word matched -- the trade or generic name first, then the usage text, then crop/pest names and alternates last -- so a search for a product by its own name is not buried under products that merely mention the same word elsewhere. `Product` still stores no search key (phase 1, task 7): the function loads products, with their crops and pests prefetched, and compares in Python, which fits the catalog's expected size (50 to 200 products). An optional starting queryset lets a caller narrow the search first, by type or availability; the product list view (task 3) will use this for the type filter. CONFIRMED (task 2 merged). Details in `docs/DECISIONS.md`. |
| D39 | The public product list at `/products/` (`apps/catalog/views.py`, `templates/catalog/product_list.html`). (1) Two optional GET parameters: `type`, a product type slug (an unknown slug, or a type with no products, is ignored, not a 404), and `q`, the search text (trimmed and cut at 100 characters). (2) The type filter is a row of plain links, "همه" plus the types that have at least one product in the types' own order, so it works without JavaScript; the chips keep the search text and the search form keeps the type. (3) The list is `search(q, products)` (D38) over the type-filtered queryset with `select_related("product_type")`; the type's own name is not searched. (4) No pagination. (5) With no query, available products come first, then alphabetical by trade name; with a query, D38's ranking comes first and this order applies inside each rank. (6) Unavailable products stay visible with a text badge, "موجود" or "فعلاً موجود نیست" (D7). There are no prices. (7) A card shows the thumbnail (`photo.thumb_url`) in a fixed square box, with width and height set and `loading="lazy"`, or an inline SVG placeholder when there is no photo, then trade name, generic name, type and badge. Cards are not links until the detail page (task 4). (8) When nothing matches, a Persian message (a different one for an empty catalog), a large call button and a link to show everything. (9) The number of database queries does not depend on the number of products, and a test guards that. (10) The header and the placeholder home page link to the list, and the result count uses Persian digits through a small `persian_digits` template filter in `apps/core/templatetags/persian.py`. CONFIRMED (task 3 merged). Details and costs in `docs/DECISIONS.md`. |
| D40 | The product page at `/products/<slug>/` (`apps/catalog/views.py`'s `product_detail`, `templates/catalog/product_detail.html`). (1) The URL uses `<str:slug>`, not Django's `<slug:slug>` converter, because `Product.slug` allows Unicode (D27) and the ASCII-only slug converter would 404 on every real product. (2) A missing or mistyped slug does not fall through to Django's generic 404: it renders `templates/catalog/product_not_found.html` (still with status 404) with a Persian message and the call button, so a dead link still leads to a sale. (3) The page shows trade name, generic name, type, availability badge, the main photo (`photo.url`, not the thumbnail) or the same placeholder as the list, usage, dosage and timing (each only if filled in), manufacturer, importer and country of origin, and the product's crops and pests. No price anywhere. (4) Production and expiry dates each show their own line only if that exact field was entered; nothing is inferred or shown as a pair (D7). Dates are formatted in Jalali Persian digits (`۱۴۰۴/۰۱/۰۱`) by a new `jalali_date` template filter in `apps/core/templatetags/persian.py`, reusing `apps/core/jalali.py` from task 8 -- no new date logic. (5) The call-to-ask-the-price button ("تماس برای استعلام قیمت") is the same size and weight as the sticky call bar's button, the single largest call to action on the page. (6) A "بازگشت به محصولات" link goes back to `/products/`, and to `/products/?type=<slug>` when the visitor arrived from a filtered list: the list's cards now link with `?from_type=<slug>` when a type is selected, and the detail view turns a valid `from_type` into that link (an unknown or missing one falls back to the plain list link). (7) `Product.objects.select_related("product_type").prefetch_related("crops", "pests")`, so the query count does not grow with the product's number of crops or pests; a test pins it at exactly 5 queries. CONFIRMED (task 4 merged). Details and costs in `docs/DECISIONS.md`. |
| D41 | The two public consultation forms at `/consultation/` (`apps/consultations/forms.py`, `views.py`, `ratelimit.py`, `templates/consultations/`). (1) One page, one form at a time: `?kind=question` (the default) or `?kind=farm_visit`, switched by two plain links, no JavaScript. The kind always comes from the address, never from the posted data. (2) Fields: name and phone on both; the crop (optional, chosen from the catalog) on both; the question form requires the message; the farm-visit form requires the village or address and has an optional message. The model's own rules (D33) still apply underneath. (3) Spam protection (D12): a honeypot field people never see (a filled one gets the normal thank-you page and nothing is stored, and does not count against the limit), Iranian mobile validation, and a limit of 5 submissions per visitor per hour. (4) The limit is written in the project, as a counter in Django's cache, not with `django-ratelimit`, because that package's own system check refuses Django's in-memory, file and database caches and wants memcached or Redis, which this site does not have. A visitor is the address in `REMOTE_ADDR`, or, in production behind Nginx, the address in the header named by the `CLIENT_IP_HEADER` setting (default `HTTP_X_REAL_IP`), which Nginx must overwrite and never pass on. Past the limit the visitor gets HTTP 429, keeps what was typed and sees the call button. (5) A valid request is stored and the visitor is redirected to `/consultation/thank-you/` ("درخواست شما دریافت شد، به‌زودی با شما تماس می‌گیریم", with the call button), so refreshing never sends it twice. (6) The farm-visit form says that visits are only in Gonbad-e Kavus county and that the fee depends on distance and access and is told after the call; no fee is shown anywhere, and the switch from D9 stays off. (7) This task stores the request and nothing more: `notification_status` stays "not attempted" until the Telegram adapter (phase 3, task 2) is added. (8) The header gets a "مشاوره" link, and the product page a link to ask an expert about the product. CONFIRMED (task 1 merged). Details and costs in `docs/DECISIONS.md`. |
| D42 | The Telegram notification adapter (`apps/consultations/notifications.py`). Resolves D3: the store's own Telegram bot, chosen as the cheapest channel. `send_consultation_notification()` formats a Persian message (kind, name, phone, the crop if set, the address or message text or both depending on what is filled in, and the Jalali time the admin inbox already shows) and sends it with one plain HTTPS call to the Bot API (`urllib`, no new dependency). Two settings, `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`, read from the environment; with either one empty nothing is attempted and the request is stored as not-attempted with a Persian reason -- never an error. The request is saved first; the notification runs after, wrapped so that any failure of its own (unreachable, a bad answer, Telegram's own refusal, or a bug in the notifier itself) is stored as failed and never costs the customer the thank-you page. The bot token never reaches a log line, an exception shown anywhere, or the reason stored on the request. **Approved (merged 2026-11-08).** Details and costs in `docs/DECISIONS.md`. |
| D43 | The experts page at `/experts/` and the contact and location page at `/contact/` (`apps/pages/views.py`, `templates/pages/experts.html`, `templates/pages/contact.html`), plus `SiteSettings.map_image`, a `WebPImageField` (800 px, about 60 KB budget, no thumbnail). The experts page shows every expert in admin order; degree, role, experience and specialty each render only when filled in, so the two real profiles need no per-person code. The contact page shows the call button, the WhatsApp/Telegram/Rubika buttons (each hidden while its setting is empty), the address and hours, and the map block (image plus Google Maps and Iranian-app links, each hidden while empty); plain anchors only, nothing loaded from other sites. Header and home page link to both pages. Tap counting (D16) was deliberately not part of this task. **Approved (merged 2026-11-19).** |
| D44 | Resolves D16. A small own-database tap counter, `ClickEvent` (kind, page path, created time -- no personal data), plus a redirect-through view, `core:track_click`, that every call/WhatsApp/Telegram/Rubika button now points at instead of the real destination. One GET: look up the destination from `SiteSettings`, log one `ClickEvent`, redirect with a plain 302 -- no JavaScript needed, which matters for the weak-signal phones many visitors use. The destination is always read from `SiteSettings` server-side, never taken from the request, so this is not an open redirect. A new template tag, `{% click_url 'call' %}` (`apps/core/templatetags/clicks.py`), builds the href and attaches the current page's path as `?from=`, read back by the view -- not the Referer header, which browsers often strip. A small read-only admin page lists the events, filterable by kind. **Approved (merged).** |
| D45 | The real home page at `/` (`apps/pages/views.py`, `templates/pages/home.html`), replacing the phase 2 placeholder, with no queries of its own. (1) A one-line Persian pitch (what the store sells, free consultation), then a row of four plain-link cards to the product list, the experts page, the consultation form and the contact page. (2) No hero, no second store name and no call button of its own: the store name is already in the header and the call button is always in the call bar and the header (D44); the footer no longer repeats the number, so repeating them only pushed the cards down on a phone. (3) The header menu (محصولات، کارشناسان، مشاوره، تماس با ما) is left off the home page only, through a `nav` block in `base.html` that the home page empties, because the four cards carry the same links. Every other page keeps the menu. (4) No price. Articles are not teased yet: their public pages do not exist (phase 4, task 3). The page has no `<h1>`, since the header shows the store name as a link; making it a site-wide `<h1>` is a separate change. **Approved (merged).** |
| D46 | The public articles pages (`apps/articles/views.py`, `urls.py`, `context_processors.py`, `templates/articles/`). (1) `/articles/` lists the published articles (`Article.objects.published()`, D34), newest first, as cards with the thumbnail (when there is a cover), the title, the season and the Jalali date. Season chips ("همه" plus the seasons that have a published article, in season order) appear only when more than one season has articles; `?season=<value>` narrows the list, and an unknown or unoffered value is ignored, not a 404. One query, no pagination. With nothing published the page says so and shows the call button. (2) `/articles/<str:slug>/` (`<str:slug>` because slugs keep Persian letters, as in D40) shows the title, season, Jalali date, the full cover when there is one, and the body as paragraphs (a blank line starts a new one, single line breaks inside a paragraph are kept, nothing is rendered as HTML), then a link to ask an expert. A draft, an unpublished or a missing slug renders `article_not_found.html` with HTTP 404 and the call button. (3) The section stays hidden (D11): a lazy context variable `has_articles` (`Article.objects.published().exists()`) decides whether the header menu shows «مقالات» and whether the home page shows a full-width articles card under the four cards (changed in phase 4, task 5: it was a small text link, which looked out of place next to the cards; same classes as the grid cards, so `site.css` is unchanged). (4) No new Tailwind classes were needed, so `site.css` did not change. **Approved (merged 2026-11-28).** |
| D47 | The staff stock page at `/staff/stock/` (`apps/staff_panel/`, `templates/staff_panel/`, `static/js/stock.js`), Habibollah's most frequent job (D2). (1) Access: a logged-in account that is staff **and** has the `catalog.change_product` permission. Someone not logged in is sent to the admin login (`LOGIN_URL = "admin:login"`, so it follows `DJANGO_ADMIN_URL`) and back afterwards; a staff account without the permission gets a 403. Habibollah's account is made by hand in the admin with those two things. (2) The page lists every product, alphabetical, with the public search (D38) in a box; no filter by type, no pagination, no photos. Alphabetical and not available-first, so a row stays where it is when its button is tapped. Each row shows the names, the type, a text badge and one large button that asks for the opposite state. (3) The button posts the state it wants (`available` = 1 or 0), not "flip", so a double tap or an old page can never turn it the wrong way; it is POST-only, CSRF-protected, and writes only `is_available` and `updated_at`. (4) It works with no JavaScript: the server redirects back to the same row (`#product-<pk>`), keeping the search. `static/js/stock.js` (plain ES5) sends the same form in the background with `X-Requested-With: fetch`, the server answers with just that row (`_row.html`) and the script swaps it in; a failure shows a Persian message, an expired login reloads into the login page. (5) The page is `noindex`, has no public menu, and adds no Tailwind classes (`site.css` unchanged). **Approved (merged 2026-11-30).** |
| D48 | The header leaves when the visitor scrolls down and comes back when they scroll up a little (`templates/base.html`, `static/js/header.js`). (1) The header is `sticky top-0` on every page, the stock page and landscape phones included, with the same `z-10` as the call bar. (2) `header.js` (plain ES5, about 1 KB, loaded with `defer` from our own site) adds or removes one class, `-translate-y-full`, which slides the header up out of view. The class is named in the header's `data-hide` attribute, so the template carries it and Tailwind builds it. (3) Rules: the header is always shown while the page is within its own height of the top; it hides after a move down of more than 8 px and shows again after a move up of more than 8 px; smaller moves are ignored; the bounce iOS allows past the top and bottom is not counted; keyboard focus inside the header shows it. (4) Without the script (blocked, not loaded, an old browser) the header just stays sticky and visible. (5) `motion-reduce:transition-none`: no slide for people who ask their phone for less motion. (6) `scroll-pt-28` on `<html>`, so a row reached through `#product-<id>` on the stock page is not left under the header. (7) New Tailwind classes (`top-0`, `transition-transform`, `-translate-y-full`, `motion-reduce:transition-none`, `scroll-pt-28`), so `static/css/site.css` is rebuilt and committed. **Approved (merged).** |
| D49 | The site-styled 404 and 500 pages (`templates/404.html`, `templates/500.html`). (1) Django's own convention: two templates in the root `templates/` folder, found by name. No `handler404` or `handler500`, no new settings. They show only with `DEBUG` off. (2) `404.html` extends `base.html`: Django renders it with the request, so the header menu, the call bar, the site settings and `has_articles` all work. The card has a leaf icon (the product placeholder's path, inline SVG), the title, a short message, the call button and two quiet links (products, home), spaced evenly by one `gap-4` column with `py-6` inside the card's own padding. The call button is the tracked one (D44, the missing address is recorded as the page) and is shown from 48rem up (`hidden md:inline-flex`, like the header's): phones already have the bottom call bar, so the card does not repeat it there. On wide screens the header's own call button is left off this page (an empty `header_call` block in `base.html`, the same pattern as `nav` on the home page), so the card's button is the only call button there. Its label keeps a gap with `gap-2` on the button, not a margin on the number, because a margin-start on an `dir="ltr"` span lands on the wrong side; the number stays in an LTR span. It covers addresses no view claims and `Http404` raised anywhere else (an unknown tap kind, a missing staff product). The product and article pages keep their own not-found pages (D40, D46). The status code stays 404. (3) `500.html` is standalone, on purpose: Django renders it with no context and no request, and it may be shown because the database failed. It extends nothing, reads no settings, uses no context variable, makes no queries, has no tracked link and reverses no address (a broken URL configuration could be the cause), so home is a plain `/`. It has a short calm message with no technical detail and three actions: a plain `tel:` call button (the store number is typed in, D5; a test pins it to the `SiteSettings` default), a try-again link (an empty `href`, which reloads the page that failed, no JavaScript) and a home link. It is a smaller version of the 404 card with the same leaf and the same green button. `site.css` is linked for the font and the full look; an inline style element carries the critical look (background, text colour, `direction: rtl`, the card, the button's padding, radius and green), so the page is still tidy if the stylesheet does not load. (4) Development only: `/__errors__/404/` and `/__errors__/500/` in the existing `DEBUG` block of `config/urls.py`, to look at both pages without turning `DEBUG` off. (5) Product category links on the 404 were considered and left out: they need a query (the product types) that the context processors do not make, and Django's default 404 handler has no view code of ours to make it, so it would need a custom `handler404`, which this decision avoids. (6) No new Tailwind classes: only classes already in `site.css`, so it should not change. **Approved (merged).** |
| D50 | Pillow security and upload hardening (`requirements/base.txt`, `apps/core/images.py`). (1) Dependabot reported 56 alerts, all on Pillow 11.3.0, 5 of them critical. No Pillow 12 release fixes them all, 13.0.0 does, so the requirement is `Pillow>=13.0.0,<14`. (2) Uploads are opened with `Image.open(file, formats=sorted(ALLOWED_FORMATS))`, so only the JPEG, PNG and WebP readers run on an upload. A GIF, BMP or TIFF now fails at open, so "not a valid image" and "only jpg, png or webp" are one message (`NOT_AN_IMAGE`). (3) Only logged-in staff can upload (the admin forms for product, expert, article and map images); no public form takes a file. Django's own admin image field still opens uploads with all formats before our validator runs; replacing it is a possible follow-up, not done. (4) The project is developed on Python 3.14.7; the supported range is "3.13 or newer", so D18's 3.13 is the floor, not a ceiling. CONFIRMED (task 5b merged). Details in `docs/DECISIONS.md`. |
| D51 | The store emblem as the header logo and the tab icon. (1) The emblem (without the store name) is cut from the supplied logo PNG with a soft alpha matte and saved as `static/img/logo-emblem.webp` (84 x 112 px, lossy WebP with alpha), `static/img/favicon-32.png` (32 px, transparent background) and `static/img/apple-touch-icon.png` (180 px, opaque white). (2) In the header the emblem is a decorative span (30 x 40 px, `aria-hidden`) with the file as its background, left of the store name, which stays real text in the same link. (3) `templates/base.html` gets a `meta_description` block (default: the store name, the town, what it sells and free consultation, no price) and the two icon links. (4) `/favicon.ico` redirects (302) to the tab icon in `config/urls.py`. (5) No new Tailwind classes: `static/css/site.css` is unchanged (the old and the new `base.html` give byte-identical CSS with the pinned Tailwind). **Proposed in phase 4, task 6a, counts as approved once merged.** Details and costs in `docs/DECISIONS.md`. |
| D52 | Product fields fit the real product notes: the expiry date no longer needs a production date (replaces that part of D29); optional expiry year (Gregorian) and shelf life in months, with the expiry date worked out only when the production date is also entered; importer optional (changes D28); optional composition text; dosage keeps its line breaks and ranges are typed with «تا»; the Jalali fields get no year-range check; runs of numbers such as 0-46-40 are displayed left to right. **Proposed in phase 4, task 6b, counts as approved once merged.** |

Other agreed technical points: self-hosted Vazirmatn font and no third-party scripts, images converted to WebP on upload, Docker Compose with Nginx, Gunicorn and PostgreSQL, a staging copy for Habibollah's trial, notification adapter with one implementation per channel.

## 7. Planned features (approved scope, not built)

Public site: nothing is left except fitting the models to the real products (6b) and the visual pass with real photos (6c); the emblem, tab icon and page description are delivered (6a), and so are the site-styled 404 and 500 pages (task 5). Staff side: the stock page (task 4). Already built: the articles list and article pages (hidden from the menu until the first article is published), the real home page, the catalog pages, the sticky call bar, the two consultation forms, the experts page, the contact and location page with the WhatsApp/Telegram/Rubika buttons and the map links, and tap counting on every one of those buttons. No FAQ section (decided 2026-11-03).

Staff side: the mobile stock page is built (task 4). Still to come: nothing beyond what the Django admin already does (product add and edit, crop/pest/type management, the inbox of consultation requests with a "handled" mark). A one-tap "handled" button on a staff page is possible later.

Search: Persian-aware. It normalizes ی/ي, ک/ك, digits, ZWNJ and the forms of alef (آ/ا) so products are found however someone types. Stored text keeps its correct spelling.

## 8. Open questions

| # | Question | Notes |
|---|---|---|
| D4 | Hosting and domain. | Moeid parked this. Only blocks deployment. A .ir domain needs registration details of an Iranian owner; verify requirements before choosing. |
| Usernames | Telegram username and Rubika link for the store. | Moeid created the accounts (2026-11-03); the two values still have to be typed into the site settings. The settings page already has the two fields (Telegram username, Rubika link pasted as given by Rubika, so we don't guess its format), and each button stays hidden while its field is empty. |
| Tags and list | When the product list and the crop/pest tags will be ready. | Moeid will ask his father to prepare them. Habibollah prepares the product information. |
| D7 | Which batch's dates to show when two batches are in stock. | Default is the earlier expiry. Needs the client's confirmation. |
| Logo | An SVG version of the logo, if one is ever made. | The emblem from the supplied PNG is in since task 6a (D51), and the father approved the logo as it is. An SVG would replace the three image files under the same names. |
| Sorting | Whether the database sorts the real Persian product names the way a Persian reader expects. | The list sorts by trade name in PostgreSQL (D39). Check with the real products once Habibollah's list exists. |
| Map | The store's exact location, and which Iranian map app to link. | Location comes from the client. The settings page has fields for the Google Maps link, the Iranian app's name and link, and, since task 3, the static map image (`SiteSettings.map_image`). The screenshot itself is still to collect. |
| FAQ | Customers' common pre-purchase questions. | Decided 2026-11-03: no FAQ section. `FaqItem` stays in the code and admin, unused, and no page or link is built for it. |
| Inbox taps | How many taps Habibollah needs to mark a request handled. | In the admin it is: tick the row, pick the action, press go (or change the status on the request page). A one-tap button belongs to the staff panel in phase 4; decide there. |
| Error pages | The 400, 403 and CSRF-failure pages are unstyled (Django's plain ones); staff without the stock permission see the plain 403. | Follow-up after D49, no task yet. |
| Error pages, proxy | Nginx `error_page` for 502 and 504 (Gunicorn down), where Django never runs. | Planned for phase 6 (deployment); the 500 page can be reused as the static file. |
| Store number in the 500 page | `templates/500.html` has the number typed in (D49). | Changing the phone number in the admin also means editing that file. |
| Real product data | Fields fitted in task 6b (D52). Still to check on the back labels: importer, manufacturer and country where the notes lack them. |

## 9. Content still to collect

- Product list with all fields from section 5, and product photos.
- New photos of the store and of both experts.
- Google Maps location of the store.
- Photos of the back labels of the products (manufacturer, importer, dates, dosage), to settle the "Real product data" questions in section 8.
- Domain name and hosting (D4).

## 10. Next steps

1. Moeid applies the phase 4, task 6a files, runs `pytest`, checks `git diff static/css/site.css` is empty, looks at the header at phone and desktop width and at the tab icon in a browser, and merges to `main`. Merging approves D51.
2. In the admin, make Habibollah's account: tick "staff" and give it the "Can change product" permission (and nothing else is needed for the stock page). Try the stock page from his phone.
3. He asks his father to prepare the product list and the crop/pest tags.
4. Moeid applies task 6b, runs `python manage.py migrate` and `pytest`, then enters the real products. Then 6c, the visual pass, once real photos and the map screenshot exist.

## 11. Where the detail lives

- `docs/ARCHITECTURE.md`: stack, components, data model, key flows, security, deployment.
- `docs/PROJECT_STRUCTURE.md`: what every planned file and directory is for.
- `docs/DECISIONS.md`: the log of approved decisions, with notes and open items.
- `docs/AGRICULTURAL_PHARMACY_REQUIREMENTS.md` (round 1) and `docs/REQUIREMENTS_ROUND_3_UPDATE.md` (round 3) are in the repository. The round 2 update and the follow-up question files live outside it, with Moeid.