"""Tests for the staff stock page (D47).

As in the other tests, letters that look alike (Arabic and Persian kaf) are
written as escapes.
"""
import re
from urllib.parse import parse_qs, urlencode, urlsplit

import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.contrib.staticfiles import finders
from django.db import connection
from django.test import Client
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from apps.catalog.models import Product, ProductType
from apps.staff_panel.views import MAX_QUERY_LENGTH

pytestmark = pytest.mark.django_db

STOCK = "/staff/stock/"
AVAILABLE = "\u0645\u0648\u062c\u0648\u062f"  # موجود
UNAVAILABLE = "\u0641\u0639\u0644\u0627\u064b \u0645\u0648\u062c\u0648\u062f \u0646\u06cc\u0633\u062a"  # فعلاً موجود نیست
ARABIC_KAF = "\u0643"
PERSIAN_KAF = "\u06a9"
SCORE = "\u0627\u0633" + PERSIAN_KAF + "\u0648\u0631"  # اسکور
SCORE_ARABIC_KAF = "\u0627\u0633" + ARABIC_KAF + "\u0648\u0631"
WHEAT = "\u06af\u0646\u062f\u0645"  # گندم
PASSWORD = "pw-for-tests-123"


def toggle_url(product):
    return reverse("staff_panel:set_availability", args=[product.pk])


def make(trade_name="a", **overrides):
    kind, _ = ProductType.objects.get_or_create(name="\u0642\u0627\u0631\u0686\u200c\u06a9\u0634")
    fields = dict(
        trade_name=trade_name,
        generic_name="g",
        product_type=kind,
        manufacturer="m",
        importer="i",
        country_of_origin="c",
    )
    return Product.objects.create(**{**fields, **overrides})


def logged_in(user, **client_kwargs):
    client = Client(**client_kwargs)
    client.force_login(user)
    return client


def make_user(name, permission=True, **extra):
    user = get_user_model().objects.create_user(name, password=PASSWORD, **extra)
    if permission:
        user.user_permissions.add(Permission.objects.get(codename="change_product", content_type__app_label="catalog"))
    return user


@pytest.fixture
def stock_client():
    """Habibollah: a staff account with the change-product permission."""
    return logged_in(make_user("habib", is_staff=True))


@pytest.fixture
def admin_client():
    user = get_user_model().objects.create_superuser("boss", "boss@example.com", PASSWORD)
    return logged_in(user)


def html_of(client, **params):
    response = client.get(STOCK, params)
    assert response.status_code == 200
    return response.content.decode()


def names(response):
    return [p.trade_name for p in response.context["products"]]


# --- addresses ---------------------------------------------------------------------------------


def test_the_addresses():
    assert reverse("staff_panel:stock") == STOCK
    assert reverse("staff_panel:set_availability", args=[7]) == "/staff/stock/7/availability/"


def test_login_url_is_the_admin_login():
    from django.conf import settings

    assert settings.LOGIN_URL == "admin:login"


# --- who may come in -----------------------------------------------------------------------------


def test_someone_not_logged_in_is_sent_to_the_admin_login_and_back(client):
    response = client.get(STOCK, {"q": "x"})
    assert response.status_code == 302
    login = urlsplit(response.url)
    assert login.path == reverse("admin:login")
    # Compared as a value, not as text: Django decides which characters to escape.
    assert parse_qs(login.query)["next"] == [f"{STOCK}?q=x"]


def test_someone_not_logged_in_cannot_change_anything(client):
    product = make()
    response = client.post(toggle_url(product), {"available": "0"})
    assert response.status_code == 302 and response.url.startswith(reverse("admin:login"))
    product.refresh_from_db()
    assert product.is_available is True


def test_staff_without_the_permission_gets_a_403_not_a_login_loop():
    product = make()
    client = logged_in(make_user("helper", permission=False, is_staff=True))
    assert client.get(STOCK).status_code == 403
    assert client.post(toggle_url(product), {"available": "0"}).status_code == 403
    product.refresh_from_db()
    assert product.is_available is True


def test_an_account_with_the_permission_but_not_staff_is_refused():
    client = logged_in(make_user("outsider", is_staff=False))
    assert client.get(STOCK).status_code == 403


def test_the_staff_account_with_the_permission_is_let_in(stock_client):
    assert stock_client.get(STOCK).status_code == 200


def test_a_superuser_is_let_in(admin_client):
    assert admin_client.get(STOCK).status_code == 200


# --- the page ------------------------------------------------------------------------------------


def test_the_page_is_persian_rtl_hidden_from_search_engines_and_loads_its_script(stock_client):
    make()
    html = html_of(stock_client)
    assert '<html lang="fa" dir="rtl"' in html
    assert '<meta name="robots" content="noindex, nofollow">' in html
    assert 'src="/static/js/stock.js"' in html
    assert re.findall(r"<h1[^>]*>(.*?)</h1>", html) == ["\u0645\u0648\u062c\u0648\u062f\u06cc \u0645\u062d\u0635\u0648\u0644\u0627\u062a"]


