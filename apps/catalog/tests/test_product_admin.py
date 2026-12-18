"""Django admin tests for products and their inline image gallery (D53)."""

import pytest
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client
from django.urls import reverse

from apps.catalog.models import Product, ProductImage

from .conftest import make_image_bytes

pytestmark = pytest.mark.django_db


@pytest.fixture
def admin_client():
    user = get_user_model().objects.create_superuser("boss", "boss@example.com", "pw-for-tests-123")
    client = Client()
    client.force_login(user)
    return client


@pytest.fixture
def staff_client():
    user = get_user_model().objects.create_user("helper", password="pw-for-tests-123", is_staff=True)
    client = Client()
    client.force_login(user)
    return client


def url(view, *args):
    return reverse(f"admin:catalog_product_{view}", args=args)


def product_post(product_fields, *, image_uploads=(), total_forms=None):
    data = {key: (value.pk if key == "product_type" else value) for key, value in product_fields.items()}
    data.update(
        usage="",
        composition="",
        dosage="",
        timing="",
        production_date="",
        expiry_date="",
        expiry_year="",
        shelf_life_months="",
        crops=[],
        pests=[],
        is_available="on",
        # The default inline prefix is the Product.images related name.
        **{
            "images-TOTAL_FORMS": str(total_forms if total_forms is not None else max(1, len(image_uploads))),
            "images-INITIAL_FORMS": "0",
            "images-MIN_NUM_FORMS": "0",
            "images-MAX_NUM_FORMS": "7",
        },
    )
    # The browser submits the order and hidden primary-key input for every
    # inline row, even when the extra row is left empty. Keep the helper's POST
    # payload faithful to that behaviour so an empty extra form stays empty.
    form_count = int(data["images-TOTAL_FORMS"])
    for index in range(form_count):
        data[f"images-{index}-id"] = ""
        data[f"images-{index}-order"] = "0"

    for index, image in enumerate(image_uploads):
        data[f"images-{index}-image"] = image
        data[f"images-{index}-order"] = str(index)
    return data


def test_product_admin_changelist_opens(admin_client):
    assert admin_client.get(url("changelist")).status_code == 200


def test_staff_without_product_permission_is_refused(staff_client):
    assert staff_client.get(url("changelist")).status_code == 403


def test_adding_a_product_through_the_admin(admin_client, product_fields):
    response = admin_client.post(url("add"), product_post(product_fields))
    assert response.status_code == 302, response.content.decode() if response.status_code == 200 else ""
    product = Product.objects.get()
    assert product.trade_name == product_fields["trade_name"]
    assert product.images.count() == 0


def test_the_is_available_checkbox_is_honoured(admin_client, product_fields):
    data = product_post(product_fields)
    del data["is_available"]
    response = admin_client.post(url("add"), data)
    assert response.status_code == 302
    assert Product.objects.get().is_available is False


def test_slug_is_shown_read_only_and_only_once_it_exists(admin_client, product_fields):
    add = admin_client.get(url("add")).content.decode()
    assert "field-slug" not in add
    product = Product.objects.create(**product_fields)
    change = admin_client.get(url("change", product.pk)).content.decode()
    assert "field-slug" in change
    assert 'name="slug"' not in change


def test_a_product_type_in_use_cannot_be_deleted_from_its_own_admin(admin_client, product_fields):
    product = Product.objects.create(**product_fields)
    response = admin_client.post(
        reverse("admin:catalog_producttype_delete", args=[product.product_type.pk]), {"post": "yes"}
    )
    assert response.status_code == 200
    product.refresh_from_db()
    assert product.product_type_id is not None


def test_crops_and_pests_can_be_set_from_the_admin(admin_client, product_fields, crop, pest):
    data = product_post(product_fields)
    data.update(crops=[crop.pk], pests=[pest.pk])
    response = admin_client.post(url("add"), data)
    assert response.status_code == 302
    product = Product.objects.get()
    assert list(product.crops.all()) == [crop]
    assert list(product.pests.all()) == [pest]


def test_crops_and_pests_keep_the_dual_list_widget(admin_client, product_fields):
    product = Product.objects.create(**product_fields)
    html = admin_client.get(url("change", product.pk)).content.decode()
    assert html.count('class="selectfilter"') == 2


def test_availability_filter_is_offered_in_the_sidebar(admin_client, product_fields):
    Product.objects.create(**product_fields)
    html = admin_client.get(url("changelist")).content.decode()
    assert "موجود است" in html
    assert "is_available__exact=1" in html


def test_search_box_finds_by_trade_and_generic_name(admin_client, product_fields):
    Product.objects.create(**product_fields)
    other = {**product_fields, "trade_name": "محصول دیگر", "generic_name": "ماده دیگر"}
    Product.objects.create(**other)
    response = admin_client.get(url("changelist"), {"q": product_fields["generic_name"]})
    names = {product.trade_name for product in response.context["cl"].result_list}
    assert names == {product_fields["trade_name"]}


