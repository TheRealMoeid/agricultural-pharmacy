"""The gallery migration preserves existing WebP names and thumbnail files (D53)."""

import pytest
from django.core.files.base import ContentFile
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.core.files.storage import default_storage

pytestmark = pytest.mark.django_db(transaction=True)


def test_migration_moves_existing_product_photo_without_reprocessing_it():
    previous_main = "products/legacy-main.webp"
    previous_thumb = "products/legacy-main_thumb.webp"
    default_storage.save(previous_main, ContentFile(b"existing-main-webp"))
    default_storage.save(previous_thumb, ContentFile(b"existing-thumb-webp"))

    target_before = [("catalog", "0005_real_product_data")]
    target_after = [("catalog", "0006_product_image_gallery")]
    executor = MigrationExecutor(connection)

    try:
        executor.migrate(target_before)
        old_apps = executor.loader.project_state(target_before).apps
        ProductType = old_apps.get_model("catalog", "ProductType")
        Product = old_apps.get_model("catalog", "Product")

        product_type = ProductType.objects.create(name="Fungicide", slug="fungicide", name_key="fungicide")
        product = Product.objects.create(
            trade_name="Legacy product",
            generic_name="Ingredient",
            slug="legacy-product",
            product_type=product_type,
            manufacturer="Maker",
            importer="",
            country_of_origin="Origin",
            photo=previous_main,
        )
        product_id = product.pk

        executor = MigrationExecutor(connection)
        executor.migrate(target_after)
        new_apps = executor.loader.project_state(target_after).apps
        ProductImage = new_apps.get_model("catalog", "ProductImage")
        migrated = ProductImage.objects.get(product_id=product_id)

        assert migrated.image == previous_main
        assert migrated.order == 0
        assert default_storage.exists(previous_main)
        assert default_storage.exists(previous_thumb)
    finally:
        # Restore the full schema even if an assertion fails, so later tests
        # always see the branch's latest migration state.
        executor = MigrationExecutor(connection)
        executor.migrate(executor.loader.graph.leaf_nodes())

    assert default_storage.exists(previous_main)
    assert default_storage.exists(previous_thumb)
