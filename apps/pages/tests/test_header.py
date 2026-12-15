"""The header: its call button on a landscape phone, and how it hides on scroll (D48).

A phone turned sideways is wider than the `md` breakpoint, so it gets the
header button instead of the bottom call bar. In a narrow header that button
used to shrink and break the number onto a second line. `shrink-0` makes it
keep the width of its own text, and the menu wraps instead.

The header is sticky on every page. `static/js/header.js` slides it away when
the visitor scrolls down and brings it back when they scroll up a little. The
script itself cannot be run by pytest; these tests pin everything around it.
"""
import re
from pathlib import Path

import pytest
from django.contrib.staticfiles import finders
from django.urls import reverse

pytestmark = pytest.mark.django_db

ROOT = Path(__file__).resolve().parents[3]
PAGES = ["pages:home", "pages:contact", "catalog:product_list", "pages:experts", "consultations:form"]
HIDE = "-translate-y-full"


def header_of(client, url):
    html = client.get(url).content.decode()
    return html, re.search(r"<header.*?</header>", html, re.S).group(0)


def header_button_classes(client, url):
    _, header = header_of(client, url)
    return re.search(r'<a href="/click/call/[^\"]*" class="([^\"]*)"', header).group(1).split()


def css_text():
    return (ROOT / "static" / "css" / "site.css").read_text(encoding="utf-8")


def script_text():
    return (ROOT / "static" / "js" / "header.js").read_text(encoding="utf-8")


# --- the call button in landscape ------------------------------------------------------------------


@pytest.mark.parametrize("name", ["pages:home", "pages:contact", "catalog:product_list"])
def test_the_header_call_button_never_shrinks(client, name):
    classes = header_button_classes(client, reverse(name))
    assert "shrink-0" in classes
    assert "hidden" in classes and "md:inline-flex" in classes  # still only for wide screens


# --- the header leaves on scroll down and returns on scroll up (D48) --------------------------------


@pytest.mark.parametrize("name", PAGES)
def test_the_header_is_sticky_and_starts_in_view_on_every_page(client, name):
    html, _ = header_of(client, reverse(name))
    tag = re.search(r"<header[^>]*>", html).group(0)
    classes = re.search(r'class="([^\"]*)"', tag).group(1).split()
    for needed in ("sticky", "top-0", "z-10", "transition-transform"):
        assert needed in classes, needed
    assert 'id="site-header"' in tag
    assert HIDE not in classes  # shown until the script decides otherwise


def test_the_header_names_the_class_the_script_uses_to_hide_it(client):
    # The class is carried by the template so that Tailwind builds it; the script reads it from here.
    html, _ = header_of(client, reverse("pages:home"))
    assert f'data-hide="{HIDE}"' in re.search(r"<header[^>]*>", html).group(0)


def test_the_motion_is_switched_off_for_people_who_ask_for_less_motion(client):
    html, _ = header_of(client, reverse("pages:home"))
    assert "motion-reduce:transition-none" in re.search(r"<header[^>]*>", html).group(0)


def test_every_page_loads_the_script_from_our_own_site(client):
    for name in PAGES:
        html = client.get(reverse(name)).content.decode()
        assert '<script src="/static/js/header.js" defer></script>' in html
        assert not re.search(r'(?:src|href|action)=["\']?(?:https?:)?//', html)


def test_the_html_keeps_anchored_rows_clear_of_the_sticky_header(client):
    html, _ = header_of(client, reverse("pages:home"))
    assert "scroll-pt-28" in re.search(r"<html[^>]*>", html).group(0)


def test_the_script_is_found_by_django():
    assert finders.find("js/header.js")


def test_the_script_reads_the_class_from_the_header_and_is_plain_es5():
    js = script_text()
    assert 'getAttribute("data-hide")' in js
    assert 'getElementById("site-header")' in js
    # Old phones: no arrow functions, let, const or template strings.
    code = re.sub(r"/\*.*?\*/|//[^\n]*", "", js, flags=re.S)
    assert not re.search(r"=>|\blet\b|\bconst\b|`", code)


def test_the_built_stylesheet_has_every_class_the_header_needs():
    # If this fails: python scripts/tailwind.py build, and commit static/css/site.css.
    css = css_text()
    for selector in (".sticky{", ".top-0{", ".z-10{", ".transition-transform{", f".{HIDE}{{", ".scroll-pt-28{"):
        assert selector in css, selector
    assert ".motion-reduce\\:transition-none{" in css


def test_product_specific_call_bar_script_is_not_loaded_on_other_pages(client):
    for name in PAGES:
        html = client.get(reverse(name)).content.decode()
        assert "/static/js/product-call-bar.js" not in html
        assert 'id="call-bar"' in html  # non-product pages keep the ordinary fixed call bar
