# Product detail page UX — phase 4, task 7

**Status:** implementation prepared on `phase4/07-product-inquiry-ux`; local test and browser validation remain to be run.

## Decisions

1. Keep the product-specific price-call action as the primary action and the expert-question link as a distinct secondary action.
2. On mobile, hide the global fixed call bar only while at least half of the product-specific price-call button is visible. Show it again after the customer scrolls past that button.
3. Keep the fixed call bar unchanged on every non-product page. If JavaScript or `IntersectionObserver` is unavailable, leave the fixed bar visible.
4. Do not hide the call bar while one of its links has keyboard focus.
5. Put product identity first, the product photograph immediately after it, and availability/actions after the photograph in the mobile document order. On wider screens, use the existing two-column layout and let the image span the identity and action rows.
6. Keep Vazirmatn and its existing regular/bold weights. Use the existing Tailwind spacing scale rather than adding a second spacing system.

## Implementation

- `templates/catalog/product_detail.html`: mobile content order, image alternative text, consistent grouping, product-call marker and page-specific script include.
- `static/js/product-call-bar.js`: progressive enhancement using `IntersectionObserver`; no dependencies or network requests.
- `apps/catalog/tests/test_product_detail.py`: product content order, image alternative text, call action marker, page script include and visible no-JavaScript fallback.
- `apps/pages/tests/test_header.py`: verify that the product-only script is not loaded on other pages and the ordinary call bar remains there.

## Validation still required

Run `python scripts/tailwind.py build` after copying the files, because the template adds `md:row-span-2`. Then run the full `pytest` suite. Finally, manually verify 320, 360 and 390 px widths, desktop, landscape, safe-area padding, keyboard focus, JavaScript disabled, and a throttled mobile connection.