def test_the_product_editor_exposes_stacked_image_uploads_and_previews(admin_client, product_fields):
    product = Product.objects.create(**product_fields)
    html = admin_client.get(url("change", product.pk)).content.decode()
    assert 'name="images-TOTAL_FORMS"' in html
    assert "تصاویر محصول (حداکثر ۶ تصویر)" in html
    assert 'name="images-0-image"' in html
    assert "پیش‌نمایش" in html


def test_multiple_images_can_be_uploaded_from_the_product_editor(admin_client, product_fields):
    uploads = [
        SimpleUploadedFile(f"photo-{index}.png", make_image_bytes(size=(80 + index, 80)), content_type="image/png")
        for index in range(2)
    ]
    response = admin_client.post(url("add"), product_post(product_fields, image_uploads=uploads))
    assert response.status_code == 302, response.content.decode() if response.status_code == 200 else ""

    product = Product.objects.get()
    images = list(product.images.all())
    assert len(images) == 2
    assert [image.order for image in images] == [0, 1]
    assert all(image.image.name.startswith("products/") for image in images)
    assert all(image.image.name.endswith(".webp") for image in images)


def test_the_admin_rejects_more_than_six_images_for_a_product(admin_client, product_fields):
    uploads = [
        SimpleUploadedFile(f"photo-{index}.png", make_image_bytes(), content_type="image/png")
        for index in range(7)
    ]
    response = admin_client.post(
        url("add"), product_post(product_fields, image_uploads=uploads, total_forms=7)
    )
    assert response.status_code == 200
    assert Product.objects.count() == 0
    assert "حداکثر" in response.content.decode()


def test_an_invalid_uploaded_image_is_rejected_without_creating_the_product(admin_client, product_fields):
    bad = SimpleUploadedFile("notes.png", b"not an image", content_type="image/png")
    response = admin_client.post(url("add"), product_post(product_fields, image_uploads=[bad]))
    assert response.status_code == 200
    assert Product.objects.count() == 0
    assert "errorlist" in response.content.decode()


def test_deleting_an_image_from_the_inline_removes_its_stored_files(admin_client, product_fields, media_root, monkeypatch):
    product = Product.objects.create(**product_fields)
    first = ProductImage.objects.create(
        product=product,
        image=SimpleUploadedFile("one.png", make_image_bytes(), content_type="image/png"),
        order=0,
    )
    second = ProductImage.objects.create(
        product=product,
        image=SimpleUploadedFile("two.png", make_image_bytes(), content_type="image/png"),
        order=1,
    )
    first_file = media_root / first.image.name
    second_file = media_root / second.image.name
    second_thumb = media_root / second.image.thumb_name
    monkeypatch.setattr("apps.catalog.models.transaction.on_commit", lambda callback, **kwargs: callback())

    data = product_post(product_fields, total_forms=2)
    data.update(
        {
            "images-INITIAL_FORMS": "2",
            "images-0-id": str(first.pk),
            "images-0-order": "0",
            "images-1-id": str(second.pk),
            "images-1-order": "1",
            "images-1-DELETE": "on",
        }
    )
    response = admin_client.post(url("change", product.pk), data)
    assert response.status_code == 302, response.content.decode() if response.status_code == 200 else ""

    assert list(product.images.values_list("pk", flat=True)) == [first.pk]
    assert first_file.exists()
    assert not second_file.exists()
    assert not second_thumb.exists()


def test_a_staff_member_can_replace_an_image_while_six_are_already_present(
    admin_client, product_fields, media_root, monkeypatch
):
    product = Product.objects.create(**product_fields)
    existing = [
        ProductImage.objects.create(
            product=product,
            image=SimpleUploadedFile(
                f"old-{index}.png", make_image_bytes(), content_type="image/png"
            ),
            order=index,
        )
        for index in range(6)
    ]
    removed_file = media_root / existing[0].image.name
    monkeypatch.setattr("apps.catalog.models.transaction.on_commit", lambda callback, **kwargs: callback())

    replacement = SimpleUploadedFile("replacement.png", make_image_bytes(), content_type="image/png")
    data = product_post(product_fields, total_forms=7)
    data["images-INITIAL_FORMS"] = "6"
    for index, gallery_image in enumerate(existing):
        data[f"images-{index}-id"] = str(gallery_image.pk)
        data[f"images-{index}-order"] = str(index)
    data["images-0-DELETE"] = "on"
    data["images-6-image"] = replacement
    data["images-6-order"] = "0"

    response = admin_client.post(url("change", product.pk), data)
    assert response.status_code == 302, response.content.decode() if response.status_code == 200 else ""

    images = list(product.images.all())
    assert len(images) == 6
    assert images[0].image.name != existing[0].image.name
    assert images[0].order == 0
    assert not removed_file.exists()
