# D53 — Product image gallery

**Status:** approved by Moeid on 2026-12-16. Implementation prepared for `phase4/08-product-image-gallery`, based on `phase4/07-product-inquiry-ux`.

## Decision

A product can have up to **six images**. Images are stored as ordered `ProductImage` rows related to `Product`, rather than as six fields on `Product` or one JSON list. The image with the lowest `order` value is the primary image; ties use the row's primary key, so images uploaded together retain their insertion order.

The same primary image is used by the product-list card. The product-detail page shows the primary image and a strip of thumbnails. Selecting a thumbnail changes the main image. Selecting the main image opens a larger viewer with previous/next navigation and zoom controls.

## Admin workflow

`ProductAdmin` uses a stacked `ProductImageInline`. Each row has an image upload, an order value and a small preview of the stored thumbnail. Staff can add images, reorder them by changing `order`, and remove images with the normal Django inline delete checkbox. The formset validates the total number of retained images; the model's `save()` also guards ordinary individual writes against exceeding six.

The order help text explains that lower values appear first and the lowest order is the primary image. If several new images are left at the same order, their database primary keys preserve their insertion order.

## Image processing and storage

Every gallery image uses the existing `WebPImageField` / Pillow pipeline (D31, D50). No image dependency or external service is added.

| Variant | Longest side | Target byte budget |
|---|---:|---:|
| Main image | 800 px | 50 KB |
| Thumbnail | 320 px | 12 KB |

Only JPEG, PNG and WebP uploads are accepted, with the existing 10 MB and 40-megapixel limits. The image is oriented, metadata is discarded, and the original upload is not retained. The main and thumbnail files receive random `.webp` names under `media/products/`.

Product pages load one main image initially. Thumbnail sources use the small WebP versions and are lazy-loaded. Other full-size images are stored as `data-full-src` attributes and are only requested when selected or opened. Product list queries prefetch `images`, avoiding a per-product query when selecting the primary thumbnail.

## Migration and compatibility

Migration `catalog.0006_product_image_gallery` creates the image table, copies every existing non-empty `Product.photo` value into a `ProductImage` row at order 0, and then removes the old field. The copy transfers the stored file name; it does not open, rename, re-encode or re-upload the existing main image or thumbnail. Existing media files therefore remain valid.

The migration is reversible at the schema/data level. A rollback to a single-image schema can restore only the first ordered gallery image to `Product.photo`; the old schema cannot represent the other images. Media files are not deleted by the reverse migration, so additional gallery files remain in storage but are no longer referenced by the rolled-back database.

A small Python-only `Product.photo` property remains as a compatibility adapter for existing local scripts and tests that still pass `photo=` to `Product`. It is not a model field, cannot be used in ORM lookups, and does not appear in the admin. New code should use `ProductImage`, `Product.primary_image` or `Product.images`.

When a gallery row is deleted, its main image and thumbnail are deleted after the database transaction commits. Replacing an image similarly removes the previous pair after commit. This avoids deleting the old file before a database rollback could restore its reference.

## Viewer behavior

`static/js/product-gallery.js` is plain ES5 and has no third-party dependency or external request. The main image remains a normal link to the full WebP file when JavaScript or native dialog support is unavailable. When supported, it opens a native `<dialog>` viewer with:

- close, previous and next controls;
- zoom from 1× to 4×, plus reset;
- Escape to close and arrow keys to navigate;
- focus returned to the main image link when the viewer closes;
- a reduced-motion rule for the image transform.

The thumbnail strip remains in normal document flow on mobile and can scroll horizontally. The viewer controls have touch-friendly target sizes.

## Regression coverage

- `test_product_photo.py`: compression, thumbnails, replacement/deletion cleanup, validation, six-image guard and legacy compatibility.
- `test_product_admin.py`: stacked inline UI, multiple uploads, the six-image limit, invalid uploads and deletion.
- `test_product_gallery.py`: single/multiple/no-image states, primary-image ordering, viewer controls and list thumbnails.
- `test_product_gallery_migrations.py`: existing image names and thumbnail files survive the forward migration unchanged.

Rebuild `static/css/site.css` with the project's pinned Tailwind executable after copying the files. Then run the focused catalog tests and the full suite. The browser check should cover one, two and six images at a narrow mobile viewport and desktop width, including keyboard navigation, zoom, close, reordering and deletion.
