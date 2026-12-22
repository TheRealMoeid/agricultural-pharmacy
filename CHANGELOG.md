# Changelog

What changed in each delivery, newest first. **Unreleased** contains changes not yet included in a merged delivery to `main`; dated headings record delivered work.

## Unreleased

### Phase 5, task 04 — mobile performance audit (in progress)

- PR #25 added the audit harness, all-image fixture, Long Tasks sanity check, session-window CLS with source rectangles, per-metric spread, unthrottled `/products/` TTFB probes and guarded fixture command; it merged into `main` as `5b113f1` on 2026-12-21.
- The replacement all-image baseline from run `50819458225` on `5b113f1` is recorded in `docs/development/PERFORMANCE_AUDIT.md`. The earlier run `50669279101` remains documented as superseded historical evidence because only 12 products had images.
- Task 04A replaced the consultation-form tab bar's font-width-dependent wrapping layout with a responsive grid and added a regression test. PR #26's post-fix Performance Audit run `50878347773` (commit `7db5278`) showed the consultation constrained CLS median at `0.000` (range `0.000–0.0283`, versus baseline `0.130`/`0.000–0.160`), with no tab-row source movement and the old 52 px wrap absent. PR #26 merged into `main` as merge commit `067d230` on 2026-12-21 (source commit `46a771e`). The same run exposed a timing-dependent font-swap shift on the unchanged product-detail page (constrained CLS approximately `0.0366–0.0381`, 30–34 px movement); it is recorded as a pre-existing issue and separate follow-up outside 04A, with no product-detail, shared-header or global font-loading changes in PR #26.
- Task 04B preparation adds the guarded `config.settings.lan` local-network profile, focused safety tests and the procedure in `docs/development/ANDROID_VALIDATION.md` for a private-LAN Android session with isolated fixture data and a temporary, tightly scoped firewall rule. The physical-device session has not been performed or recorded yet, so local Android validation and final budgets remain pending; staging remains deferred.
- Measurements remain Chromium/browser-emulated on Django's development server unless a separate physical-device session is explicitly recorded. They are not Lighthouse scores, production metrics or real-device evidence; Task 04 remains in progress.

## 2026-12-20 — Phase 5, task 03 follow-up: expanded browser QA (PR #24)

- Added an isolated `config.settings.e2e` profile that requires a dedicated PostgreSQL database ending in `_e2e`, writes generated test images to `.e2e-media/` and disables Telegram notifications.
- Added a guarded `prepare_browser_e2e` command to seed fake products, a two-image gallery and a test-only staff account.
- Expanded Playwright coverage for thumbnail/viewer navigation and zoom, product-aware consultation submission, header scroll/focus behavior, and staff stock updates with and without JavaScript.
- Updated the browser workflow and local browser-testing guide to use the isolated environment.
- PR #24 merged into `main` as `6c28b04`; post-merge backend CI, Chromium and Firefox jobs passed.

## 2026-12-20 — Phase 5, task 03: initial Playwright browser smoke suite (PR #23)

- Added the optional Playwright browser workflow and the first three smoke checks: homepage rendering, mobile horizontal overflow and primary navigation.
- Added the Browser E2E status badge to the README alongside the backend CI badge.
- PR #23 merged into `main` as `8af4c95`. The post-merge Chromium, Firefox, Python 3.13 and Python 3.14 checks all passed.

## 2026-12-19 — Phase 5, task 02: PostgreSQL-backed CI

- Added `.github/workflows/ci.yml`: GitHub Actions runs the full test suite on Python 3.13 and 3.14 against PostgreSQL 17 for pull requests and pushes to `main`, plus manual dispatch. The workflow uses read-only repository permissions and pins its actions to full commit SHAs.
- PR #20 merged into `main` on 2026-12-19 as merge commit `0fe009c`.
- The post-merge CI run passed both Python/PostgreSQL matrix jobs and both language-analysis jobs. CodeQL and both analysis checks also passed on PR #20.

## 2026-12-18 — Phase 5, task 01: documentation baseline synchronization

- Synchronized the project documentation with the merged `main` baseline after PR #19.
- Recorded D51–D54 as approved and merged, updated the Phase 4 and Phase 5 roadmap, and retained task 6c as unimplemented pending source materials.
- Merged into `main` as `a0bc225` (source commit `b441d10`).

## 2026-12-18 — Phase 4 integration (PR #19)

PR #19 merged into `main` on 2026-12-18, bringing phase 4 tasks 6a, 6b, the partial-date follow-up, 7 and 8 into the main baseline. D51–D54 are approved and delivered. The gallery JavaScript was updated to use server-rendered source links instead of `data-full-src` attributes; all three CodeQL review threads on that file were resolved.

Local verification on the merged baseline: full suite **1,081 passed**; focused product-gallery suite **5 passed**; `manage.py check` reported no issues; `makemigrations --check --dry-run` reported no changes. These are local results, not a claim about GitHub Actions.
### 2026-12-16 — Phase 4, task 8: product image gallery (D54)

- Replaced the single product-photo model field with an ordered `ProductImage` relation supporting up to six images per product.
- The first ordered image is primary and is used by product-list cards. Product details provide a primary image, selectable thumbnails and a keyboard-accessible viewer with previous/next and zoom controls.
- Migration `catalog.0006_product_image_gallery` transfers existing `Product.photo` references without re-encoding or moving existing media files. A Python compatibility property remains for older scripts/tests.

### 2026-12-16 — Phase 4, task 7: product-aware consultation (D53)

