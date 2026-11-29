"""The header's call button on a landscape phone.

A phone turned sideways is wider than the `md` breakpoint, so it gets the
header button instead of the bottom call bar. In a narrow header that button
used to shrink and break the number onto a second line. `shrink-0` makes it
keep the width of its own text, and the menu wraps instead.
"""
import re

import pytest
from django.urls import reverse

pytestmark = pytest.mark.django_db


def header_button_classes(client, url):
    html = client.get(url).content.decode()
    header = re.search(r"<header.*?</header>", html, re.S).group(0)
    return re.search(r'<a href="/click/call/[^"]*" class="([^"]*)"', header).group(1).split()


@pytest.mark.parametrize("name", ["pages:home", "pages:contact", "catalog:product_list"])
def test_the_header_call_button_never_shrinks(client, name):
    classes = header_button_classes(client, reverse(name))
    assert "shrink-0" in classes
    assert "hidden" in classes and "md:inline-flex" in classes  # still only for wide screens


def test_shrink_0_is_already_in_the_built_stylesheet():
    # No new Tailwind class was needed, so site.css does not have to be rebuilt.
    from pathlib import Path

    css = (Path(__file__).resolve().parents[3] / "static" / "css" / "site.css").read_text(encoding="utf-8")
    assert ".shrink-0{flex-shrink:0}" in css
