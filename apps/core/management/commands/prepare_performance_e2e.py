"""Prepare an isolated, synthetic 200-product dataset for performance measurements."""

from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw

from django.conf import settings
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import BaseCommand, CommandError, call_command
from django.db import connection

from apps.catalog.models import Product, ProductImage, ProductType


TARGET_PRODUCTS = 200
PERFORMANCE_SLUG_PREFIX = "browser-performance-"
IMAGE_FIXTURE_COUNT = 12


def _fixture_png(index: int) -> bytes:
    """Generate a deterministic, clearly artificial product image."""
    image = Image.new("RGB", (320, 320), (232 + index % 20, 240, 235))
    draw = ImageDraw.Draw(image)
    offset = (index * 13) % 70
    draw.rounded_rectangle(
        (35 + offset, 35, 285, 285 - offset // 2),
        radius=28,
        outline=(24, 105 + index % 80, 72),
        width=16,
    )
    draw.ellipse((95, 95 + offset // 2, 225, 225), fill=(35, 115, 82))
    draw.line((55, 260, 265, 55 + offset // 2), fill="white", width=10)
    output = BytesIO()
    image.save(output, format="PNG", optimize=True)
    return output.getvalue()


class Command(BaseCommand):
    help = "Prepare fake browser fixtures and at least 200 products in the isolated E2E database."

    def handle(self, *args, **options):
        expected_media = (settings.BASE_DIR / ".e2e-media").resolve()
        actual_media = Path(settings.MEDIA_ROOT).resolve()
        database_name = str(connection.settings_dict["NAME"])

        if not settings.DEBUG or not getattr(settings, "BROWSER_E2E", False):
            raise CommandError("Use this command only with config.settings.e2e.")
        if not database_name.endswith("_e2e"):
            raise CommandError("Refusing to seed a database whose name does not end with '_e2e'.")
        if actual_media != expected_media:
            raise CommandError("Refusing to write performance fixtures outside .e2e-media/.")
        if settings.TELEGRAM_BOT_TOKEN or settings.TELEGRAM_CHAT_ID:
            raise CommandError("Telegram notifications must remain disabled in browser E2E.")

        call_command("prepare_browser_e2e", verbosity=0)
        product_type = ProductType.objects.get(name="[E2E] Browser test type")
        product_count = Product.objects.count()
        index = 1

        while product_count < TARGET_PRODUCTS:
            slug = f"{PERFORMANCE_SLUG_PREFIX}{index:03d}"
            _, created = Product.objects.update_or_create(
                slug=slug,
                defaults={
                    "trade_name": f"Browser Performance Product {index:03d}",
                    "generic_name": f"Performance test compound {index:03d}",
                    "product_type": product_type,
                    "manufacturer": "Synthetic performance fixture",
                    "importer": "",
                    "country_of_origin": "Test data",
                    "usage": "Synthetic performance-audit fixture only; not a real product.",
                    "dosage": "",
                    "timing": "",
                    "is_available": index % 5 != 0,
                },
            )
            if created:
                product_count += 1
            index += 1
            if index > 1000:
                raise CommandError("Could not reach the 200-product performance fixture target.")

        image_products = Product.objects.filter(
            slug__startswith=PERFORMANCE_SLUG_PREFIX
        ).order_by("slug")[:IMAGE_FIXTURE_COUNT]
        for image_index, product in enumerate(image_products, start=1):
            if product.images.exists():
                continue
            upload = SimpleUploadedFile(
                f"performance-fixture-{image_index:02d}.png",
                _fixture_png(image_index),
                content_type="image/png",
            )
            ProductImage.objects.create(product=product, image=upload, order=0)

        self.stdout.write(
            self.style.SUCCESS(
                f"Prepared {product_count} synthetic products (target: {TARGET_PRODUCTS}), "
                f"{IMAGE_FIXTURE_COUNT} image-bearing performance fixtures, and browser fixtures."
            )
        )
