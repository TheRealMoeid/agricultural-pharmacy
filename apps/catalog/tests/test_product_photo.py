"""ProductImage: upload processing, storage lifecycle and gallery constraints (D53)."""
import io

import pytest
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import transaction
from PIL import Image, ImageFilter

from apps.catalog.models import Product, ProductImage
from apps.core.images import ImageRejected

from .conftest import make_image_bytes

pytestmark = pytest.mark.django_db


def upload(size=(2400, 1200), fmt="JPEG", name="IMG_2231.jpg"):
    return SimpleUploadedFile(name, make_image_bytes(fmt=fmt, size=size))


def make_image(product, **kwargs):
    return ProductImage.objects.create(product=product, image=upload(), **kwargs)


def stored_image(gallery_image) -> Image.Image:
    with gallery_image.image.open("rb") as f:
        image = Image.open(io.BytesIO(f.read()))
        image.load()
    return image


def test_the_product_image_field_uses_the_existing_compression_budgets():
    field = ProductImage._meta.get_field("image")
    assert field.max_side == 800
    assert field.quality == 80
    assert field.max_bytes == 50_000
    assert field.thumb_side == 320
    assert field.thumb_max_bytes == 12_000


def test_the_field_passes_its_own_settings_to_the_conversion(product_fields, monkeypatch):
    field = ProductImage._meta.get_field("image")
    monkeypatch.setattr(field, "max_side", 100)
    product = Product.objects.create(**product_fields)
    gallery_image = ProductImage.objects.create(product=product, image=upload())
    assert stored_image(gallery_image).size == (100, 50)


def test_a_saved_gallery_image_is_a_shrunken_webp_with_a_random_name(product_fields, media_root):
    product = Product.objects.create(**product_fields)
    gallery_image = make_image(product)
    gallery_image.refresh_from_db()

    assert gallery_image.image.name.startswith("products/")
    assert gallery_image.image.name.endswith(".webp")
    assert "IMG_2231" not in gallery_image.image.name
    assert stored_image(gallery_image).format == "WEBP"
    assert stored_image(gallery_image).size == (800, 400)

    main_name = gallery_image.image.name.split("/")[1]
    stored = sorted(path.name for path in (media_root / "products").iterdir())
    assert stored == sorted([main_name, main_name.replace(".webp", "_thumb.webp")])


def test_a_small_thumbnail_is_stored_next_to_the_main_image(product_fields, media_root):
    product = Product.objects.create(**product_fields)
    gallery_image = make_image(product)
    thumb_path = media_root / gallery_image.image.thumb_name
    thumb = Image.open(thumb_path)

    assert thumb.format == "WEBP"
    assert thumb.size == (320, 160)
    assert thumb_path.stat().st_size < (media_root / gallery_image.image.name).stat().st_size
    assert gallery_image.image.thumb_url.endswith("_thumb.webp")
    assert gallery_image.image.thumb_url != gallery_image.image.url


def test_a_field_without_thumbnails_stores_only_the_main_image(product_fields, media_root, monkeypatch):
    monkeypatch.setattr(ProductImage._meta.get_field("image"), "thumb_side", None)
    product = Product.objects.create(**product_fields)
    gallery_image = make_image(product)

    assert len(list((media_root / "products").iterdir())) == 1
    assert gallery_image.image.thumb_url == gallery_image.image.url


def test_a_product_without_gallery_images_has_no_primary_image(product_fields):
    product = Product.objects.create(**product_fields)
    assert product.primary_image is None
    assert product.photo is None  # compatibility alias for the primary image


def test_the_first_ordered_image_is_the_primary_image(product_fields):
    product = Product.objects.create(**product_fields)
    later = make_image(product, order=2)
    first = make_image(product, order=0)

    assert product.primary_image.pk == first.pk
    assert product.photo.name == first.image.name
    assert list(product.images.values_list("pk", flat=True)) == [first.pk, later.pk]


def test_the_six_image_limit_is_enforced_for_model_writes(product_fields):
    product = Product.objects.create(**product_fields)
    for order in range(ProductImage.MAX_IMAGES_PER_PRODUCT):
        make_image(product, order=order)

    with pytest.raises(ValidationError, match="حداکثر"):
        make_image(product, order=6)
    assert product.images.count() == 6


def test_a_busy_photo_is_held_to_the_size_budgets(product_fields, media_root):
    product = Product.objects.create(**product_fields)
    busy = Image.effect_noise((900, 700), 60).convert("RGB").filter(ImageFilter.GaussianBlur(1))
    buffer = io.BytesIO()
    busy.save(buffer, format="PNG")
    gallery_image = ProductImage.objects.create(
        product=product,
        image=SimpleUploadedFile("busy.png", buffer.getvalue()),
    )

    assert (media_root / gallery_image.image.name).stat().st_size <= 50_000
    assert (media_root / gallery_image.image.thumb_name).stat().st_size <= 12_000


