"""The staff stock page (D47): Habibollah's most frequent job, from his phone.

A searchable list of every product with one large button per row that marks it
available or unavailable. There is no price and no quantity on this site, so
availability is the only stock information there is (D7).

Who may use it: a logged-in staff account that also has the `change_product`
permission. Someone not logged in is sent to the admin login and comes back
here afterwards (`LOGIN_URL`); a staff account without the permission gets a
403, not a login loop.

The button works with no JavaScript at all: it is a normal POST form, and the
server redirects back to the same row. `static/js/stock.js` only makes it
faster, by sending the same form in the background and swapping in the row the
server answers with (the `X-Requested-With: fetch` header asks for that).
"""
from functools import wraps
from urllib.parse import urlencode

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from apps.catalog.models import Product
from apps.catalog.search import search

# Same cap as the public list: search() compares every word with every product.
MAX_QUERY_LENGTH = 100

PERMISSION = "catalog.change_product"


def stock_staff_only(view):
    """Logged in (else the login page), staff with the permission (else 403)."""

    @wraps(view)
    def checked(request, *args, **kwargs):
        user = request.user
        if not (user.is_staff and user.has_perm(PERMISSION)):
            raise PermissionDenied
        return view(request, *args, **kwargs)

    return login_required(checked)


def _clean_query(value) -> str:
    return (value or "").strip()[:MAX_QUERY_LENGTH]


@stock_staff_only
def stock(request):
    """Every product, alphabetical, narrowed by `?q=<text>` with the public search (D38).

    Alphabetical and not "available first" on purpose: a product must stay
    where it is when its button is tapped, or the list would jump under his
    thumb. No pagination (50 to 200 products) and no photos, to keep the page
    light on a weak connection.
    """
    query = _clean_query(request.GET.get("q"))
    products = Product.objects.select_related("product_type").order_by("trade_name")
    results = search(query, products)
    return render(
        request,
        "staff_panel/stock.html",
        {"products": results, "count": len(results), "q": query},
    )


@stock_staff_only
@require_POST
def set_availability(request, pk):
    """Set one product's availability to what the form says (`available` = 1 or 0).

    The wanted state is sent, not "flip it": a double tap, or a page that has
    been open for an hour, can then never turn the product the wrong way round.
    Only `is_available` and `updated_at` are written.
    """
    wanted = request.POST.get("available")
    if wanted not in ("1", "0"):
        return HttpResponseBadRequest()
    product = get_object_or_404(Product.objects.select_related("product_type"), pk=pk)
    product.is_available = wanted == "1"
    product.save(update_fields=["is_available", "updated_at"])

    query = _clean_query(request.POST.get("q"))
    if request.headers.get("x-requested-with") == "fetch":
        # The script swaps this one row in; no new page is loaded.
        return render(request, "staff_panel/_row.html", {"product": product, "q": query})

    # No script: back to the list, search kept, scrolled to the same row.
    target = reverse("staff_panel:stock")
    if query:
        target += "?" + urlencode({"q": query})
    return redirect(f"{target}#product-{product.pk}")
