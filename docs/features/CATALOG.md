# Catalog and product experience

Last reviewed: 2026-12-20
Implementation baseline: `main` at `6c28b04`, after PR #24 merged on 2026-12-20. PR #24 added isolated browser-test fixtures only; catalog behavior is unchanged.

This is the single feature reference for product fields, package-date precision, image processing, the gallery and product-page behavior. Related architectural context is in [`../project/ARCHITECTURE.md`](../project/ARCHITECTURE.md); decision rationale is in [`../project/DECISIONS.md`](../project/DECISIONS.md).

## 1. Product data

`Product` represents one catalog product, not an individual batch. There are no price, quantity or batch-stock fields. Availability is a single boolean state, defaulting to available. Product types, crops and pests are separate reference models; crop/pest tags and alternate names support search.

### Text and reference fields

| Field | Requirement and behavior |
|---|---|
| `trade_name` | Required product name; slug is made once and remains stable if the name is later corrected. |
| `generic_name` | Required active-ingredient name. |
| `product_type` | Required relation to `ProductType`; an in-use type is protected from deletion. |
| `manufacturer` | Required plain text. |
| `country_of_origin` | Required plain text. |
| `importer` | Optional plain text; leave empty for domestically made products. This amends the original D28 assumption under D52. |
| `usage` | Optional multi-line text; line breaks are preserved. |
| `composition` | Optional multi-line package composition / guaranteed analysis. |
| `dosage` | Optional multi-line text; line breaks are preserved. Numeric sequences such as `0-46-40` are presented left-to-right. Enter ranges with the Persian word `تا`. |
| `timing` | Optional text. |
| `is_available` | Available/unavailable only; new products default to available. |
| `crops`, `pests` | Many-to-many catalog tags. `Pest` also represents diseases and weeds. |

Composition is not part of public search. Adding it to search would change D38 and requires a separate decision.

The public catalog does not display prices. Customers call for price and ordering. The complete decision history and amendments to the original product assumptions are in `../project/DECISIONS.md` (D28, D29 and D52).

## 2. Production and expiry date precision

Dates are stored as Gregorian model values and full dates are entered in Jalali in the admin. The model also accepts the partial precision actually printed on a package, so staff do not need to invent a day.

| Field | Meaning |
|---|---|
| `production_date` | Optional full production date. |
| `production_year` | Optional Gregorian production year when the full date is not available. |
| `production_month` | Optional Gregorian production month; requires `production_year`. |
| `expiry_date` | Optional full expiry date; it may be entered without a production date. |
| `expiry_year` | Optional Gregorian expiry year when no full expiry date is available. |
| `expiry_month` | Optional Gregorian expiry month; requires `expiry_year`. |
| `shelf_life_months` | Optional shelf-life duration in months. |

Validation and display rules:

- Partial year fields accept Gregorian years from 2000 through 2100; month fields accept 1 through 12.
- A month without its corresponding year is invalid.
- If a full date and partial year/month are both entered, they must agree.
- When both production and expiry information exist, validation rejects data where the latest possible expiry point is before the earliest possible production point; ambiguous partial ranges are not turned into invented full dates.
- Expiry does not require production. If both are present, chronology is checked.
- A shelf-life value can produce a calculated expiry date only when there is a full `production_date` and no explicit expiry date. Adding months uses Gregorian calendar months. A production year or year/month alone is not precise enough to invent an exact expiry day.
- Full dates use Jalali admin entry/display. Package year/month-only values are Gregorian and must not be interpreted as Jalali years.
- Date lines are displayed only when there is corresponding information. A computed expiry date is shown as a plain date, using the same LTR and right-aligned treatment as an explicit date; no explanatory note is shown.

The partial-date follow-up added `production_year`, `production_month` and `expiry_month` in migration `0007_product_expiry_month_product_production_month_and_more.py`. The complete migration sequence is listed below.

## 3. Product image processing and gallery

A product can have up to **six** ordered `ProductImage` rows. The image with the lowest `order` is primary; ties are broken by the row's primary key, preserving insertion order for images uploaded with the same order. The primary image is used by product-list cards and the product detail page.

### Upload and storage pipeline

Every gallery image uses the existing `WebPImageField` / Pillow pipeline (D31, D50); no new image dependency or external service is introduced.

| Variant | Longest side | Target byte budget |
|---|---:|---:|
| Main image | 800 px | 50 KB |
| Thumbnail | 320 px | 12 KB |

Only JPEG, PNG and WebP uploads are accepted, with the established 10 MB and 40-megapixel limits. Orientation is applied, metadata is discarded, and the original upload is not retained. Main and thumbnail files receive random `.webp` names under `media/products/`.

Product pages load one main image initially. Thumbnail sources use small WebP variants and are lazy-loaded. Full-size image URLs are supplied through server-rendered source links; the gallery reads the selected link's `href` and updates the main image and viewer link dynamically. URLs are not stored in `data-full-src` attributes. Product list queries prefetch `images` to avoid a per-product query when selecting the primary image.

### Admin workflow

`ProductAdmin` uses a stacked `ProductImageInline`. Each row has an upload, order value and thumbnail preview. Staff can add images, reorder them and remove them through the normal inline delete control. The formset validates the total number of retained images; the model's `save()` also guards individual writes against exceeding six. Lower order values appear first; primary image is the lowest order.

### Migration and compatibility

Migration `catalog.0006_product_image_gallery` creates the image relation, copies each non-empty legacy `Product.photo` value into a `ProductImage` row at order 0, and removes the old model field. The migration transfers stored filenames without opening, renaming, re-encoding or re-uploading media; existing main and thumbnail files remain valid.