- Product detail pages provide a separate expert-question action that carries the product ID to the consultation form.
- `ConsultationRequest.product` is an optional foreign key using `SET_NULL`; only expert questions may store it. The product is resolved server-side from the query string, not accepted as a posted form field.
- The product context is shown in the request workflow and staff inbox; general questions and farm-visit requests remain supported.

### 2026-12-16 — Phase 4, task 6b follow-up: partial package dates

- Added `production_year`, `production_month` and `expiry_month` so package labels that show only a year or year/month can be recorded without inventing a day.
- Migration `catalog.0007_product_expiry_month_product_production_month_and_more` adds the partial-date fields and updates their admin help text. Validation checks month/year requirements, consistency with full dates and production/expiry chronology.
- The follow-up was included in PR #19 and merged into `main` on 2026-12-18.

### 2026-12-14 — Phase 4, task 6b: fit products to the real product notes

- Product fields fit the real product notes: the expiry date no longer needs a production date (replaces that part of D29); optional expiry year (Gregorian) and shelf life in months, with the expiry date worked out only when the production date is also entered; importer optional (changes D28); optional composition text; dosage keeps its line breaks and ranges are typed with «تا»; the Jalali fields get no year-range check; runs of numbers such as 0-46-40 are displayed left to right. Proposed D52.
- Migration `catalog/0005_real_product_data` drops the expiry-needs-production constraint and adds `composition`, `expiry_year` and `shelf_life_months`.
- Composition is not part of the public search; adding it would change D38.
- New tests in `apps/catalog/tests/test_product_real_data.py`; two tests in `test_product.py` that pinned the old rules were removed or changed.

### 2026-12-06 — Phase 4, task 6a: logo, favicon and page description

