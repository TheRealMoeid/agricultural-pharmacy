"""Only JPEG, PNG and WebP are ever opened (Pillow security audit, D50).

Pillow's Image.open() tries every format it knows, which runs the header
parser of formats this site never accepts. These tests pin that the upload
code restricts it. No crafted or malicious files are used.
"""
import io

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image

from apps.core import images
from apps.core.images import NOT_AN_IMAGE, ImageRejected, load_image, process_image


def upload(fmt="JPEG", name="photo.jpg", mode="RGB"):
    buffer = io.BytesIO()
    Image.new(mode, (50, 40), "green").save(buffer, format=fmt)
    return SimpleUploadedFile(name, buffer.getvalue())


def test_open_is_restricted_to_the_allowed_formats(monkeypatch):
    seen = {}
    real_open = Image.open

    def spy(*args, **kwargs):
        seen["formats"] = kwargs.get("formats")
        return real_open(*args, **kwargs)

    monkeypatch.setattr(images.Image, "open", spy)
    load_image(upload())
    assert sorted(seen["formats"]) == ["JPEG", "PNG", "WEBP"]


@pytest.mark.parametrize("fmt, name", [("JPEG", "a.jpg"), ("PNG", "a.png"), ("WEBP", "a.webp")])
def test_the_three_allowed_formats_still_work(fmt, name):
    assert load_image(upload(fmt, name)).size == (50, 40)


@pytest.mark.parametrize("fmt, name", [("GIF", "a.gif"), ("BMP", "a.bmp"), ("TIFF", "a.tif")])
def test_other_formats_get_the_one_combined_message(fmt, name):
    with pytest.raises(ImageRejected) as exc:
        process_image(upload(fmt, name))
    assert str(exc.value) == NOT_AN_IMAGE
    assert "jpg" in str(exc.value)


def test_a_file_that_starts_like_an_xbm_is_refused():
    fake = SimpleUploadedFile("a.jpg", b"#define x_width 1\n#define x_height 1\n")
    with pytest.raises(ImageRejected) as exc:
        process_image(fake)
    assert str(exc.value) == NOT_AN_IMAGE
