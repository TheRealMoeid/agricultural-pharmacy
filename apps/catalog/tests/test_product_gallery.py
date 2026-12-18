"""Public product gallery markup, selection and progressive enhancement (D53)."""
from html.parser import HTMLParser
from pathlib import Path

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from apps.catalog.models import Product, ProductImage

from .conftest import make_image_bytes

pytestmark = pytest.mark.django_db


class GalleryThumbnailParser(HTMLParser):
    """Collect thumbnail indexes without depending on HTML attribute order."""

    def __init__(self):
        super().__init__()
        self.indexes = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "button" and "data-gallery-thumbnail" in attributes:
            self.indexes.append(attributes.get("data-gallery-index"))


def make_image(product, name, order):
    return ProductImage.objects.create(
        product=product,
        image=SimpleUploadedFile(name, make_image_bytes(size=(80 + order, 80)), content_type="image/png"),
        order=order,
    )


def detail_html(client, product):
    response = client.get(reverse("catalog:product_detail", args=[product.slug]))
    assert response.status_code == 200
    return response.content.decode()


def test_a_single_image_is_the_main_image_and_can_open_the_viewer(client, product_fields):
    product = Product.objects.create(**product_fields)
    gallery_image = make_image(product, "front.png", 0)
    html = detail_html(client, product)

    assert f'href="{gallery_image.image.url}" data-gallery-open' in html
    assert f'data-gallery-main-image src="{gallery_image.image.url}"' in html
    assert 'data-gallery-thumbnail' not in html
    assert '<dialog data-gallery-dialog' in html
    assert 'data-gallery-zoom-in' in html
    assert 'data-gallery-zoom-out' in html
    assert 'data-gallery-zoom-reset' in html
    assert 'data-gallery-prev' in html and 'data-gallery-next' in html
    assert 'src="/static/js/product-gallery.js" defer' in html


def test_multiple_images_render_ordered_thumbnails_and_selected_primary(client, product_fields):
    product = Product.objects.create(**product_fields)
    second = make_image(product, "second.png", 1)
    first = make_image(product, "first.png", 0)
    html = detail_html(client, product)

    assert html.index(first.image.url) < html.index(second.image.url)

    thumbnails = GalleryThumbnailParser()
    thumbnails.feed(html)
    assert thumbnails.indexes == ["0", "1"]

    assert f'href="{first.image.url}" data-gallery-source hidden' in html
    assert f'href="{second.image.url}" data-gallery-source hidden' in html
    assert 'aria-pressed="true"' in html
    assert html.count('data-gallery-thumbnail') == 2
    assert f'<img data-gallery-main-image src="{first.image.url}"' in html


def test_product_without_images_keeps_the_existing_placeholder_and_no_viewer(client, product_fields):
    product = Product.objects.create(**product_fields)
    html = detail_html(client, product)

    assert "<svg" in html
    assert 'data-gallery-dialog' not in html
    assert 'data-gallery-open' not in html


def test_the_product_list_uses_the_first_image_in_gallery_order(client, product_fields):
    product = Product.objects.create(**product_fields)
    later = make_image(product, "later.png", 3)
    primary = make_image(product, "primary.png", 0)

    response = client.get(reverse("catalog:product_list"))
    html = response.content.decode()

    assert response.status_code == 200
    assert primary.image.thumb_url in html
    assert later.image.thumb_url not in html


def test_the_gallery_javascript_is_local_and_has_no_framework_dependency():
    script = (Path(__file__).resolve().parents[3] / "static" / "js" / "product-gallery.js").read_text(encoding="utf-8")
    assert "dialog.showModal" in script
    assert 'event.key === "Escape"' not in script  # native dialog Escape handling is retained
    assert 'event.key === "ArrowRight"' in script
    assert 'event.key === "ArrowLeft"' in script
    assert "MAX_ZOOM = 4" in script
    assert "fetch(" not in script
    assert "https://" not in script
    assert 'thumbnail.parentNode.querySelector("[data-gallery-source]")' in script
    assert "src: sourceLink.href" in script
    assert 'thumbnail.getAttribute("data-full-src")' not in script
    assert "mainImage.src = images[index].src;" in script
    assert "mainLink.href = images[index].src;" in script
    assert "viewerImage.src = images[index].src;" in script