def test_the_page_loads_nothing_from_other_websites_and_uses_only_two_weights(stock_client):
    make()
    html = html_of(stock_client)
    assert not re.search(r'(?:src|href|action)=["\']?(?:https?:)?//', html)
    assert not re.search(r"font-(thin|extralight|light|medium|semibold|extrabold|black)", html)


def test_the_script_is_found_by_django():
    assert finders.find("js/stock.js")


def test_the_public_menu_is_left_off_the_page(stock_client):
    make()
    header = re.search(r"<header.*?</header>", html_of(stock_client), re.S).group(0)
    assert 'href="/products/"' not in header


def test_every_product_is_listed_alphabetically_available_or_not(stock_client):
    make("c")
    make("a", is_available=False)
    make("b")
    response = stock_client.get(STOCK)
    assert names(response) == ["a", "b", "c"]
    assert response.content.decode().count("data-toggle") == 3


def test_a_row_shows_the_names_the_type_and_a_text_badge(stock_client):
    make("a", generic_name="generic-a")
    make("b", is_available=False)
    html = html_of(stock_client)
    assert "generic-a" in html
    assert "\u0642\u0627\u0631\u0686\u200c\u06a9\u0634" in html
    assert re.search(rf'data-badge="available"[^>]*>{AVAILABLE}</span>', html)
    assert re.search(rf'data-badge="unavailable"[^>]*>{UNAVAILABLE}</span>', html)


def test_each_button_asks_for_the_opposite_of_the_current_state(stock_client):
    on = make("a")
    off = make("b", is_available=False)
    html = html_of(stock_client)
    row = lambda product: re.search(rf'<li id="product-{product.pk}".*?</li>', html, re.S).group(0)
    assert 'name="available" value="0"' in row(on)
    assert 'name="available" value="1"' in row(off)
    assert f'action="{toggle_url(on)}"' in row(on)


def test_every_form_has_a_csrf_token(stock_client):
    make("a")
    make("b")
    assert html_of(stock_client).count('name="csrfmiddlewaretoken"') == 2


def test_the_empty_catalog_has_its_own_message(stock_client):
    html = html_of(stock_client)
    assert 'id="empty"' in html and "<ul" not in html


# --- search --------------------------------------------------------------------------------------


def test_the_search_ignores_which_kaf_was_typed(stock_client):
    make(SCORE)
    make("other")
    assert names(stock_client.get(STOCK, {"q": SCORE_ARABIC_KAF})) == [SCORE]


def test_the_search_also_finds_by_crop(stock_client, db):
    from apps.catalog.models import Crop

    product = make("a")
    product.crops.add(Crop.objects.create(name=WHEAT))
    make("b")
    assert names(stock_client.get(STOCK, {"q": WHEAT})) == ["a"]


def test_nothing_found_says_so_and_offers_to_show_everything(stock_client):
    make("a")
    html = html_of(stock_client, q="\u0646\u0627\u06cc\u0627\u0628\u06cc\u0627\u0628")
    section = re.search(r'<section id="empty".*?</section>', html, re.S).group(0)
    assert "\u0645\u062d\u0635\u0648\u0644\u06cc \u067e\u06cc\u062f\u0627 \u0646\u0634\u062f" in section
    assert f'href="{STOCK}"' in section


def test_the_search_text_stays_in_the_box_and_in_every_form_and_is_escaped(stock_client):
    make(SCORE)
    html = html_of(stock_client, q=SCORE)
    assert f'value="{SCORE}"' in html
    assert f'<input type="hidden" name="q" value="{SCORE}">' in html
    assert "<script>alert(1)</script>" not in html_of(stock_client, q='"><script>alert(1)</script>')


def test_a_very_long_search_is_cut_not_refused(stock_client):
    make("a")
    response = stock_client.get(STOCK, {"q": "x" * 5000})
    assert response.status_code == 200
    assert len(response.context["q"]) == MAX_QUERY_LENGTH


# --- the toggle ----------------------------------------------------------------------------------


def test_a_get_never_changes_anything(stock_client):
    product = make()
    assert stock_client.get(toggle_url(product), {"available": "0"}).status_code == 405
    product.refresh_from_db()
    assert product.is_available is True


def test_posting_zero_makes_it_unavailable_and_one_makes_it_available_again(stock_client):
    product = make()
    stock_client.post(toggle_url(product), {"available": "0"})
    product.refresh_from_db()
    assert product.is_available is False
    stock_client.post(toggle_url(product), {"available": "1"})
    product.refresh_from_db()
    assert product.is_available is True


