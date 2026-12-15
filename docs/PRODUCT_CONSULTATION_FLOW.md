# Product-aware consultation flow — implementation proposal

**Status:** prepared for review; not committed or merged.

## Proposed decision D53

Store the optional product context on `ConsultationRequest` as a nullable foreign key to `catalog.Product` (`SET_NULL` on product deletion). Only expert questions can carry a product; farm-visit requests cannot. The product ID is resolved from the query string on the server and is not accepted as a customer-editable form field. Show the selected product in the form and confirmation page, the admin inbox and the store notification.

The implementation uses one product per question. A many-to-many selection is deliberately left out until there is a demonstrated need to ask one question about several products.

## Customer flow

A visitor on `/products/<slug>/` can choose between two different next steps:

- **Price and ordering:** call the pharmacy using the existing tracked call link.
- **Product advice:** open the expert question form with `?kind=question&product=<database-id>`.

The form resolves that ID against the product table and displays the selected product. The product is not an editable form field and is not trusted from POST data. A successful request stores the optional product foreign key, carries the ID to the thank-you page, and includes the product name and ID in the Telegram notification and staff inbox.

A general question remains available from the navigation and home page without a selected product. Farm-visit requests never inherit a product, even if an extra query parameter is present.

## Data choice

One product per question is represented by a nullable foreign key from `ConsultationRequest` to `Product`, with `SET_NULL` on deletion. This is intentionally not a many-to-many selection: the entry point is one product's detail page, and the request should retain a simple, direct relationship. A deleted product does not delete the customer's request.

## UI scope

The product page keeps the phone call as the primary action and gives the expert question a separate, clearly described secondary action. The consultation page displays the resolved product and makes required versus optional fields explicit. The thank-you page confirms which product the question concerned. The product detail's main information is grouped by customer task, while the existing mobile call bar, self-hosted fonts, responsive layout, and compressed images remain in place.

## Validation notes

The new tests cover the database ID from product page to form, request persistence, rejection of a forged posted product ID, farm-visit isolation, missing product IDs, the thank-you confirmation, the admin inbox and Telegram message. The project test suite still needs to be run from the local checkout with PostgreSQL available.
