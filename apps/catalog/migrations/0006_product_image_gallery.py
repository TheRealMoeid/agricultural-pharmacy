"""Move the single product photo into an ordered ProductImage gallery.

The migration copies the stored file name; it does not open, rename or
re-encode the existing WebP file or its thumbnail.
"""

import apps.catalog.models
import apps.core.fields
from django.db import migrations, models
import django.db.models.deletion


def move_existing_photos(apps, schema_editor):
    Product = apps.get_model("catalog", "Product")
    ProductImage = apps.get_model("catalog", "ProductImage")
    database = schema_editor.connection.alias

    for product in Product.objects.using(database).exclude(photo="").iterator():
        ProductImage.objects.using(database).create(
            product_id=product.pk,
            image=product.photo,
            order=0,
        )


def restore_primary_photos(apps, schema_editor):
    """Restore the first ordered gallery image to the legacy single-photo field.

    A rollback to a single-image schema cannot represent every gallery row;
    it restores only the first image. The media files themselves are left in
    storage, so this reverse operation does not delete uploaded files.
    """
    Product = apps.get_model("catalog", "Product")
    ProductImage = apps.get_model("catalog", "ProductImage")
    database = schema_editor.connection.alias

    primary_names = {}
    image_rows = ProductImage.objects.using(database).order_by("order", "pk").values_list(
        "product_id", "image"
    )
    for product_id, image_name in image_rows.iterator():
        primary_names.setdefault(product_id, image_name)

    for product in Product.objects.using(database).only("pk").iterator():
        Product.objects.using(database).filter(pk=product.pk).update(
            photo=primary_names.get(product.pk, "")
        )


class Migration(migrations.Migration):
    dependencies = [
        ("catalog", "0005_real_product_data"),
    ]

    operations = [
        migrations.CreateModel(
            name="ProductImage",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "image",
                    apps.core.fields.WebPImageField(
                        max_bytes=50000,
                        max_side=800,
                        quality=80,
                        thumb_max_bytes=12000,
                        thumb_side=320,
                        upload_to=apps.catalog.models.product_photo_path,
                        verbose_name="تصویر",
                        help_text="تصویر jpg، png یا webp تا ۱۰ مگابایت. تصویر به WebP کم‌حجم تبدیل می‌شود.",
                    ),
                ),
                ("order", models.PositiveSmallIntegerField(default=0, help_text="عدد کمتر زودتر نمایش داده می‌شود؛ تصویر با کمترین عدد، تصویر اصلی است.", verbose_name="ترتیب نمایش")),
                (
                    "product",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="images",
                        to="catalog.product",
                        verbose_name="محصول",
                    ),
                ),
            ],
            options={
                "verbose_name": "تصویر محصول",
                "verbose_name_plural": "تصاویر محصول",
                "ordering": ["order", "pk"],
            },
        ),
        migrations.RunPython(move_existing_photos, restore_primary_photos),
        migrations.RemoveField(
            model_name="product",
            name="photo",
        ),
    ]