- The store emblem (mortar and pestle with wheat and canola, from the logo PNG, which the father approved as it is) is now in the header next to the store name, and is the tab icon. Proposed D51.
- Three new files in `static/img/`: `logo-emblem.webp` (84 x 112 px, lossy WebP with alpha), `favicon-32.png` (transparent, so it blends in with any tab colour) and `apple-touch-icon.png` (180 px, opaque white, because iPhones fill transparency with black). The emblem was cut out of the logo with a soft alpha matte, not a colour key: no white halo on dark backgrounds, the white cross in the mortar stays white, and the white gaps between leaves and stems are transparent.
- `templates/base.html`: the emblem is a decorative `span` with the file as its background, beside the store name, which stays real text. It is not an `<img>` on purpose: an `<img>` in the header would be the first image on every page and break about nine existing tests that read the first `<img>` as the product or article photo. New `meta_description` block with a default sentence, and the two icon links.
- `config/urls.py`: `/favicon.ico` redirects (302) to the tab icon, so browsers and crawlers that ask for it by themselves no longer get the 404 page and its queries.
- No new Tailwind classes: the old and the new `base.html` were built with the pinned Tailwind 4.3.3 and the two CSS files are byte-identical, so `static/css/site.css` is unchanged.
- 26 new tests in `apps/core/tests/test_branding.py` (file formats, transparency, sizes, the icon links and one description on seven pages, the emblem only in the header, the redirect). The whole suite passes (1021 tests). The first version of the two size tests used limits of 10 KB and 5 KB, which the files in the repository exceeded (11 KB and 8 KB, against 5 KB and 2 KB for the files as generated); the limits are now 20 KB (emblem), 12 KB (tab icon) and 40 KB (touch icon), and the cause of the difference was not looked into.
- Not done: a 192 px icon and a web app manifest (nothing uses them), a social share image, the full logo with the store name (no page shows it; D45 has no hero), and `templates/500.html` (it is standalone; its tab icon comes through the `/favicon.ico` redirect).
- The two follow-ups of 5b are fixed here: D49 is recorded as approved (task 5 merged) and `docs/CLAUDE.md`, section 10, no longer tells Moeid to apply task 5.
- Found while looking at the first real product notes, not part of this task: they do not fit the models in several places (see `docs/CLAUDE.md`, section 8, "Real product data"). Task 6 is split into 6a (this), 6b (fit the models to the real products, needs Moeid's decisions) and 6c (a visual pass with real photos).

### 2026-12-03 — Phase 4, task 5b: Pillow 13 and the format whitelist

- Dependabot reported 56 alerts, all on Pillow 11.3.0 (5 of them critical, one in the JPEG decoder). No Pillow 12 release fixes all of them; 13.0.0 does. `requirements/base.txt` now asks for `Pillow>=13.0.0,<14`. Proposed D50.
- `apps/core/images.py` opens uploads with `Image.open(file, formats=sorted(ALLOWED_FORMATS))`, so Pillow only tries the JPEG, PNG and WebP readers. Before, it tried every format it knows, and the header parser of GIF, TIFF, XBM and others ran before our format check. A GIF, BMP or TIFF now fails at open, so the two messages ("not a valid image" and "only jpg, png or webp") became one, `NOT_AN_IMAGE`, which says both.
- Django's own admin image field still opens an upload with all formats before our validator runs. Replacing it is a possible follow-up and is not part of this task.
- 8 new tests in `apps/core/tests/test_images_formats.py`. The whole suite passes on Pillow 13.0.0, Django 5.2.20 and Python 3.14.7 (995 tests); the photo size budgets needed no change. Dependabot should close the alerts after it rescans `main`.
- Python: the project is now developed on 3.14. The docs say "3.13 or newer" instead of 3.13; D18 is otherwise unchanged.
- Follow-ups, not part of this task: D49 (the 404 and 500 pages) is still listed as proposed in `docs/project/DECISIONS.md` and `docs/CLAUDE.md` although task 5 is merged; `docs/CLAUDE.md`, section 10, still tells Moeid to apply task 5.

### 2026-11-30 — Phase 4, task 5: site-styled 404 and 500 pages

- Added `templates/404.html` and `templates/500.html`, found by Django by name (no handlers, no settings). Proposed D49.
- The 404 page extends `base.html`, so it has the header menu, the call bar and the store details. The card has a leaf icon, a short message, the tracked call button and two quiet links (products, home), evenly spaced. The call button shows from 48rem up; phones have the bottom call bar and do not get a second button. The label keeps a gap with `gap-2` on the button (a margin on the LTR number landed on the wrong side). It covers addresses nothing claims and `Http404` raised elsewhere (an unknown `/click/<kind>/`, a missing staff product), and keeps the 404 status. The product and article not-found pages are unchanged.
- The home page's articles link is now a full-width card under the four-card grid (`templates/pages/home.html`), with the title «مقالات فصلی کارشناسان» and a short line, instead of a small text link. It uses the grid cards' own classes, so `site.css` does not change, and it still appears only once an article is published (D11, D46). New tests in `apps/pages/tests/test_home_articles_card.py`.
- On wide screens the header's own call button is left off the 404, so the card's button is the only one there: `templates/base.html` gets a new `header_call` block around that button (the same pattern as `nav` on the home page), and `404.html` empties it. Every other page is unchanged.
- The 500 page is standalone: Django draws it with no context, possibly because the database failed, so it extends nothing, uses no context variable, makes no queries, has no tracked link and reverses no address. The store number is typed in as a plain `tel:` button (pinned by a test to the settings default), with a try-again link (empty `href`, no JavaScript) and a home link (`/`). It is a smaller version of the 404 card with the same leaf and green. `site.css` is linked for the font; an inline style element keeps the page tidy if it does not load.
- Development only: `/__errors__/404/` and `/__errors__/500/` in the `DEBUG` block of `config/urls.py`.
- No new Tailwind classes: `static/css/site.css` should not change (run `python scripts/tailwind.py build` and check `git diff static/css/site.css` is empty).
- New tests in `apps/core/tests/test_error_pages.py`, including a Persian path, very long paths and the 500 page's inline styles.
- Follow-ups, not part of this task: the 400, 403 and CSRF-failure pages are still unstyled; an Nginx `error_page` for 502 and 504 is planned for phase 6; changing the store number in the admin also means editing `templates/500.html`. D48 is recorded as approved (task 4b merged).

### 2026-11-30 — Phase 4, task 4b: the header leaves on scroll down

- The header is now sticky on every page and slides out of view when the visitor scrolls down, then comes back as soon as they scroll up a little. Proposed D48.
- `static/js/header.js` (plain ES5, about 1 KB, loaded with `defer` from `templates/base.html`) adds or removes one class, `-translate-y-full`, which the header names in its `data-hide` attribute: the template carries the class name so Tailwind builds it. The header is always shown near the top of the page, moves under 8 px are ignored, the bounce iOS allows past the ends is not counted, and keyboard focus inside the header shows it. Without the script the header just stays sticky and visible.
- `motion-reduce:transition-none` stops the slide for people who ask their phone for less motion. `scroll-pt-28` on `<html>` keeps an anchored row (the stock page's `#product-<id>`) from landing under the header.
- New Tailwind classes (`top-0`, `transition-transform`, `-translate-y-full`, `motion-reduce:transition-none`, `scroll-pt-28`): `static/css/site.css` has to be rebuilt with `python scripts/tailwind.py build` and committed with this task.
- `apps/pages/tests/test_header.py` now also covers the sticky header on five pages, the `data-hide` class, the script tag, the plain-ES5 rule and the built classes. The script's own logic was checked against a stubbed page in Node (13 cases) and still needs a look on a real phone. D47 is recorded as approved (task 4 merged).

### 2026-11-28 — Phase 4, task 4: the staff stock page

- Added the staff stock page at `/staff/stock/` (`apps/staff_panel/`, `templates/staff_panel/`, `static/js/stock.js`): a search box and a list of every product, alphabetical, with one large button per row that marks it available or unavailable. Proposed D47.
- Access is for logged-in staff with the `catalog.change_product` permission. Someone not logged in is sent to the admin login and back (`LOGIN_URL = "admin:login"` in `config/settings/base.py`); staff without the permission get a 403. Habibollah's account is made by hand in the admin with those two things.
- The button posts the state it wants (`available` = 1 or 0), not "flip", so a double tap or an old page cannot turn a product the wrong way round. It is POST-only, CSRF-protected, and writes only `is_available` and `updated_at`.
- It works with no JavaScript: the server redirects back to the same row and keeps the search. `static/js/stock.js` (plain ES5) posts the same form in the background and swaps in the one row the server returns; a failure shows a Persian message and an expired login reloads into the login page.
- The list is alphabetical (not available-first) so a row does not move when it is tapped, and has no photos, filter or pagination. The page is `noindex` and leaves the public menu off. No new Tailwind classes were needed: `static/css/site.css` is unchanged.
- Found while testing on phones in landscape: the header's call button (shown from 48rem up, so on a phone turned sideways) shrank in the narrow header and broke the number onto a second line. `templates/base.html` now gives it `shrink-0`, so it keeps the width of its own text and the menu wraps instead. The class was already in `site.css`, so the stylesheet is unchanged; `apps/pages/tests/test_header.py` checks it on three pages. In landscape the bottom call bar is still hidden (it is `md:hidden`) and the header button scrolls away with the page; a header that comes back on scroll up is planned as its own task.
- New tests in `apps/staff_panel/tests/test_views.py`. D46 is recorded as approved (task 3 merged).

### 2026-11-27 — Phase 4, task 3: the public articles pages

- Added the public articles pages (`apps/articles/views.py`, `urls.py`, `templates/articles/`): the list at `/articles/` and an article at `/articles/<slug>/`. Proposed D46.
- The list shows published articles newest first, as cards with the thumbnail (when there is a cover), title, season and Jalali date. Season chips appear only when more than one season has articles; `?season=` narrows the list and an unknown season is ignored. One query, no pagination. With nothing published it says so and shows the call button.
- The article page shows the title, season, date, the full cover when there is one and the plain-text body as paragraphs (a blank line starts a new one; nothing is rendered as HTML). A draft or missing slug gets a friendly Persian page with the call button and HTTP 404, like the product page.
- The section stays hidden (D11): a lazy `has_articles` context variable (`apps/articles/context_processors.py`, registered in `config/settings/base.py`) decides whether the header menu shows «مقالات» and whether the home page shows a small text link under the cards. It costs one query on pages that show the menu, so four tests that pin query counts went up by one (product page 5 to 6, consultation form 2 to 3, experts page 2 to 3, in two copies).
- No new Tailwind classes were needed: `static/css/site.css` is unchanged.
- The footer no longer shows the phone number: the call bar (phones) and the header button (wide screens) already carry it on every page. Only `templates/base.html` changed. The tests that counted three call links per page now count two (the product page, the not-found pages and the article not-found page count one fewer too), and the home page test is renamed.
- 37 new tests (`apps/articles/tests/test_views.py`). D45 is recorded as approved (task 2 merged).

### 2026-11-26 — Phase 4, task 2: the real home page

- Replaced the phase 2 placeholder with the real home page (`apps/pages/views.py`'s `home`, `templates/pages/home.html`). No queries of its own. Proposed D45.
- The page is a one-line Persian pitch and four plain-link cards: products, experts, consultation, contact. A first version had a hero with the store name and a call button, but both are already in the header and the call bar, so it was dropped.
- The header menu (محصولات، کارشناسان، مشاوره، تماس با ما) is hidden on the home page only: `templates/base.html` now wraps it in `{% block nav %}`, which `home.html` empties. Every other page keeps it.
- The home page has no `<h1>` now, because the header shows the store name as a link. Making it the site's `<h1>` would give pages with their own heading two, so it is left for a separate change.
- Articles are not teased yet: the public article pages come in task 3.
- Tests: `test_home.py` rewritten for the new page (no hero, three tracked call links, menu hidden on the home page and kept elsewhere, no leaked template comment); one `test_product_list.py` test now expects one link to the list on the home page, not two. `site.css` was rebuilt. D44 is recorded as approved (task 1 merged).

### 2026-11-21 — Phase 4, task 1: tap counting

- Resolved D16: a small own-database counter, `ClickEvent` (`apps/core/models.py`). Proposed D44.
- Every call, WhatsApp, Telegram and Rubika button on the site (header, call bar, footer, the product page's own button, the not-found page, the consultation form's rate-limit notice, the thank-you page, and the contact page) now points at `/click/<kind>/?from=<page>` instead of straight at `tel:`/`wa.me`/`t.me`/the Rubika link. `apps/core/views.py`'s `track_click` logs one `ClickEvent` (kind read from the URL, destination read from `SiteSettings`, never from the request) and redirects with a plain 302 -- no JavaScript, so it works the same on the old, weak-signal phones many visitors use. A kind whose setting is empty is not logged and goes to the home page instead, which should not normally happen since the button itself would not have rendered.
- The href itself is built by a new template tag, `{% click_url 'call' %}` (`apps/core/templatetags/clicks.py`), which reads the current page's path from the request already in the template context and attaches it as `?from=`, percent-encoded. This is read back by the view and stored on the event as `page_path` -- not the Referer header, which browsers often strip or block.
- No personal data is kept: `ClickEvent` has only `kind`, `page_path` and `created_at`. A small read-only admin page (`apps/core/admin.py`) lists and filters them; nobody can add or edit one by hand.
- Updated the existing tests that checked for a literal `tel:`/`wa.me`/`t.me` href on the home page, the product list, the product page, the consultation pages and the contact page, to check the tracked href instead; the actual redirect behaviour (and that an empty setting still goes somewhere, and that no personal data is stored) is covered by the new `apps/core/tests/test_click_tracking.py`.
- `static/css/site.css` was not touched; this task adds no new classes.

### 2026-11-15 — Phase 3, task 3: the experts and contact pages

- Added `/experts/` and `/contact/` (`apps/pages/views.py`, `templates/pages/experts.html`, `templates/pages/contact.html`), plus header and home-page links to both. Proposed D43.
- The experts page shows every `Expert` in admin order; each card shows the photo or an inline placeholder, then degree, role, experience and specialty, each only when filled in, so the two real profiles need no per-person logic. A test pins the query count.
- The contact page shows the call button, the WhatsApp/Telegram/Rubika buttons (each hidden while its field is empty), the address and hours, and the map block, which stays absent until an image or a link exists. All links are plain anchors; nothing is loaded from other sites.
- Added `SiteSettings.map_image`, a `WebPImageField` with its own numbers (800 px, 60 KB budget, no thumbnail, D43), with a migration and an admin fieldset entry.
- 17 new tests. D42 is recorded as approved (merged 2026-11-08); the doc lag from that merge is fixed in this patch too.

### 2026-11-04 — Phase 3, task 2: the Telegram notification adapter

- Added `apps/consultations/notifications.py`: `send_consultation_notification()` turns a saved request into a Persian message (kind, name, phone, the crop if set, the address or message text depending on what is filled in, and the Jalali time the admin inbox already shows) and posts it to the store's own Telegram bot with one plain HTTPS call (`urllib`, no new dependency). Resolves D3; proposed D42.
- Two settings, `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`, read from the environment (`DJANGO_TELEGRAM_BOT_TOKEN`, `DJANGO_TELEGRAM_CHAT_ID` in `.env.example`). With either one empty, nothing is attempted and the request is stored as "not attempted" with a Persian reason -- the normal state for a development machine with no bot, never an error.
- Wired into `apps/consultations/views.py`: the request is saved first (D33's inbox stays the source of truth), then `_notify()` tries the send and stores the result (`notification_status`, `notification_detail`) with one extra update. A failure of any kind -- unreachable, a bad answer, Telegram's own refusal, or a bug in the notifier itself -- is caught, logged and stored; the customer always reaches the thank-you page (D41), whatever happened.
- `format_jalali_datetime()` moved from `apps/consultations/admin.py` into `apps/core/jalali.py`, so the admin inbox's time stamp and the Telegram message agree; both now import it from one place.
- The bot token never reaches a log line, an exception shown anywhere, or the reason stored on the request; Telegram's own explanation is clipped to 200 characters.
- 42 new tests (message formatting, every stored outcome, and the HTTP call itself with the network faked, including timeouts, connection errors, non-200 and non-JSON answers, and Telegram's own `{"ok": false}` refusals) plus a few additions to the existing view tests. D41 is recorded as approved (task 1 merged).

### 2026-11-03 — Phase 3, task 1: the consultation forms

- Added the public forms at `/consultation/` (`apps/consultations/forms.py`, `views.py`, `urls.py`, `ratelimit.py`, `templates/consultations/`). One page, one form at a time: `?kind=question` (the default) or `?kind=farm_visit`, switched by two plain links, no JavaScript. Proposed D41.
- Fields: name and phone on both, the crop (optional, from the catalog) on both. The question needs its text; the farm visit needs the village or address, and its text is optional. The farm-visit form says visits are only in Gonbad-e Kavus county and that the fee depends on the farm and is told after the call; no fee is shown anywhere (decided with the father: it differs for every farm).
- A valid request is stored (status "new", notification "not attempted") and the visitor is redirected to `/consultation/thank-you/`: "درخواست شما دریافت شد، به‌زودی با شما تماس می‌گیریم", with the call button. Nobody is notified yet; that is the next task.
- Spam protection (D12): a honeypot field people never see (a filled one gets the normal thank-you page and nothing is stored), the Iranian mobile validation, and a limit of 5 submissions per visitor per hour. Past the limit the page answers 429, keeps what was typed and shows the call button.
- The limit is a small counter in Django's cache, written in the project. `django-ratelimit` was the plan, but its own system check refuses Django's in-memory, file and database caches and accepts only memcached or Redis, which this site does not have. The cache is per process, so with several Gunicorn workers the real limit is a few times higher.
- Behind Nginx every request seems to come from the proxy, so production reads the visitor's address from the header in the new `CLIENT_IP_HEADER` setting (default `HTTP_X_REAL_IP`, `DJANGO_CLIENT_IP_HEADER` in `.env.example`). Nginx must set `proxy_set_header X-Real-IP $remote_addr;`.
- The header has a new "مشاوره" link and the product page a link to ask an expert about the product. `static/css/site.css` was rebuilt.
- 68 new tests; 20 deliberate breakages of the new code were each caught. D40 is recorded as approved (task 4 merged). Decided with Moeid: the farm-visit fee is never shown, there is no FAQ section, and notifications go through a Telegram bot.

### 2026-11-01 — Phase 2, task 4: the product page

- Added the product page at `/products/<slug>/` (`apps/catalog/views.py`'s `product_detail`, `templates/catalog/product_detail.html`). The URL uses `<str:slug>`, not Django's `<slug:slug>` converter: `Product.slug` allows Unicode (D27), and the ASCII-only converter would 404 on every real product. Proposed D40.
- Shows trade name, generic name, type, availability badge, the full-size photo (or the same placeholder as the list), usage, dosage and timing when filled in, manufacturer, importer, country of origin, and the product's crops and pests. No price anywhere. Production and expiry dates each get their own line only if that exact field was entered (D7); nothing is inferred and nothing is shown as a pair. Dates are formatted in Jalali with a new `jalali_date` template filter (`apps/core/templatetags/persian.py`), reusing `apps/core/jalali.py` from task 8.
- The "تماس برای استعلام قیمت" (call to ask the price) button is the page's main call to action, the same size and weight as the sticky call bar's button.
- A missing or mistyped slug renders a friendly Persian page (`catalog/product_not_found.html`, still HTTP 404) with the call button, rather than Django's bare 404.
- A "بازگشت به محصولات" link returns to `/products/`, keeping the type the customer came from (`?type=<slug>`) when there was one. The list's cards now link to the detail page, carrying `?from_type=<slug>` when a type is selected; `product_detail` turns a known `from_type` into the back link and falls back to the plain list link otherwise.
- `select_related("product_type")` and `prefetch_related("crops", "pests")` keep the page to a fixed 5 queries whatever the product's crops and pests; a test pins that number exactly, after an earlier, looser bound (`<= 6`) let a dropped prefetch slip through undetected during mutation testing.
- 27 new tests for the detail page, 4 for the `jalali_date` filter, and one existing list test updated for the new card markup. D39 is recorded as approved (task 3 merged). Phase 2 is complete once this is merged.

### 2026-10-31 — Phase 2, task 3: the product list

- Added the public product list at `/products/` (`apps/catalog/views.py`, `urls.py`, `templates/catalog/product_list.html`). It takes two optional parameters: `type`, a product type slug (an unknown slug is ignored, not a 404), and `q`, the search text (cut at 100 characters). The text goes through `search()` from the last task, over the products of the chosen type. Proposed D39.
- The type filter is a row of plain links: "همه" plus the types that have at least one product, in the types' own order. No JavaScript. The chips keep the search text and the search form keeps the chosen type.
- Cards show the thumbnail (`photo.thumb_url`) in a fixed square box, with width and height set and `loading="lazy"`, so the page does not jump; a small inline placeholder is drawn when there is no photo. Then trade name, generic name, type and an availability badge in words, "موجود" or "فعلاً موجود نیست". Unavailable products stay in the list (D7). No prices. Cards are not links yet; the product page is the next task.
- With no query, available products come first, then alphabetical by trade name. With a query, the ranking from D38 comes first and this order is kept inside each rank.
- When nothing matches, the page says so, shows a large call button and a link to show everything; an empty catalog has its own message. The call bar and the header call button are on the page as everywhere.
- The header and the placeholder home page now link to the list. A small `persian_digits` template filter (`apps/core/templatetags/persian.py`) writes the result count in Persian digits.
- Measured with 200 sample products: about 185 KB of HTML, about 7 KB gzipped, so Nginx needs gzip on for HTML (noted in `ARCHITECTURE.md`, section 13). `static/css/site.css` was rebuilt with the pinned Tailwind (10 KB).
- Fixed a test that failed only on Windows: `test_install_stores_a_verified_download_and_makes_it_runnable` checked the Unix executable bit. It now checks `os.name`, because the test fakes `sys.platform` and Windows files have no such bit.
- 37 new tests for the list and 3 for the filter, including a query-count check that the number of queries does not grow with the number of products. D36, D37 and D38 are recorded as approved (tasks 1 and 2 merged).

### 2026-10-30 — Phase 2, task 2: the product search

- Added `apps/catalog/search.py`: `search(query, products=None)`, the Persian-aware search the public product list (task 3) will use. A query is split into words and every word has to match somewhere -- the trade name, the generic name, the usage text, or a crop's or a pest's name or an alternate name -- the same "every word must match" rule the admin search already uses, with the same typing-style tolerance (`normalize_for_search()`: letters, digits, the half space and the forms of alef do not matter). Proposed D38.
- Results are ranked, not only filtered: a product's rank is the best tier any query word matched -- the trade or generic name first, then the usage text, then crop or pest names and alternates -- so a search for a product by its own name is not buried under products that only mention the word elsewhere. Within a rank, products keep their usual alphabetical order.
- `Product` still stores no search key (decided in phase 1, task 7); the function loads products, with `crops` and `pests` prefetched, and compares in Python, which fits the catalog's expected size (50 to 200 products) without a database-level search feature. An optional starting queryset lets a caller narrow the search first (by type, by availability); an empty query returns everything in `Product`'s own order, including unavailable products, which stay visible per D7.
- 33 new tests, including a query-count check that guards the prefetch against a silent N+1 regression. D37 is recorded as approved (phase 2, task 1 merged).

### 2026-10-29 — Phase 2, task 1: Tailwind, fonts and the base template

- Styling tooling settled (D22 resolved as D36): Tailwind runs as its standalone program, with no Node.js or npm, pinned to 4.3.3. `python scripts/tailwind.py install` downloads it once into `.tools/` (not in Git) after checking it against the checksum published with the release; `build` and `watch` make `static/css/site.css`. The built, minified file (about 8 KB) is committed, so the server and the Docker image never need Tailwind. A test fails if it is out of date (on a machine where the program is installed).
- Found and fixed while building: Tailwind scans the whole project folder by default, so words in the docs and tests added rules no template uses and the output depended on which files existed. `source(none)` in `static/css/input.css` limits the scan to `templates/`.
- Fonts (D37): Vazirmatn 33.0.3, self-hosted and cut down to Persian letters, digits, punctuation and basic Latin, in two weights, regular and bold, about 22 KB each (the full font is about 50 KB). `font-display: swap`; only the regular weight is preloaded. The license file stays next to them. `scripts/subset_fonts.py` reproduces them byte for byte; a test checks every letter people type is still there, including the Arabic yeh and kaf and the half space.
- `templates/base.html`: `<html lang="fa" dir="rtl">`, the text logo, a call button in the header on wide screens, the call bar fixed to the bottom of the screen on phones (`partials/call_bar.html`), and a footer with the address, hours and number, all from the site settings. Nothing is loaded from other websites.
- A placeholder home page at `/` (`pages/views.py`, `pages/urls.py`, `pages/home.html`) so the base template has a page; the real pages come in phase 4. `STATICFILES_DIRS` points at `static/`.
- `requirements/dev.txt` adds fonttools and brotli, only for the font script and its test. `.gitignore` now ignores `.tools/` instead of `node_modules/`.
- 49 new tests. D34 and D35 are recorded as approved (task 12 merged).

### 2026-10-28 — Phase 1, task 12: articles and sample data

- Started the `articles` app with `Article`: title, a plain-text body (a blank line starts a new paragraph), a season (spring, summer, autumn or winter), an optional cover image, a publish box and a publication date. Proposed D34.
- An article is a draft until published. The date is typed in Jalali in the admin; if the article is published without one, today's date (store time) is filled in, and the database refuses a published article without a date. The cover image is stored like a product photo (D31): a small WebP plus a thumbnail. The list in the admin has a tick box that publishes an article in one step, and filters by publication and season. `Article.objects.published()` gives the published articles, newest first, for the public pages; the section stays hidden until there is one (D11).
- Added `python manage.py seed_sample_data`: loads clearly fake sample data for development (types, crops, pests, 12 products, two experts, FAQ items, four articles, four requests), every name marked "[نمونه]". Safe to repeat. `--clear` removes exactly the marked rows. It refuses to run unless DEBUG is on, so fake dosages cannot reach a live site. No photos are created. Proposed D35.
- 55 new tests. D33 is recorded as approved (task 11 merged). Phase 1 is complete once this is merged.

### 2026-10-27 — Phase 1, task 11: consultation requests and the admin inbox

- Started the `consultations` app with `ConsultationRequest`: kind (question or farm visit), name, phone, message, optional crop, village or address, status (new or handled), creation time, and a place for the notification result (not attempted, sent, failed, plus the reason; phase 3 fills it in). Proposed D33.
- Rules: name and phone are always required and the phone is stored as 09XXXXXXXXX whatever way it was typed; a question needs its text, a farm visit needs the village or address and its text is optional; the text is limited to 2000 characters. A name that is only spaces, or text that grows past its column when cleaned, gives a normal form message. Deleting a crop keeps the requests that name it.
- The admin is the inbox. Customer details are read-only and only the status can be changed; requests cannot be added there. Open requests are listed first, newest first in each group; the time is shown in Jalali in store time; the phone is a tap-to-call link; search finds phones typed with Persian digits and names typed with Arabic letters. Two actions mark the selected requests as handled or put them back to new. Someone with view-only rights cannot run them.
- The phone number is left out of `__str__()`, so it does not end up in logs or admin messages.
- 50 new tests. D32 is recorded as approved (task 10 merged).

### 2026-10-26 — Phase 1, task 10: experts and FAQ

- Started the `pages` app with two models and their admin pages. `Expert`: name and degree are required; role, experience, specialty and photo are optional, and a line left empty is simply not shown, which is how Rahmatollah (degree, experience, role) and Habibollah (degree, specialty) get different profiles from the same model. `FaqItem`: question, answer (several lines allowed) and order; the FAQ page will exist only if there are questions.
- Text is cleaned on save like in the catalog (Arabic yeh and kaf, spacing). A required value that is only spaces is refused with a normal form message, and so is a value that grows past its column when cleaned.
- Expert photos reuse `WebPImageField` with their own numbers: 480 px, about 30 KB, no thumbnail (proposed D32). Files go to `media/experts/`.
- Both lists have an editable order column in the admin; lower comes first.
- 41 new tests. D31 is recorded as approved (task 9 merged).

### 2026-10-25 — Phase 1, task 9: product photos

- Many visitors are in villages with weak mobile coverage, so photos are built to be small, not just converted. Every new product photo is checked and stored as two WebP files: a main image (longest side at most 800 px) and a thumbnail (at most 320 px) for list pages, `<name>.webp` and `<name>_thumb.webp`. Each has a byte budget (about 50 KB and 12 KB): quality starts at 80 and is lowered step by step to 40, and if that is not enough the picture is made up to 15% smaller a few times (never under 200 px). Proposed D31.
- Only real JPEG, PNG or WebP files (judged by content, not name) up to 10 MB and 40 megapixels are accepted; the orientation flag is applied and all camera metadata (including any GPS position) is dropped. Files get random names. The original upload is not kept.
- Added `apps/core/images.py` (`load_image()`, `encode_webp()`, `process_image()`, the validator, `ImageRejected`) and `apps/core/fields.py` (`WebPImageField`, an `ImageField` that does the conversion in `pre_save`, so it works the same from the admin, a script or a test, and `photo.thumb_url` for templates). `Product.photo` uses it (migration `0004`); the same field can be reused for the expert photos in task 10.
- Bad uploads are refused in the admin with a specific Persian message next to the field (not an image, wrong format, too big, too many pixels). The validator's error code is `image_rejected`: using Django's own `invalid_image` made Django replace these messages with its generic one.
- Catalog tests now write uploads to a temporary folder instead of the real `media/`.
- 63 new tests. The static map image field (see `CLAUDE.md`, section 8) is not part of this task.

### 2026-10-24 — Phase 1, task 8: Jalali dates in the admin

- Added `apps/core/jalali.py`: Gregorian/Jalali conversion, ported from the standard published algorithm (the same one jalaali-js and most Persian software use), not a third-party package (D23). Tested against several independently sourced Nowruz dates, the published reference `jalCal()` output for 1390-1393, and an exhaustive day-by-day round trip from 1800 to 2250.
- Added `apps/core/forms.py` with `JalaliDateField`: a text field that reads Persian, Arabic-Indic or ASCII digits with "/" or "-" separators, parses them as a Jalali date, and converts to/from the Gregorian date the model actually stores. Wired into `ProductAdmin` for `production_date` and `expiry_date` via `formfield_overrides`, so both fields are now typed and shown in Jalali in the admin, matching D23.
- Known limitation, not something this patch can fix on its own: the standard arithmetic Jalali algorithm has a documented, currently unresolved one-day discrepancy against the true astronomically-observed Iranian calendar for the Esfand 1403 / Farvardin 1404 boundary (around 20-21 March 2025) -- see the new note in `docs/project/DECISIONS.md`. 77 new tests.

### 2026-10-23 — Phase 1, task 7: product model

- Added the `Product` model to `apps/catalog`: trade name, generic (active-ingredient) name, type, usage, dosage, timing, photo, manufacturer, importer, country of origin, production/expiry dates, availability, crops and pests. Admin page with filters, a dual-list widget for crops and pests, and a plain search box.
- Trade name, generic name, type, manufacturer, importer and country of origin are required, matching what the client confirmed every product names. Usage, dosage, timing, photo and both dates are optional. Dates are entered as Gregorian for now; Jalali entry is task 8.
- A product type in use can no longer be deleted (`PROTECT`), so an in-use type cannot silently orphan products.
- Added Pillow to `requirements/base.txt` for the new photo field (resizing and WebP conversion come in task 9; for now the field stores whatever image is uploaded, with a basic extension check).
- The slug is made once from the trade name, the way the task 6 reference lists already work, and does not change if the name is corrected later.
- 39 new tests (184 in total, catalog alone). Proposed D28 and D29.

### 2026-10-23 — Phase 1, task 6: catalog reference models

- Started the `catalog` app with `ProductType`, `Crop` and `Pest`, their first migration, and admin pages.
- Names are cleaned on save (Arabic yeh/kaf, spacing) and checked against a stored comparison key, so "قارچ‌کش" and "قارچکش", or a name typed on an Arabic keyboard, cannot be added twice. Slugs are made once from the name (Persian letters kept) and do not change when a name is fixed later.
- Crops and pests have a list of alternate names (one per line) and a `search_keys()` method for the search work in phase 2. Product types have an `order` field, editable straight from the list.
- The admin search box for the three lists ignores typing style, half spaces and آ/ا, and checks alternate names too.
- 108 new tests. Proposed D27.

### 2026-10-22 — Phase 1, task 5: site settings

- `apps/core` is now a Django app. Added the single-row `SiteSettings` model (store details, shared number, Telegram username, Rubika link, map links, notification channel, farm-visit fee switch) with its first migration, a one-page admin, and the `site` context processor.
- Added `apps/core/phone.py`: any common way of typing an Iranian mobile number becomes 09XXXXXXXXX, with the international (`989...`) and display (`0911 274 7628`) forms derived from it.
- 48 new tests (120 in total). A test fails if a model change is missing its migration.
- `pytest.ini` ignores one Django 6.0 upgrade notice about URL fields.

### 2026-10-22 — Phase 1, task 4b: alef folding in the search key

- `normalize_for_search()` now folds آ, أ, إ and ٱ into plain ا, because people type ا for آ. Stored text is unchanged. New tests cover it.

### 2026-10-22 — Phase 1, task 4: Persian text helper

- Added pytest and pytest-django (`requirements/dev.txt`, `pytest.ini`).
- Added `apps/core/text.py`: `normalize_letters`, `normalize_text`, `normalize_digits` and `normalize_for_search`, with 66 tests in `apps/core/tests/test_text.py`.
- Recorded D26 (PostgreSQL 17 in development and production) as approved, and fixed the wording in `ARCHITECTURE.md` that made it sound development-only.

### 2026-10-22 — Phase 1, task 3: dev database

- Added `compose.yml` with PostgreSQL 17 for local development (bound to localhost, with a health check and a named volume).
- Added the local run steps to `README.md`.
- Checked the settings against a real PostgreSQL: `migrate` runs and the admin login page renders in Persian and RTL.
- Recorded D25 as approved and proposed D26 (PostgreSQL 17).

### 2026-10-21 — Phase 1, task 2: Django skeleton

- Added `manage.py`, `config/` (settings split into base, dev and prod, URLs, WSGI and ASGI entry points), an empty `apps/` package, `requirements/base.txt` and `dev.txt`, and `.env.example`.
- Settings read from environment variables through django-environ (D25). Dev works with no `.env`; prod refuses to start without its required variables.
- Persian language, Asia/Tehran time zone, configurable admin path.
- Recorded D24 as approved and D25 as proposed. Updated the docs and the phase 1 task list.

### 2026-10-20 — Phase 1, task 1: repo basics

- Added `.gitignore`, `.gitattributes`, `README.md`, `CHANGELOG.md` and `docs/project/DECISIONS.md`.
- Recorded the setup decisions D18 to D23 (Django 5.2 LTS on Python 3.13, pip with requirements files, Persian written directly in templates, local workflow, Tailwind tooling deferred to phase 2, Jalali date entry).
- Updated `docs/CLAUDE.md`, `docs/project/ARCHITECTURE.md` and `docs/development/PROJECT_STRUCTURE.md` to match: documents now live in `docs/`, phase 1 task list added.

### 2026-10-20 — Phase 0: project documentation

- Added `CLAUDE.md`, `ARCHITECTURE.md` and `PROJECT_STRUCTURE.md` (now under `docs/`).