def test_sending_the_same_state_twice_changes_nothing_more(stock_client):
    product = make()
    for _ in range(3):
        assert stock_client.post(toggle_url(product), {"available": "0"}).status_code == 302
    product.refresh_from_db()
    assert product.is_available is False


@pytest.mark.parametrize("bad", [None, "", "2", "true", "yes", "-1"])
def test_anything_but_one_or_zero_is_a_bad_request(stock_client, bad):
    product = make()
    data = {} if bad is None else {"available": bad}
    assert stock_client.post(toggle_url(product), data).status_code == 400
    product.refresh_from_db()
    assert product.is_available is True


def test_an_unknown_product_is_a_404(stock_client):
    assert stock_client.post("/staff/stock/99999/availability/", {"available": "0"}).status_code == 404


def test_only_the_availability_and_the_change_time_are_written(stock_client):
    product = make(trade_name=SCORE, usage="line one\nline two", dosage="2 l")
    before = Product.objects.get(pk=product.pk)
    stock_client.post(toggle_url(product), {"available": "0"})
    after = Product.objects.get(pk=product.pk)
    assert after.is_available is False
    assert after.updated_at > before.updated_at
    for field in ("trade_name", "slug", "usage", "dosage", "generic_name", "product_type_id", "created_at"):
        assert getattr(after, field) == getattr(before, field), field


def test_the_other_products_are_left_alone(stock_client):
    one, two = make("a"), make("b")
    stock_client.post(toggle_url(one), {"available": "0"})
    two.refresh_from_db()
    assert two.is_available is True


def test_a_post_without_the_csrf_token_is_refused():
    product = make()
    strict = logged_in(make_user("habib", is_staff=True), enforce_csrf_checks=True)
    assert strict.post(toggle_url(product), {"available": "0"}).status_code == 403
    product.refresh_from_db()
    assert product.is_available is True


def test_the_public_pages_follow_the_change_at_once(stock_client, client):
    product = make(SCORE)
    assert re.search(r'data-badge="available"', client.get("/products/").content.decode())
    stock_client.post(toggle_url(product), {"available": "0"})
    public = client.get("/products/").content.decode()
    assert re.search(rf'data-badge="unavailable"[^>]*>{UNAVAILABLE}</span>', public)
    assert 'data-badge="available"' not in public


# --- what the visitor gets back -------------------------------------------------------------------


def test_without_the_script_the_visitor_goes_back_to_the_same_row(stock_client):
    product = make()
    response = stock_client.post(toggle_url(product), {"available": "0"})
    assert response.status_code == 302
    assert response.url == f"{STOCK}#product-{product.pk}"


def test_the_search_is_kept_when_the_visitor_goes_back(stock_client):
    product = make(SCORE)
    response = stock_client.post(toggle_url(product), {"available": "0", "q": SCORE})
    assert response.url == f"{STOCK}?{urlencode({'q': SCORE})}#product-{product.pk}"


def test_a_very_long_search_in_the_post_is_cut_too(stock_client):
    product = make()
    response = stock_client.post(toggle_url(product), {"available": "0", "q": "x" * 5000})
    assert response.url.count("x") == MAX_QUERY_LENGTH


def test_the_script_gets_just_the_new_row(stock_client):
    product = make("a")
    other = make("b")
    response = stock_client.post(toggle_url(product), {"available": "0", "q": "a"}, HTTP_X_REQUESTED_WITH="fetch")
    html = response.content.decode()
    assert response.status_code == 200
    assert "<html" not in html
    assert html.count("<li ") == 1
    assert f'id="product-{product.pk}"' in html and f'id="product-{other.pk}"' not in html
    assert re.search(rf'data-badge="unavailable"[^>]*>{UNAVAILABLE}</span>', html)
    assert 'name="available" value="1"' in html  # the next tap puts it back
    assert '<input type="hidden" name="q" value="a">' in html
    assert 'name="csrfmiddlewaretoken"' in html


def test_the_script_is_told_about_a_failure_by_the_status(stock_client):
    product = make()
    response = stock_client.post(toggle_url(product), {"available": "x"}, HTTP_X_REQUESTED_WITH="fetch")
    assert response.status_code == 400


# --- queries ---------------------------------------------------------------------------------------


def count_queries(client, **params):
    with CaptureQueriesContext(connection) as queries:
        assert client.get(STOCK, params).status_code == 200
    return len(queries)


def test_the_number_of_queries_does_not_depend_on_the_number_of_products(stock_client):
    for i in range(3):
        make(f"p{i}")
    stock_client.get(STOCK)  # the site settings row is created on the first request
    few = count_queries(stock_client)
    few_search = count_queries(stock_client, q="p")
    for i in range(3, 30):
        make(f"p{i}")
    assert Product.objects.count() == 30
    assert count_queries(stock_client) == few
    assert count_queries(stock_client, q="p") == few_search