def test_if_the_thumbnail_cannot_be_stored_the_main_file_is_removed(product_fields, media_root, monkeypatch):
    product = Product.objects.create(**product_fields)
    storage = ProductImage._meta.get_field("image").storage
    real_save = storage.save

    def flaky(name, content, *args, **kwargs):
        if name.endswith("_thumb.webp"):
            raise OSError("disk full")
        return real_save(name, content, *args, **kwargs)

    monkeypatch.setattr(storage, "save", flaky)
    with pytest.raises(OSError), transaction.atomic():
        ProductImage.objects.create(product=product, image=upload())

    assert product.images.count() == 0
    assert list((media_root / "products").iterdir()) == []


def test_saving_again_does_not_process_the_same_image_twice(product_fields):
    product = Product.objects.create(**product_fields)
    gallery_image = make_image(product)
    first_name = gallery_image.image.name
    gallery_image.order = 1
    gallery_image.save()
    gallery_image.refresh_from_db()
    assert gallery_image.image.name == first_name


def test_replacing_an_image_stores_a_new_file_and_removes_the_old_pair(product_fields, media_root, monkeypatch):
    product = Product.objects.create(**product_fields)
    gallery_image = ProductImage.objects.create(product=product, image=upload(size=(2000, 1000)))
    old_name = gallery_image.image.name
    old_thumb = gallery_image.image.thumb_name
    monkeypatch.setattr("apps.catalog.models.transaction.on_commit", lambda callback, **kwargs: callback())

    gallery_image.image = upload(size=(600, 900))
    gallery_image.save()
    gallery_image.refresh_from_db()

    assert gallery_image.image.name != old_name
    assert stored_image(gallery_image).size in ((533, 800), (534, 800))
    assert not (media_root / old_name).exists()
    assert not (media_root / old_thumb).exists()


def test_deleting_a_gallery_row_removes_its_main_and_thumbnail_files(product_fields, media_root, monkeypatch):
    product = Product.objects.create(**product_fields)
    gallery_image = make_image(product)
    main = media_root / gallery_image.image.name
    thumb = media_root / gallery_image.image.thumb_name
    assert main.exists() and thumb.exists()
    monkeypatch.setattr("apps.catalog.models.transaction.on_commit", lambda callback, **kwargs: callback())

    gallery_image.delete()

    assert not main.exists()
    assert not thumb.exists()


def test_a_product_without_gallery_images_is_valid(product_fields):
    product = Product.objects.create(**product_fields)
    product.save()
    assert product.images.count() == 0


def test_validation_refuses_a_non_image_with_a_message(product_fields):
    product = Product.objects.create(**product_fields)
    gallery_image = ProductImage(
        product=product,
        image=SimpleUploadedFile("a.jpg", b"not an image"),
    )
    with pytest.raises(ValidationError) as exc:
        gallery_image.full_clean()
    assert "تصویر معتبری نیست" in exc.value.message_dict["image"][0]


def test_validation_refuses_a_gif(product_fields):
    product = Product.objects.create(**product_fields)
    gif = SimpleUploadedFile("a.gif", make_image_bytes(fmt="GIF"))
    with pytest.raises(ValidationError) as exc:
        ProductImage(product=product, image=gif).full_clean()
    assert "image" in exc.value.message_dict


def test_validation_passes_for_a_good_image_and_still_lets_it_be_saved(product_fields):
    product = Product.objects.create(**product_fields)
    gallery_image = ProductImage(product=product, image=upload())
    gallery_image.full_clean()
    gallery_image.save()
    assert stored_image(gallery_image).format == "WEBP"


def test_validation_does_not_reopen_a_file_that_is_already_stored(product_fields, media_root):
    product = Product.objects.create(**product_fields)
    gallery_image = make_image(product)
    for path in (media_root / "products").iterdir():
        path.write_bytes(b"damaged afterwards")
    gallery_image.full_clean()  # would fail if it tried to read the stored image again


def test_a_bad_image_that_skips_validation_is_still_not_stored(product_fields, media_root):
    product = Product.objects.create(**product_fields)
    with pytest.raises(ImageRejected), transaction.atomic():
        ProductImage.objects.create(
            product=product,
            image=SimpleUploadedFile("a.jpg", b"nope"),
        )
    assert product.images.count() == 0
    assert not (media_root / "products").exists()


def test_the_field_does_not_freeze_its_validator_into_migrations():
    _name, _path, _args, kwargs = ProductImage._meta.get_field("image").deconstruct()
    assert "validators" not in kwargs
    assert kwargs["max_side"] == 800
    assert kwargs["quality"] == 80
    assert kwargs["max_bytes"] == 50_000
    assert kwargs["thumb_side"] == 320
    assert kwargs["thumb_max_bytes"] == 12_000
