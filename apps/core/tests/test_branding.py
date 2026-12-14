"""Tests for the logo, the favicon and where the pages use them (D51).

The image files are checked for what the pages rely on: the tab icons have a
transparent background, the iPhone icon does not, and the header emblem keeps
the shape its box in `templates/base.html` is drawn for.
"""
import re
from pathlib import Path

import pytest
from django.contrib.staticfiles import finders
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
IMG = ROOT / "static" / "img"

FAVICON = "img/favicon-32.png"
TOUCH_ICON = "img/apple-touch-icon.png"
EMBLEM = "img/logo-emblem.webp"

PAGES = ["/", "/products/", "/experts/", "/contact/", "/consultation/", "/articles/", "/no-such-page/"]
ICON_LINK = '<link rel="icon" type="image/png" sizes="32x32" href="/static/img/favicon-32.png">'
TOUCH_LINK = '<link rel="apple-touch-icon" href="/static/img/apple-touch-icon.png">'


def alpha_at(image, xy):
    return image.convert("RGBA").getpixel(xy)[3]


# --- the files ------------------------------------------------------------------------------


@pytest.mark.parametrize("name", [FAVICON, TOUCH_ICON, EMBLEM])
def test_every_image_can_be_found_by_django(name):
    assert finders.find(name), name


def test_the_tab_icon_is_a_small_square_png_with_a_transparent_background():
    image = Image.open(IMG / "favicon-32.png")
    assert (image.format, image.size, image.mode) == ("PNG", (32, 32), "RGBA")
    for corner in [(0, 0), (31, 0), (0, 31), (31, 31)]:
        assert alpha_at(image, corner) == 0, corner  # blends in with any tab colour
    assert image.getchannel("A").getextrema()[1] == 255  # and the emblem itself is solid


def test_the_touch_icon_is_opaque_because_iphones_fill_transparency_with_black():
    image = Image.open(IMG / "apple-touch-icon.png")
    assert (image.format, image.size, image.mode) == ("PNG", (180, 180), "RGB")
    assert image.getpixel((0, 0)) == (255, 255, 255)


def test_the_header_emblem_is_a_small_webp_with_a_transparent_background():
    path = IMG / "logo-emblem.webp"
    image = Image.open(path)
    assert (image.format, image.mode) == ("WEBP", "RGBA")
    for corner in [(0, 0), (image.width - 1, 0), (0, image.height - 1), (image.width - 1, image.height - 1)]:
        assert alpha_at(image, corner) <= 8, corner
    # Shown on every page. Kept under 20 KB so a full-size export cannot slip in.
    assert path.stat().st_size < 20_000


def test_the_tab_icon_and_the_touch_icon_are_small():
    # Kept as a guard against a full-size export, not as a byte budget.
    assert (IMG / "favicon-32.png").stat().st_size < 12_000
    assert (IMG / "apple-touch-icon.png").stat().st_size < 40_000


def test_the_header_box_has_the_shape_of_the_emblem_file():
    image = Image.open(IMG / "logo-emblem.webp")
    base = (ROOT / "templates" / "base.html").read_text(encoding="utf-8")
    width, height = re.search(r"width:([\d.]+)rem;height:([\d.]+)rem;background:url", base).groups()
    assert float(width) / float(height) == pytest.approx(image.width / image.height, abs=0.01)


# --- the pages --------------------------------------------------------------------------------


@pytest.mark.django_db
@pytest.mark.parametrize("path", PAGES)
def test_every_page_links_the_tab_icon_and_the_touch_icon(client, path):
    html = client.get(path).content.decode()
    assert html.count(ICON_LINK) == 1
    assert html.count(TOUCH_LINK) == 1


@pytest.mark.django_db
@pytest.mark.parametrize("path", PAGES)
def test_every_page_has_one_description(client, path):
    html = client.get(path).content.decode()
    found = re.findall(r'<meta name="description" content="([^"]*)">', html)
    assert len(found) == 1 and len(found[0]) > 30
    assert "\u0642\u06cc\u0645\u062a" not in found[0]  # قیمت: no prices anywhere on the site
    assert "\u062a\u0648\u0645\u0627\u0646" not in found[0]  # تومان


@pytest.mark.django_db
def test_the_description_names_the_store_from_the_settings(client):
    from apps.core.models import SiteSettings

    site = SiteSettings.load()
    site.store_name = "\u0646\u0627\u0645 \u0622\u0632\u0645\u0627\u06cc\u0634\u06cc"  # نام آزمایشی
    site.save()
    html = client.get("/").content.decode()
    assert re.search(r'<meta name="description" content="' + site.store_name, html)


@pytest.mark.django_db
def test_the_header_shows_the_emblem_next_to_the_store_name_as_decoration(client):
    from apps.core.models import SiteSettings

    html = client.get("/contact/").content.decode()
    header = re.search(r"<header.*?</header>", html, re.S).group(0)
    emblem = re.search(r'<span aria-hidden="true"[^>]*style="[^"]*url\(/static/img/logo-emblem\.webp\)[^"]*"></span>', header)
    assert emblem, "the emblem is missing from the header"
    assert SiteSettings.load().store_name in header  # the name is still real text beside it
    assert "<img" not in header  # decoration, so no image element with an alt text


@pytest.mark.django_db
def test_the_emblem_is_only_in_the_header(client):
    main = re.search(r"<main[^>]*>(.*?)</main>", client.get("/").content.decode(), re.S).group(1)
    assert "logo-emblem" not in main


# --- /favicon.ico -------------------------------------------------------------------------------


@pytest.mark.django_db
def test_favicon_ico_redirects_to_the_tab_icon_without_touching_the_database(client, django_assert_num_queries):
    with django_assert_num_queries(0):
        response = client.get("/favicon.ico")
    assert response.status_code == 302  # not permanent: browsers keep a 301 forever
    assert response.url == "/static/img/favicon-32.png"
