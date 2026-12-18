"""What the real product notes needed from the model and the page (D52)."""
import datetime
import re

import pytest
from django.core.exceptions import ValidationError

from apps.catalog.models import Product, add_months
from apps.core.templatetags.persian import jalali_date, ltr_numbers

pytestmark = pytest.mark.django_db

EXPIRY_DATE = "تاریخ انقضا"
EXPIRY_YEAR = "سال انقضا"
SHELF_LIFE = "مدت اعتبار"
IMPORTER = "شرکت واردکننده"


def page(client, fields, **overrides):
    product = Product.objects.create(**{**fields, **overrides})
    return client.get(f"/products/{product.slug}/").content.decode()


def test_an_expiry_date_alone_is_accepted(product_fields):
    product = Product(**product_fields, expiry_date=datetime.date(2028, 1, 1))
    product.full_clean()
    product.save()
    assert product.has_dates


def test_the_importer_is_optional(client, product_fields):
    product_fields["importer"] = ""
    Product(**product_fields).full_clean()
    assert IMPORTER not in page(client, product_fields)


@pytest.mark.parametrize("field", ["composition", "dosage"])
def test_line_breaks_are_kept(product_fields, field):
    product = Product.objects.create(**product_fields, **{field: " a\nb \n"})
    product.refresh_from_db()
    assert getattr(product, field) == "a\nb"


@pytest.mark.parametrize(
    "start, months, end",
    [
        ((2026, 1, 31), 1, (2026, 2, 28)),
        ((2026, 11, 15), 2, (2027, 1, 15)),
        ((2024, 2, 29), 24, (2026, 2, 28)),
    ],
)
def test_add_months(start, months, end):
    assert add_months(datetime.date(*start), months) == datetime.date(*end)


def test_shelf_life_text():
    assert Product(shelf_life_months=24).shelf_life_text == "2 سال"
    assert Product(shelf_life_months=18).shelf_life_text == "18 ماه"
    assert Product().shelf_life_text == ""


def test_an_expiry_year_must_match_the_expiry_date(product_fields):
    product = Product(**product_fields, expiry_date=datetime.date(2028, 5, 1), expiry_year=2027)
    with pytest.raises(ValidationError) as exc:
        product.full_clean()
    assert "expiry_year" in exc.value.message_dict


def test_a_jalali_year_is_refused_as_an_expiry_year(product_fields):
    with pytest.raises(ValidationError) as exc:
        Product(**product_fields, expiry_year=1406).full_clean()
    assert "expiry_year" in exc.value.message_dict


def test_the_page_shows_a_bare_expiry_year(client, product_fields):
    html = page(client, product_fields, expiry_year=2028)
    assert EXPIRY_YEAR in html and "۲۰۲۸ میلادی" in html
    assert EXPIRY_DATE not in html


def test_the_page_works_out_the_expiry_date_without_an_explanatory_note(client, product_fields):
    product = Product.objects.create(
        **product_fields,
        production_date=datetime.date(2024, 3, 20),
        shelf_life_months=24,
    )
    html = client.get(f"/products/{product.slug}/").content.decode()
    expected_date = jalali_date(product.computed_expiry_date)

    assert EXPIRY_DATE in html
    assert expected_date in html
    assert "محاسبه‌شده از تاریخ تولید" not in html

    # The calculated date uses the same left-to-right, right-aligned value
    # treatment as the other date rows.
    row = re.search(rf'<dt[^>]*>{re.escape(EXPIRY_DATE)}</dt>\s*(<dd\b.*?</dd>)', html, re.S)
    assert row
    assert "text-end" in row.group(1)
    assert 'dir="ltr"' in row.group(1)


def test_the_page_shows_the_shelf_life_without_a_production_date(client, product_fields):
    html = page(client, product_fields, shelf_life_months=24)
    assert SHELF_LIFE in html and "۲ سال پس از تولید" in html
    assert EXPIRY_DATE not in html


@pytest.mark.parametrize("run", ["0-46-40", "0 - 46 - 40", "2-1.5", "۰-۴۶-۴۰"])
def test_a_number_run_is_kept_left_to_right(run):
    assert ltr_numbers(f"کود {run}") == f'کود <span dir="ltr">{run}</span>'


def test_a_run_never_crosses_a_line_break():
    assert "<span" not in ltr_numbers("N 20\n- 5")


def test_the_filter_escapes_the_text():
    assert "<script>" not in ltr_numbers("<script> 1-2")
