# Product page desktop refinement — phase 4, task 7

## Goal

Compact the desktop product overview without changing the mobile reading flow that has already been checked on iPhone 14 Pro and Galaxy S24 Ultra.

## Layout decision

The desktop overview uses two RTL columns:

- Right column: product name, generic name and type; availability and the two existing actions; then the product specifications card.
- Left column: the product image, spanning the three summary rows.
- Below both columns: usage, dosage, timing and composition cards, followed by crop/pest information.

`مشخصات محصول` is the chosen content for the space under the actions because manufacturer and country of origin are required product fields. Importer and production/expiry information remain conditional. Unlike dosage, usage and composition, this card has useful content for every product.

On mobile, the HTML source order remains identity, image, actions, optional use/dosage/composition information, specifications, then crop/pest tags. The mobile layout remains a single-column stack.

## Files

- `templates/catalog/product_detail.html`: named layout regions and the specifications card position.
- `static/css/input.css`: small component-specific responsive grid; no third-party styles or dependencies.
- `apps/catalog/tests/test_product_detail.py`: test for the mobile source order and desktop grid areas.

The existing `static/js/product-call-bar.js` is unchanged. The shared squircle surface treatment is added in the product-page polish follow-up, with a conventional border-radius fallback for unsupported browsers.

## Validation

After copying the files, run:

```powershell
python scripts/tailwind.py build
pytest apps/catalog/tests/test_product_detail.py apps/catalog/tests/test_product_call_bar.py apps/pages/tests/test_header.py
pytest
```

Manually compare mobile at 320–390 px and desktop at approximately 1024, 1280 and 1440 px. Confirm the right column remains compact when optional fields are absent and does not overflow when dates/importer are present.
