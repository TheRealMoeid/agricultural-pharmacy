# Project roadmap and delivery status

Last reviewed: 2026-12-22
Main application baseline: `067d230` (PR #26 merged on 2026-12-21; source commit `46a771e`, consultation-form CLS fix and recorded performance evidence).
CI baseline: `main` at `067d230`; post-merge CI, Browser E2E and Performance Audit runs passed. The PR #26 post-fix Performance Audit run `50878347773` recorded the 04A consultation fix and exposed the separate product-detail font-swap follow-up.
Task 04B local Android validation is being prepared on `phase5/04b-android-validation`; no physical-device session has been recorded yet.
Previous documentation baseline: `main` at `a0bc225` (Phase 5 Task 01 merged on 2026-12-18; source commit `b441d10`).
Scope: merged implementation, local verification and GitHub Actions CI on `main`.

## Current position

Phases 0–3 and phase 4 tasks 1–5b are merged into `main`. Phase 4 tasks 6a, 6b, the partial-date follow-up, 7 and 8 were merged through PR #19 on 2026-12-18. D51–D54 are approved and delivered. Phase 4 task 6c is **not implemented** and remains blocked pending source materials; it is not part of PR #19.

Local verification on the PR #19 application baseline: `pytest` — **1,081 passed**; `pytest apps/catalog/tests/test_product_gallery.py -q` — **5 passed**; `python manage.py check` — no issues; `python manage.py makemigrations --check --dry-run` — no changes detected. These results were run locally on 2026-12-18.

GitHub Actions verification for PR #20 and merge commit `0fe009c`: Python 3.13 / PostgreSQL 17 and Python 3.14 / PostgreSQL 17 both passed. The post-merge run also passed the Python and JavaScript/TypeScript analysis jobs; CodeQL and both analysis jobs passed on the PR. See the [CI workflow](../../.github/workflows/ci.yml) and [PR #20](https://github.com/TheRealMoeid/agricultural-pharmacy/pull/20).

PR #26 merged task 04A into `main` as merge commit `067d230` on 2026-12-21 (source commit `46a771e`). Its post-fix Performance Audit run `50878347773` confirmed the consultation-form tab-wrap fix and recorded the timing-dependent product-detail font-swap issue as a separate follow-up. Post-merge CI, Browser E2E and Performance Audit runs all passed at `067d230`. Task 04B prepares the local Android validation procedure; the physical-device session has not yet been performed.

## Phase summary

| Phase | Scope | Status |
|---|---|---|
| 0 | Initial project documentation | Complete; later docs are now being reorganized |
| 1 | Django skeleton, settings, core models, catalog and admin | Merged into `main` |
| 2 | Tailwind/base template, search, product list and product detail | Merged into `main` |
| 3 | Consultation forms/notifications, experts and contact/location pages | Merged into `main` |
| 4 | Public pages, staff stock page, brand and product experience | In progress; task 6c remains blocked and unimplemented |
| 5 | Test/performance pass and staging trial with Habibollah | In progress; Tasks 01–03 complete; Task 04A merged, Task 04B Android preparation in progress, physical validation pending |
| 6 | Deployment, backups and handover | Not started; hosting/domain decision D4 is parked |

## Phase 1 — completed

All tasks below are recorded as merged into `main`.

| Task | Branch | Delivery |
|---|---|---|
| 1 | `phase1/01-repo-basics` | Repository basics, README, changelog and initial decisions (D18–D24) |
| 2 | `phase1/02-django-skeleton` | Django project, split settings, environment configuration and requirements |
| 3 | `phase1/03-dev-database` | PostgreSQL development database in Docker Compose |
| 4 | `phase1/04-persian-text` | Persian text normalization and test setup |
| 4b | `phase1/04b-search-alef-folding` | Alef folding in search keys |
| 5 | `phase1/05-site-settings` | SiteSettings model, admin and context processor |
| 6 | `phase1/06-catalog-reference` | Product type, crop and pest reference models |
| 7 | `phase1/07-product-model` | Initial Product model and admin |
| 8 | `phase1/08-jalali-dates` | Jalali date entry and display in admin |
| 9 | `phase1/09-image-uploads` | Validated WebP image pipeline |
| 10 | `phase1/10-pages-models` | Expert and FAQ models/admin |
| 11 | `phase1/11-consultations-model` | ConsultationRequest and admin inbox |
| 12 | `phase1/12-articles-and-seed-data` | Seasonal Article model and safe development sample-data command |

## Phase 2 — completed

All tasks below are recorded as merged into `main`.

| Task | Branch | Delivery |
|---|---|---|
| 1 | `phase2/01-tailwind-and-base-template` | Tailwind, self-hosted Vazirmatn and base template |
| 2 | `phase2/02-product-search` | Persian-aware catalog search (D38) |
| 3 | `phase2/03-product-list` | Product list, type filter, search and thumbnails (D39) |
| 4 | `phase2/04-product-detail` | Product detail page, date filter, call action and not-found page (D40) |

## Phase 3 — completed

All tasks below are recorded as merged into `main`.

| Task | Branch | Delivery |
|---|---|---|
| 1 | `phase3/01-consultation-forms` | Expert-question/farm-visit forms, validation, honeypot and rate limit (D41) |
| 2 | `phase3/02-telegram-notifications` | Telegram notification adapter and stored notification outcome (D42) |
| 3 | `phase3/03-experts-and-contact` | Experts, contact/location pages, message buttons and map image field (D43) |

## Phase 4 — task status

| Task | Change | Implementation status | Main delivery |
|---|---|---|---|
| 1 | `phase4/01-tap-counting` | Implemented | Merged |
| 2 | `phase4/02-real-home-page` | Implemented | Merged |
| 3 | `phase4/03-articles-public` | Implemented | Merged |
| 4 | `phase4/04-staff-stock-page` | Implemented | Merged |
| 4b | `phase4/04b-header-on-scroll` | Implemented | Merged |
| 5 | `phase4/05-error-pages` | Implemented | Merged |
| 5b | `phase4/05b-pillow-upgrade` | Implemented | Merged |
| 6a | `phase4/06a-branding` | Implemented; D51 | Merged in PR #19 |
| 6b | `phase4/06b-real-content-fit` | Implemented; D52 | Merged in PR #19 |
| 6b follow-up | `phase4/09-partial-product-dates` | Implemented; partial dates | Merged in PR #19 (follow-up originally integrated by PR #18) |
| 6c | `phase4/06c-visual-pass` | **Not implemented — blocked pending source materials** | Not implemented |
| 7 | `phase4/07-product-inquiry-ux` | Implemented; D53 | Merged in PR #19 |
| 8 | `phase4/08-product-image-gallery` | Ordered gallery, up to six images; D54 | Merged in PR #19 |

Tasks 6a, 6b, the partial-date follow-up, 7 and 8 are present in `main` through PR #19. D51–D54 are approved and delivered. Task 6c is a separate, unimplemented visual/data pass; do not mark it complete or infer its inputs.

## Database and verification checkpoints

Catalog migrations on the merged `main` application baseline:

- `0005_real_product_data` — task 6b real-product fields and constraints.
- `0006_product_image_gallery` — ordered `ProductImage` relation and transfer of existing `Product.photo` references.
- `0007_product_expiry_month_product_production_month_and_more` — partial production/expiry date fields and related help text.

Recorded local verification on 2026-12-18:

```text
pytest                                               1,081 passed
pytest apps/catalog/tests/test_product_gallery.py -q   5 passed
python manage.py check                               no issues
python manage.py makemigrations --check --dry-run    no changes detected
```

These are local results run against the PR #19 application baseline. They are distinct from the GitHub Actions results above.

## Outstanding information and work

### Task 6c source materials — not yet available

Task 6c remains **not implemented** until the following are supplied and verified:

- Final product list and package/back-label details, including manufacturer, importer, country of origin, composition, dosage and the precision of production/expiry dates.
- Verified crop and pest tags for the products.
- Real product photographs.
- Confirmed store location, chosen map app and the map screenshot.

Do not invent missing facts, tags, photos or a map pin; retain empty optional fields and existing fallbacks.

### Separate store configuration follow-up

- Telegram username and Rubika link entered into site settings; this is separate from task 6c.

### Decisions and known follow-ups

- **D4:** hosting and domain are parked; deployment depends on this choice. Check current registration constraints before choosing an `.ir` domain.
- **D7:** confirm which batch's dates should be shown when multiple batches are in stock. Current working default is the earlier expiry; no per-batch inventory model exists.
- Confirm real product sorting with the actual Persian product list.
- The 400, 403 and CSRF-failure pages are not yet site-styled.
- Nginx 502/504 error handling is part of deployment work.
- The phone number in `templates/500.html` is manually maintained and must be changed there if the site number changes.
- A public FAQ page is not planned; `FaqItem` remains unused in the public site.

## Phase 5 — planned work

| Task | Scope | Status |
|---|---|---|
| 01 | Synchronize documentation with the merged `main` baseline | Complete; merged into `main` as `b441d10` (merge commit `a0bc225`) |
| 02 | Add GitHub Actions CI using PostgreSQL 17 | Complete; merged in PR #20 as `0fe009c`; Python 3.13 and 3.14 jobs passed |
| 03 | Browser/functional QA; add and expand the Playwright suite | Complete; initial smoke suite in PR #23 and expanded gallery, consultation, header and stock coverage in PR #24; merged as `6c28b04`. Post-merge backend CI, Chromium and Firefox passed |
| 04 | Measure mobile and low-bandwidth performance, then set evidence-based budgets | In progress. PR #25 merged as `5b113f1`; replacement all-image baseline run `50819458225` recorded. Task 04A is merged through PR #26 as `067d230` (source `46a771e`): the consultation-form CLS cause is fixed and its post-fix run `50878347773` shows constrained CLS median 0.000 (range 0.000–0.0283; old 52 px tab wrap absent). The same run exposed a timing-dependent product-detail font-swap shift in unchanged code, recorded as a separate follow-up outside 04A. Task 04B local Android validation preparation is on `phase5/04b-android-validation`; no physical-device evidence has been recorded yet. Android/staging validation and final budgets remain outstanding |
| 05 | Review security and production settings, including proxy/rate-limit assumptions | Not started |
| 06 | Staging acceptance trial with Habibollah | Not started; requires a safe staging environment |

**Separate follow-up outside 04A (not started):** stabilize the product-detail font-swap layout shift exposed by run `50878347773` (constrained CLS approximately 0.0366–0.0381 across three runs, with 30–34 px source-node movement). This is not a regression introduced by PR #26; it requires its own approved scope, including any decision about shared header or font-loading/fallback metrics. Do not change product-detail, header or global font behavior under 04A or 04B.

Phase 5 does not include production deployment, backups or handover; those remain Phase 6. Keep local test results and CI results separately identified.

## Recommended next steps

1. Run the physical Android validation session using [`../development/ANDROID_VALIDATION.md`](../development/ANDROID_VALIDATION.md), record the device/browser conditions, observations and any defects, and keep the product-detail font-swap stabilization as a separate follow-up requiring its own approval.
2. Repeat the key routes on an actual Android phone against a safe staging deployment once available; CI emulation and local LAN checks are not a substitute before setting final user-facing budgets.
3. Review security and production settings, including proxy and rate-limit assumptions.
4. Prepare a safe staging environment and run the acceptance trial with Habibollah.
5. Keep phase 4 task 6c blocked until the source materials listed above are supplied.
6. Resolve D4 and plan phase 6 deployment, off-server backups, restore verification and handover.

For detailed current behavior, use [`../features/CATALOG.md`](../features/CATALOG.md), [`../features/CONSULTATIONS.md`](../features/CONSULTATIONS.md) and [`../project/ARCHITECTURE.md`](../project/ARCHITECTURE.md). Historical deliveries remain in the root [`../../CHANGELOG.md`](../../CHANGELOG.md).
