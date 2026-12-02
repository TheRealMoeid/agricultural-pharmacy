"""Tests for the site-styled 404 and 500 pages (D49).

Both pages only appear with DEBUG off, which is how pytest-django runs. The 404
page is an ordinary page of the site. The 500 page is deliberately not: it
must not need the database, because it may be shown because the database failed.
"""
import importlib
import re
from pathlib import Path
from urllib.parse import quote

import pytest
from django.test import Client, RequestFactory
from django.urls import Resolver404, clear_url_caches, resolve
from django.views.defaults import server_error

from apps.core.models import SiteSettings
from apps.core.phone import to_international

pytestmark = pytest.mark.django_db

ROOT = Path(__file__).resolve().parents[3]
HEADING_404 = "\u0627\u06cc\u0646 \u0635\u0641\u062d\u0647 \u067e\u06cc\u062f\u0627 \u0646\u0634\u062f"  # این صفحه پیدا نشد
HEADING_500 = "\u0645\u0634\u06a9\u0644\u06cc \u067e\u06cc\u0634 \u0622\u0645\u062f"  # مشکلی پیش آمد


def call_href(path):
    return f'href="/click/call/?from={quote(path)}"'


def template_names(response):
    return [template.name for template in response.templates]


# --- 404 -----------------------------------------------------------------------------------


def test_an_unknown_address_gets_the_site_styled_404(client):
    response = client.get("/no-such-page/")
    html = response.content.decode()
    assert response.status_code == 404
    assert "404.html" in template_names(response)
    assert '<html lang="fa" dir="rtl"' in html
    assert re.findall(r"<h1[^>]*>(.*?)</h1>", html) == [HEADING_404]


def test_the_404_keeps_the_menu_and_the_call_bar(client):
    html = client.get("/no-such-page/").content.decode()
    header = re.search(r"<header.*?</header>", html, re.S).group(0)
    assert 'href="/products/"' in header
    assert 'id="call-bar"' in html
    assert "/click/call/" not in header  # the card carries the call button on wide screens
    assert html.count(call_href("/no-such-page/")) == 2  # call bar, the card's own button


def test_other_pages_keep_the_header_call_button(client):
    header = re.search(r"<header.*?</header>", client.get("/contact/").content.decode(), re.S).group(0)
    assert call_href("/contact/") in header


def test_the_404_offers_a_way_onward_and_a_leaf_icon(client):
    section = re.search(r"<section.*?</section>", client.get("/no-such-page/").content.decode(), re.S).group(0)
    assert 'href="/products/"' in section
    assert 'href="/"' in section
    assert "<svg" in section and 'aria-hidden="true"' in section


def test_the_404_call_button_is_for_wide_screens_because_phones_have_the_call_bar(client):
    html = client.get("/no-such-page/").content.decode()
    section = re.search(r"<section.*?</section>", html, re.S).group(0)
    button = re.search(r'<a href="/click/call/[^"]*" class="([^"]*)"', section)
    classes = button.group(1).split()
    assert "hidden" in classes and "md:inline-flex" in classes
    assert 'id="call-bar"' in html  # what a phone uses instead


def test_the_404_call_label_keeps_a_gap_and_the_number_left_to_right(client):
    section = re.search(r"<section.*?</section>", client.get("/no-such-page/").content.decode(), re.S).group(0)
    button = re.search(r'<a href="/click/call/[^"]*" class="([^"]*)">(.*?)</a>', section, re.S)
    assert "gap-2" in button.group(1).split()  # a margin on the number would land on the wrong side
    assert re.search(r'<span dir="ltr">0911 274 7628</span>', button.group(2))
    assert "ms-2" not in button.group(1) and "ms-2" not in button.group(2)


def test_the_404_card_spaces_its_parts_evenly(client):
    section = re.search(r"<section.*?</section>", client.get("/no-such-page/").content.decode(), re.S).group(0)
    assert re.search(r'<div class="[^"]*\bflex-col\b[^"]*\bgap-4\b[^"]*\bpy-6\b', section)


def test_a_persian_path_renders_the_404_without_errors(client):
    path = "/\u0635\u0641\u062d\u0647-\u0646\u0627\u0645\u0639\u0644\u0648\u0645/"  # /صفحه-نامعلوم/
    response = client.get(quote(path))
    assert response.status_code == 404
    assert call_href(path) in response.content.decode()
    assert re.findall(r"<h1[^>]*>(.*?)</h1>", response.content.decode()) == [HEADING_404]


@pytest.mark.parametrize("path", ["/" + "a" * 5000 + "/", "/" + "\u0635" * 2000 + "/"])
def test_a_very_long_path_renders_the_404_without_errors(client, path):
    response = client.get(quote(path))
    html = response.content.decode()
    assert response.status_code == 404
    assert html.count("<h1") == 1
    assert HEADING_404 in html


def test_the_path_is_never_echoed_as_markup(client):
    html = client.get(quote("/<script>alert(1)</script>/")).content.decode()
    assert "<script>alert(1)</script>" not in html


def test_the_tap_counter_records_the_missing_address_as_the_page(client):
    path = "/\u0627\u0633\u06a9\u0648\u0631/"  # /اسکور/
    html = client.get(quote(path)).content.decode()
    assert call_href(path) in html