The migration is reversible at schema/data level. A rollback to a single-image schema can restore only the first ordered gallery image to `Product.photo`; other images cannot be represented by the old schema. Reverse migration does not delete media files, so extra gallery assets remain stored but unreferenced.

A Python-only `Product.photo` compatibility property remains for existing scripts/tests that still pass `photo=` to `Product`. It is not a model field, cannot be used in ORM lookups and is not shown in the admin. New code should use `ProductImage`, `Product.primary_image` or `Product.images`.

When a gallery row is deleted or replaced, its old main and thumbnail files are removed after the database transaction commits. This avoids deleting the old file before a rollback could restore its reference.

### Viewer behavior

`static/js/product-gallery.js` is plain ES5 and has no third-party dependency or external request. The main image remains a normal link to the full WebP file when JavaScript or native dialog support is unavailable. When supported, it opens a native `<dialog>` viewer with:

- close, previous and next controls;
- zoom from 1× to 4× and reset;
- Escape to close and arrow keys to navigate;
- focus returned to the main image link when the viewer closes;
- reduced-motion handling for image transforms.

The thumbnail strip remains in normal document flow on mobile and can scroll horizontally. Viewer controls use touch-friendly target sizes.

## 4. Product detail-page experience

### Primary actions and mobile call bar

The product-specific price-call action is primary. The expert-question link is a distinct secondary action; it carries the product context as described in [`CONSULTATIONS.md`](CONSULTATIONS.md).

On mobile, the global fixed call bar is hidden only while at least half of the product-specific price-call button is visible; it returns after the visitor scrolls beyond that button. It is not hidden on other pages. It must not be hidden while one of its links has keyboard focus. If JavaScript or `IntersectionObserver` is unavailable, the fixed call bar remains visible.

`static/js/product-call-bar.js` provides progressive enhancement without dependencies or network requests. The underlying links and call action remain usable without JavaScript.

### Responsive information layout

The mobile source order is:

1. product identity;
2. product image;
3. availability and actions;
4. optional usage, dosage and composition information;
5. product specifications;
6. crop/pest tags.

Mobile remains a single-column stack. The desktop overview uses two RTL columns:

- right: product identity/type, availability and actions, then the product-specifications card;
- left: product image, spanning the three summary rows;
- below: usage, dosage, timing and composition cards, followed by crop/pest information.

The specifications card is useful for all products because manufacturer and country of origin are required. Importer and production/expiry details remain conditional. Existing font weights and Tailwind spacing are reused.

Optional detail cards lay out automatically. At desktop widths, if the final rendered detail card is the only item on an odd final row, it spans both columns through the CSS selector `:last-child:nth-child(odd)`. Mobile remains a single column.

### Shared surface styling

Major visual surfaces use the shared `.squircle` class: product image frame, product information cards, catalog cards, consultation panels and fields, and prominent call/form actions. Small status badges and category chips remain pill/rounded controls.

The stylesheet defines a conventional `border-radius` fallback. Browsers supporting `corner-shape: squircle` receive the continuous geometry inside `@supports`; older browsers keep the rounded fallback. `corner-shape` is not the sole shape definition.

## 5. Implementation touchpoints

| Area | Relevant files |
|---|---|
| Data model and validation | `apps/catalog/models.py`, `apps/catalog/admin.py` |
| Migrations | `apps/catalog/migrations/0005_real_product_data.py`, `0006_product_image_gallery.py`, `0007_product_expiry_month_product_production_month_and_more.py` |
| Public views | `apps/catalog/views.py`, `apps/catalog/urls.py` |
| Product templates | `templates/catalog/product_list.html`, `templates/catalog/product_detail.html`, `templates/catalog/product_not_found.html` |
| Browser behavior | `static/js/product-gallery.js`, `static/js/product-call-bar.js` |
| Shared styling | `static/css/input.css`, built `static/css/site.css` |
| Consultation handoff | `apps/consultations/` and `templates/consultations/`; see `CONSULTATIONS.md` |

## 6. Regression coverage and validation

Catalog tests on the merged `main` baseline cover:

- product data constraints and field cleaning;
- Jalali admin date entry;
- full and partial date validation/display, partial month/year consistency and chronology;
- image compression, thumbnail generation, replacement/deletion cleanup and upload validation;
- six-image limit, legacy photo compatibility and admin inline behavior;
- primary-image ordering, no-image/single-image/multiple-image states, viewer controls and migration preservation;
- product detail content, responsive source-order hooks, call actions and query-count behavior.

Relevant test modules include `test_product.py`, `test_product_real_data.py`, `test_product_partial_dates.py`, `test_product_photo.py`, `test_product_admin.py`, `test_product_gallery.py`, `test_product_gallery_migrations.py`, `test_product_detail.py` and `test_product_call_bar.py` under `apps/catalog/tests/`. Shared squircle geometry and its fallback are covered by `apps/core/tests/test_squircle.py`.

Recorded local verification on 2026-12-18: `pytest apps/catalog/tests/test_product_gallery.py -q` — **5 passed**; the full project suite passed **1,081 tests**. These figures are distinct scopes.

After template/CSS changes, run `python scripts/tailwind.py build`, focused tests and then `pytest`. Before closing the visual pass, manually review:

- 320, 360 and 390 px mobile widths, plus landscape;
- desktop widths around 1024, 1280 and 1440 px;
- products with no optional details and with varied combinations of optional cards;
- one, two and six gallery images;
- image selection, viewer open/close, zoom, keyboard navigation, focus return and reduced motion;
- JavaScript disabled and a throttled mobile connection;
- real package photographs and the primary image on both list and detail pages.

Task 6c is **not implemented**. It remains blocked pending real product photographs, the final verified product list and package labels, verified crop/pest tags, and the confirmed store location/map choice and screenshot. See [`../planning/ROADMAP.md`](../planning/ROADMAP.md).
