"""Production and expiry given only as a year, or a year and a month (D52)."""
import datetime

import pytest
from django.core.exceptions import ValidationError

from apps.catalog.models import Product

pytestmark = pytest.mark.django_db


def page(client, fields, **overrides):
    product = Product.objects.create(**{**fields, **overrides})
    return client.get(f"/products/{product.slug}/").content.decode()


def errors(fields, **overrides):
    with pytest.raises(ValidationError) as exc:
        Product(**{**fields, **overrides}).full_clean()
    return exc.value.message_dict


def test_a_production_year_alone_is_accepted(product_fields):
    product = Product(**product_fields, production_year=2026)
    product.full_clean()
    assert product.has_dates


def test_the_page_shows_a_production_year(client, product_fields):
    html = page(client, product_fields, production_year=2026)
    assert "سال تولید" in html and "۲۰۲۶ میلادی" in html


def test_the_page_shows_a_production_year_and_month(client, product_fields):
    html = page(client, product_fields, production_year=2026, production_month=5)
    assert "تاریخ تولید" in html and "۲۰۲۶/۰۵ میلادی" in html
    assert "سال تولید" not in html


def test_the_page_shows_an_expiry_year_and_month(client, product_fields):
    html = page(client, product_fields, expiry_year=2028, expiry_month=11)
    assert "تاریخ انقضا" in html and "۲۰۲۸/۱۱ میلادی" in html
    assert "سال انقضا" not in html


def test_a_full_date_wins_over_the_year(client, product_fields):
    html = page(
        client, product_fields, production_date=datetime.date(2026, 3, 21), production_year=2026
    )
    assert html.count("تاریخ تولید") == 1
    assert "میلادی" not in html


def test_the_partial_texts():
    assert Product(production_year=2026, production_month=5).production_partial_text == "2026/05"
    assert Product(expiry_year=2028).expiry_partial_text == "2028"
    assert Product().expiry_partial_text == ""


@pytest.mark.parametrize("prefix", ["production", "expiry"])
def test_a_month_needs_a_year(product_fields, prefix):
    assert f"{prefix}_month" in errors(product_fields, **{f"{prefix}_month": 5})


@pytest.mark.parametrize("bad", [0, 13])
def test_a_month_must_be_between_1_and_12(product_fields, bad):
    assert "production_month" in errors(product_fields, production_year=2026, production_month=bad)


def test_a_jalali_year_is_refused_as_a_production_year(product_fields):
    assert "production_year" in errors(product_fields, production_year=1404)


def test_the_year_must_match_the_full_date(product_fields):
    day = datetime.date(2026, 3, 21)
    assert "production_year" in errors(product_fields, production_date=day, production_year=2025)
    assert "production_month" in errors(
        product_fields, production_date=day, production_year=2026, production_month=4
    )


def test_expiry_cannot_be_before_production(product_fields):
    assert "expiry_year" in errors(product_fields, production_year=2027, expiry_year=2026)


def test_the_same_year_with_unknown_months_is_fine(product_fields):
    Product(**product_fields, production_year=2026, expiry_year=2026).full_clean()


def test_the_same_year_with_the_expiry_month_first_is_refused(product_fields):
    assert "expiry_year" in errors(
        product_fields,
        production_year=2026, production_month=5,
        expiry_year=2026, expiry_month=3,
    )


def test_an_expiry_year_before_a_full_production_date_is_refused(product_fields):
    assert "expiry_year" in errors(
        product_fields, production_date=datetime.date(2026, 3, 21), expiry_year=2025
    )