def test_an_http404_raised_inside_a_view_gets_the_same_page(client):
    response = client.get("/click/sms/")  # track_click raises Http404 for an unknown kind
    assert response.status_code == 404
    assert "404.html" in template_names(response)


def test_the_friendly_product_and_article_pages_are_not_replaced(client):
    product = client.get("/products/no-such-product/")
    article = client.get("/articles/no-such-article/")
    assert "404.html" not in template_names(product)
    assert "404.html" not in template_names(article)
    assert "catalog/product_not_found.html" in template_names(product)
    assert "articles/article_not_found.html" in template_names(article)


def test_the_404_loads_nothing_from_other_websites_and_uses_only_two_weights(client):
    html = client.get("/no-such-page/").content.decode()
    assert not re.search(r'(?:src|href|action)=["\']?(?:https?:)?//', html)
    assert not re.search(r"font-(thin|extralight|light|medium|semibold|extrabold|black)", html)


# --- 500 ----------------------------------------------------------------------------------


def test_a_crash_shows_the_500_page(monkeypatch):
    # Break the very thing the base template depends on. A request that raises
    # goes through Django's real handler and comes back as a 500.
    def broken():
        raise RuntimeError("the database is gone")

    monkeypatch.setattr(SiteSettings, "load", broken)
    response = Client(raise_request_exception=False).get("/")
    html = response.content.decode()
    assert response.status_code == 500
    assert "500.html" in template_names(response)
    assert HEADING_500 in html
    assert 'href="tel:+989112747628"' in html


def test_the_500_page_makes_no_database_queries(django_assert_num_queries):
    with django_assert_num_queries(0):
        response = server_error(RequestFactory().get("/"))
    assert response.status_code == 500
    assert HEADING_500 in response.content.decode()


def test_the_500_page_is_standalone():
    source = (ROOT / "templates" / "500.html").read_text(encoding="utf-8")
    assert "{% extends" not in source
    assert "{% url" not in source  # a broken URL configuration could be why the page is shown
    assert "click_url" not in source
    assert "{{" not in source  # no context variables at all


def test_the_500_page_has_no_tracked_link_and_loads_nothing_from_other_websites():
    html = server_error(RequestFactory().get("/")).content.decode()
    assert "/click/" not in html
    assert not re.search(r'(?:src|href|action)=["\']?(?:https?:)?//', html)
    assert '<html lang="fa" dir="rtl"' in html
    assert '<meta name="robots" content="noindex">' in html


def test_the_500_page_has_its_own_critical_styles_in_case_the_stylesheet_fails():
    html = server_error(RequestFactory().get("/")).content.decode()
    assert '<link rel="stylesheet" href="/static/css/site.css">' in html  # the full look and the font
    style = re.search(r"<style>(.*?)</style>", html, re.S).group(1)
    for needed in (
        "direction:rtl",
        "background:#fafaf9",  # the page
        "color:#1c1917",  # the text
        "background:#2e7d3a",  # the call button's green
        "padding:0 1.25rem",  # the call button's padding
        "border-radius:.5rem",  # the card and the button
    ):
        assert needed in style, needed


def test_the_500_page_has_the_three_actions_and_the_leaf():
    html = server_error(RequestFactory().get("/")).content.decode()
    assert 'href="tel:+989112747628"' in html  # primary
    assert '<a href="">' in html  # try again: reloads the page that failed, no script
    assert '<a href="/">' in html  # home
    assert "<script" not in html
    assert "<svg" in html and 'aria-hidden="true"' in html
    assert re.search(r'<span dir="ltr">0911 274 7628</span>', html)


def test_the_500_message_is_short_and_has_no_technical_detail():
    html = server_error(RequestFactory().get("/")).content.decode()
    text = re.sub(r"<style>.*?</style>|<[^>]+>", " ", html, flags=re.S)
    assert HEADING_500 in text
    for word in ("Traceback", "Exception", "Error", "500", "database"):
        assert word not in text


def test_the_typed_in_number_is_still_the_stores_default_number():
    default = SiteSettings._meta.get_field("phone").default
    html = server_error(RequestFactory().get("/")).content.decode()
    assert f'href="tel:+{to_international(default)}"' in html


# --- the preview routes (DEBUG only) -------------------------------------------------------


@pytest.fixture
def debug_urls(settings):
    """Reload the URL configuration with DEBUG on, and put it back afterwards."""
    import config.urls

    settings.DEBUG = True
    importlib.reload(config.urls)
    clear_url_caches()
    yield
    settings.DEBUG = False
    importlib.reload(config.urls)
    clear_url_caches()


def test_the_preview_routes_do_not_exist_with_debug_off():
    for path in ("/__errors__/404/", "/__errors__/500/"):
        with pytest.raises(Resolver404):
            resolve(path)


def test_the_preview_routes_show_both_pages_with_debug_on(client, debug_urls):
    page_404 = client.get("/__errors__/404/")
    assert page_404.status_code == 404
    assert HEADING_404 in page_404.content.decode()
    page_500 = client.get("/__errors__/500/")
    assert page_500.status_code == 500
    assert HEADING_500 in page_500.content.decode()
