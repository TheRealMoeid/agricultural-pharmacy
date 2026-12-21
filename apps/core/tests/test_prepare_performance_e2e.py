"""Safety and idempotency tests for the isolated performance fixture command."""

from types import SimpleNamespace

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import override_settings

from apps.catalog.models import Product, ProductImage
from apps.core.constants import BROWSER_E2E_PRODUCT_TYPE_NAME
from apps.core.management.commands import prepare_browser_e2e
from apps.core.management.commands import prepare_performance_e2e


def _configure_e2e_environment(settings, monkeypatch, tmp_path):
    settings.DEBUG = True
    settings.BROWSER_E2E = True
    settings.BASE_DIR = tmp_path
    settings.MEDIA_ROOT = tmp_path / ".e2e-media"
    settings.TELEGRAM_BOT_TOKEN = ""
    settings.TELEGRAM_CHAT_ID = ""

    isolated_connection = SimpleNamespace(
        settings_dict={"NAME": "pharmacy_e2e"}
    )
    monkeypatch.setattr(prepare_performance_e2e, "connection", isolated_connection)
    monkeypatch.setattr(prepare_browser_e2e, "connection", isolated_connection)


def test_fixture_command_refuses_non_e2e_settings(settings):
    settings.DEBUG = True
    settings.BROWSER_E2E = False

    with pytest.raises(CommandError, match="only with config.settings.e2e"):
        call_command("prepare_performance_e2e")


def test_fixture_command_refuses_debug_disabled_even_if_e2e_flag_is_set(settings):
    settings.DEBUG = False
    settings.BROWSER_E2E = True

    with pytest.raises(CommandError, match="only with config.settings.e2e"):
        call_command("prepare_performance_e2e")


def test_fixture_command_refuses_database_without_e2e_suffix(
    settings, monkeypatch, tmp_path
):
    _configure_e2e_environment(settings, monkeypatch, tmp_path)
    monkeypatch.setattr(
        prepare_performance_e2e,
        "connection",
        SimpleNamespace(settings_dict={"NAME": "pharmacy_test"}),
    )

    with pytest.raises(CommandError, match="end with '_e2e'"):
        call_command("prepare_performance_e2e")


def test_fixture_command_refuses_media_root_outside_e2e_directory(
    settings, monkeypatch, tmp_path
):
    _configure_e2e_environment(settings, monkeypatch, tmp_path)
    settings.MEDIA_ROOT = tmp_path / "ordinary-media"

    with pytest.raises(CommandError, match="outside .e2e-media"):
        call_command("prepare_performance_e2e")


@pytest.mark.parametrize(
    ("setting_name", "credential"),
    [
        ("TELEGRAM_BOT_TOKEN", "test-token"),
        ("TELEGRAM_CHAT_ID", "test-chat"),
    ],
)
def test_fixture_command_refuses_telegram_credentials(
    settings, monkeypatch, tmp_path, setting_name, credential
):
    _configure_e2e_environment(settings, monkeypatch, tmp_path)
    setattr(settings, setting_name, credential)

    with pytest.raises(CommandError, match="Telegram notifications must remain disabled"):
        call_command("prepare_performance_e2e")


def test_fixture_png_is_deterministic_for_a_given_seed():
    first = prepare_performance_e2e._fixture_png(seed=1234)
    second = prepare_performance_e2e._fixture_png(seed=1234)
    different = prepare_performance_e2e._fixture_png(seed=1235)

    assert first == second
    assert first != different


@pytest.mark.django_db
def test_performance_fixture_creates_200_imaged_products_and_is_idempotent(
    settings, monkeypatch, tmp_path
):
    _configure_e2e_environment(settings, monkeypatch, tmp_path)

    with override_settings(
        BASE_DIR=tmp_path,
        MEDIA_ROOT=tmp_path / ".e2e-media",
    ):
        call_command("prepare_performance_e2e", verbosity=0)

    first_product_count = Product.objects.count()
    first_image_count = ProductImage.objects.count()
    first_imaged_product_count = (
        ProductImage.objects.values("product_id").distinct().count()
    )

    assert first_product_count >= 200
    assert first_imaged_product_count == first_product_count
    first_image_names = list(ProductImage.objects.values_list("image", flat=True))
    assert len(set(first_image_names)) == first_image_count
    assert ProductImage.objects.filter(
        product__product_type__name=BROWSER_E2E_PRODUCT_TYPE_NAME
    ).exists()

    with override_settings(
        BASE_DIR=tmp_path,
        MEDIA_ROOT=tmp_path / ".e2e-media",
    ):
        call_command("prepare_performance_e2e", verbosity=0)

    assert Product.objects.count() == first_product_count
    assert ProductImage.objects.count() == first_image_count
    assert (
        ProductImage.objects.values("product_id").distinct().count()
        == first_product_count
    )
