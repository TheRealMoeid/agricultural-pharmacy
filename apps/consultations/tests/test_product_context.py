"""A question started from a product page keeps that product through the workflow."""
import pytest
from django.contrib.auth import get_user_model
from django.test import Client
from django.urls import reverse

from apps.catalog.models import Product, ProductType
from apps.consultations.models import ConsultationRequest
from apps.consultations.notifications import format_message

pytestmark = pytest.mark.django_db


def make_product(name="Amino LIV"):
    product_type, _ = ProductType.objects.get_or_create(name="کود تقویتی")
    return Product.objects.create(
        trade_name=name,
        generic_name="ترکیبات آمینواسیدی",
        product_type=product_type,
        manufacturer="شرکت تولیدکننده",
        country_of_origin="اسپانیا",
    )


def question_data(**overrides):
    return {
        "name": "علی رضایی",
        "phone": "09121234567",
        "message": "برای گندم چه زمانی استفاده شود؟",
        **overrides,
    }


def test_product_detail_passes_the_database_id_to_the_question_form(client):
    product = make_product()
    html = client.get(reverse("catalog:product_detail", args=[product.slug])).content.decode()

    assert f'href="/consultation/?kind=question&amp;product={product.pk}"' in html


def test_question_form_displays_the_resolved_product_and_preserves_it_on_submit(client):
    product = make_product()
    html = client.get("/consultation/", {"kind": "question", "product": product.pk}).content.decode()

    assert "Amino LIV" in html
    assert "این محصول همراه درخواست شما برای کارشناس ثبت می‌شود" in html
    assert f'action="/consultation/?kind=question&amp;product={product.pk}"' in html


def test_a_valid_product_question_is_saved_and_redirects_with_its_product_id(client):
    product = make_product()
    response = client.post(
        f"/consultation/?kind=question&product={product.pk}",
        question_data(),
    )

    assert response.status_code == 302
    assert response.url == f"/consultation/thank-you/?product={product.pk}"
    saved = ConsultationRequest.objects.get()
    assert saved.product == product


def test_the_thank_you_page_confirms_the_product_the_question_was_about(client):
    product = make_product()
    html = client.get("/consultation/thank-you/", {"product": product.pk}).content.decode()

    assert "درخواست شما دریافت شد" in html
    assert "پرسش شما درباره محصول زیر ثبت شد" in html
    assert "Amino LIV" in html


def test_a_posted_product_id_cannot_replace_the_product_from_the_url(client):
    selected = make_product("Amino LIV")
    forged = make_product("Other Product")

    client.post(
        f"/consultation/?kind=question&product={selected.pk}",
        question_data(product=str(forged.pk)),
    )

    saved = ConsultationRequest.objects.get()
    assert saved.product == selected


def test_farm_visit_never_inherits_a_product_even_if_the_url_contains_one(client):
    product = make_product()
    html = client.get(
        "/consultation/",
        {"kind": "farm_visit", "product": product.pk},
    ).content.decode()
    assert "محصول انتخاب‌شده برای پرسش" not in html

    response = client.post(
        f"/consultation/?kind=farm_visit&product={product.pk}",
        {
            "name": "علی رضایی",
            "phone": "09121234567",
            "village_or_address": "آق‌آباد",
        },
    )
    assert response.status_code == 302
    assert ConsultationRequest.objects.get().product is None


def test_a_missing_product_id_is_explained_without_blocking_a_general_question(client):
    html = client.get("/consultation/", {"kind": "question", "product": "999999"}).content.decode()
    assert "محصول انتخاب‌شده پیدا نشد" in html
    assert 'name="message"' in html


def test_the_telegram_message_includes_the_product_name_and_database_id():
    product = make_product()
    request = ConsultationRequest.objects.create(
        kind=ConsultationRequest.Kind.QUESTION,
        name="علی رضایی",
        phone="09121234567",
        message="پرسش درباره مصرف",
        product=product,
    )

    message = format_message(request)
    assert f"محصول: Amino LIV (شناسه: {product.pk})" in message


def test_the_admin_change_page_shows_the_product_as_read_only():
    product = make_product()
    request = ConsultationRequest.objects.create(
        kind=ConsultationRequest.Kind.QUESTION,
        name="علی رضایی",
        phone="09121234567",
        message="پرسش درباره مصرف",
        product=product,
    )
    admin = get_user_model().objects.create_superuser("boss", "boss@example.com", "test-password-123")
    client = Client()
    client.force_login(admin)

    html = client.get(reverse("admin:consultations_consultationrequest_change", args=[request.pk])).content.decode()
    assert "Amino LIV" in html
    assert 'name="product"' not in html
