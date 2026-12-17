# Project roadmap and delivery status

Last reviewed: 2026-12-17
Current integration branch: `phase4/08-product-image-gallery`
Scope: implementation and verification recorded on that branch. This document does **not** assert that its unmerged work is present in `main`.

## Current position

Phases 0–3 and phase 4 tasks 1–5b are recorded as merged into `main`. Phase 4 tasks 6a, 6b, the partial-date follow-up, 7 and 8 are implemented on the current integration branch. The current branch is the base for the remaining phase 4 visual pass; the main-branch merge status for tasks 6a onward has not been verified here.

The current catalog test suite passed **316 tests** on this branch. `python manage.py check`, `python manage.py makemigrations --check --dry-run` and `git diff --check` also passed. The 316 figure is the catalog test subset, not the full repository test count.

## Phase summary

| Phase | Scope | Status |
|---|---|---|
| 0 | Initial project documentation | Complete; later docs are now being reorganized |
| 1 | Django skeleton, settings, core models, catalog and admin | Merged into `main` |
| 2 | Tailwind/base template, search, product list and product detail | Merged into `main` |
| 3 | Consultation forms/notifications, experts and contact/location pages | Merged into `main` |
| 4 | Public pages, staff stock page, brand and product experience | In progress; see task table |
| 5 | Test/performance pass and staging trial with Habibollah | Not started |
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

| Task | Branch / change | Status on `phase4/08-product-image-gallery` | Main merge |
|---|---|---|---|
| 1 | `phase4/01-tap-counting` | Implemented | Merged |
| 2 | `phase4/02-real-home-page` | Implemented | Merged |
| 3 | `phase4/03-articles-public` | Implemented | Merged |
| 4 | `phase4/04-staff-stock-page` | Implemented | Merged |
| 4b | `phase4/04b-header-on-scroll` | Implemented | Merged |
| 5 | `phase4/05-error-pages` | Implemented | Merged |
| 5b | `phase4/05b-pillow-upgrade` | Implemented | Merged |
| 6a | `phase4/06a-branding` | Implemented; D51 | Not confirmed |
| 6b | `phase4/06b-real-content-fit` | Implemented; D52 | Not confirmed |
| 6b follow-up | `phase4/09-partial-product-dates` | Implemented; merged into task 8 branch by PR #18 | Not confirmed separately; included in integration branch |
| 6c | `phase4/06c-visual-pass` | Not started; waiting for real product photographs and map screenshot | Not started |
| 7 | `phase4/07-product-inquiry-ux` | Implemented; D53 | Included in current integration branch; main merge not confirmed |
| 8 | `phase4/08-product-image-gallery` | Current integration branch; ordered gallery, up to six images; D54 | Current branch itself; main merge not confirmed |

Tasks 6a–8 are implemented on the current integration branch. D51–D54 remain marked as pending formal merge into `main` in the decision log; implementation on a branch is not the same as a main-branch merge.

## Database and verification checkpoints

Catalog migrations on the current branch:

- `0005_real_product_data` — task 6b real-product fields and constraints.
- `0006_product_image_gallery` — ordered `ProductImage` relation and transfer of existing `Product.photo` references.
- `0007_product_expiry_month_product_production_month_and_more` — partial production/expiry date fields and related help text.

Recorded checks on 2026-12-17:

```text
pytest apps/catalog/tests -q                         316 passed
python manage.py check                               no issues
python manage.py makemigrations --check --dry-run    no changes detected
git diff --check                                     clean
```

The current branch working tree was reported clean and up to date with `origin/phase4/08-product-image-gallery` after PR #18 was merged.

## Outstanding information and work

### Needed from the store/client

- Real product list and package/back-label details, including manufacturer, importer, country of origin, composition, dosage and the precision of production/expiry dates.
- Crop and pest tags for the products.
- Real product photographs.
- Exact store map location, map-app choice and the map screenshot.
- Telegram username and Rubika link entered into site settings.

### Decisions and known follow-ups

- **D4:** hosting and domain are parked; deployment depends on this choice. Check current registration constraints before choosing an `.ir` domain.
- **D7:** confirm which batch's dates should be shown when multiple batches are in stock. Current working default is the earlier expiry; no per-batch inventory model exists.
- Confirm real product sorting with the actual Persian product list.
- The 400, 403 and CSRF-failure pages are not yet site-styled.
- Nginx 502/504 error handling is part of deployment work.
- The phone number in `templates/500.html` is manually maintained and must be changed there if the site number changes.
- A public FAQ page is not planned; `FaqItem` remains unused in the public site.

## Recommended next steps

1. Complete collection of the product list, package labels, photos and map content.
2. Perform phase 4 task 6c: visual review of product details/gallery using real data and images, on mobile and desktop.
3. Review the current integration branch diff and merge history before treating tasks 6a–8 or D51–D54 as part of `main`.
4. Plan phase 5 testing/performance and the staging trial with Habibollah.
5. Resolve D4 and plan phase 6 deployment, off-server backups, restore verification and handover.

For detailed current behavior, use [`../features/CATALOG.md`](../features/CATALOG.md), [`../features/CONSULTATIONS.md`](../features/CONSULTATIONS.md) and [`../project/ARCHITECTURE.md`](../project/ARCHITECTURE.md). Historical deliveries remain in the root [`../../CHANGELOG.md`](../../CHANGELOG.md).
