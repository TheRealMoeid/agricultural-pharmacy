# Consultation requests and notifications

Last reviewed: 2026-12-17
Implementation baseline: `phase4/08-product-image-gallery` (integration branch; merge into `main` is not confirmed).

This is the authoritative feature reference for general expert questions, product-aware expert questions, farm-visit requests, the staff inbox and Telegram notifications. Product-page presentation is described in [`CATALOG.md`](CATALOG.md); system-wide boundaries are in [`../project/ARCHITECTURE.md`](../project/ARCHITECTURE.md).

## 1. Request types

The consultation page at `/consultation/` presents one form at a time:

- `?kind=question` (the default): an expert question. The message is required; crop is optional.
- `?kind=farm_visit`: a farm-visit request. Village/address is required; the message is optional.

Both forms collect customer name and phone. A request is saved with a new status and the notification outcome is stored separately. A successful submission redirects to the thank-you page so refreshing does not submit the form again.

The farm-visit form explains that visits are limited to Gonbad-e Kavus county and that the fee depends on distance/access and is discussed after contact. No fee is displayed.

## 2. Product-aware expert questions (D53)

A visitor on `/products/<slug>/` can choose between two distinct actions:

- **Price and ordering:** use the primary tracked call-to-ask-the-price link.
- **Product advice:** open the expert-question form with `?kind=question&product=<database-id>`.

The product relation is optional and stores one product per expert question. A many-to-many selection is deliberately not used because the entry point is one product detail page.

### Resolution and trust boundary

- The view reads the product ID from the query string and resolves it against the catalog.
- Missing, malformed or unknown IDs do not create an unverified relationship.
- Product context is only resolved for the expert-question kind. Farm visits do not inherit product context.
- The form assigns the product server-side. `product` is not one of the customer-editable ModelForm fields and a product ID posted by the customer is not trusted.
- `ConsultationRequest.product` is nullable and uses `SET_NULL`, so deleting a product does not delete the customer's request.
- The model rejects product context on a farm-visit request.

The selected product is shown in the form and confirmation flow and is available in the staff inbox and admin search. The store notification carries the product context so staff can understand which item the question concerns.

A general expert question remains available without product context.

## 3. Validation and spam protection

The existing form protections remain in place for both request types:

- hidden honeypot field; a filled honeypot receives the ordinary confirmation response but is not stored;
- Iranian mobile-number validation and normalization;
- field-length and required-field validation;
- maximum of five submissions per visitor per hour, counted in Django's cache;
- HTTP 429 when the limit is reached, with entered values retained and a call action shown.

Behind Nginx, the configured client-IP header must be overwritten by Nginx with the actual remote address. It must never be treated as trustworthy if supplied by the visitor. The rate counter is per process; with multiple Gunicorn workers the practical limit can be higher than five across the workers. This implementation was chosen instead of `django-ratelimit`, whose system check requires a cache backend this project does not use (D12, D41).

## 4. Persistence and staff inbox

`ConsultationRequest` stores the request kind, name, phone, message/address, optional crop, optional product, status, creation time and notification result. The phone number is shown only to logged-in staff and is deliberately omitted from the model's string representation to avoid leaking it into logs or admin messages.

The Django admin is the staff inbox. Customer-provided details and the product relation are read-only; staff update the request status between new and handled. The list shows the related product and supports searching by product trade name. Requests cannot be created through the admin.

## 5. Telegram notification flow (D42)

The store's Telegram bot is the configured notification channel. The sequence is:

1. Validate the form.
2. Save the consultation request.
3. Attempt to send a Persian notification through the Telegram Bot API.
4. Store the result (`sent`, `failed` or `not attempted`) and a safe explanatory detail on the request.
5. Redirect the customer to the confirmation page regardless of notification outcome.

The bot token and chat ID come from environment variables. If either is absent, notification is not attempted; the request is still stored. Network errors, Telegram refusals, malformed responses or an internal notifier error are recorded as failure rather than being allowed to break the customer's submission. The bot token must never appear in logs or stored error detail.

The admin inbox remains the source of truth. Notification delivery is a convenience, not the persistence mechanism.

## 6. Important implementation files

- `apps/consultations/models.py` — request model and kind-specific validation.
- `apps/consultations/forms.py` — one ModelForm configured for question or farm-visit fields; assigns product context server-side.
- `apps/consultations/views.py` — kind selection, product resolution, save/notify/redirect and thank-you view.
- `apps/consultations/ratelimit.py` — visitor IP selection and cache-based submission limit.
- `apps/consultations/notifications.py` — message formatting and Telegram API call.
- `apps/consultations/admin.py` — read-only customer detail and product context; status workflow.
- `templates/consultations/form.html`, `thank_you.html` — public forms and confirmation.

## 7. Regression coverage

The consultation test suite should cover:

- each form kind and its required/optional fields;
- honeypot behavior, phone validation, field limits and rate limiting;
- product ID absent, valid, malformed and unknown;
- product relation persistence, forged POST product ID rejection and farm-visit isolation;
- confirmation page product context;
- admin product display/search and read-only customer information;
- Telegram message content including product context, sent/failed/not-attempted outcomes and notifier failures;
- the guarantee that a notification failure does not lose a saved request or block the customer confirmation.

The current catalog baseline is recorded in [`../planning/ROADMAP.md`](../planning/ROADMAP.md); do not infer a full-suite result from the catalog test count.
