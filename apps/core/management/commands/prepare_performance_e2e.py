"""Prepare an isolated synthetic catalog for repeatable performance measurements."""

import random
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import BaseCommand, CommandError, call_command
from django.db import connection

from apps.catalog.models import Product, ProductImage, ProductType
from apps.core.constants import BROWSER_E2E_PRODUCT_TYPE_NAME
from apps.core.images import new_name, thumb_name


TARGET_PRODUCTS = 200
PERFORMANCE_SLUG_PREFIX = "browser-performance-"
IMAGE_VARIANT_COUNT = 12
FIXTURE_IMAGE_SIDE = 400


def _fixture_png(seed: int) -> bytes:
    """Create deterministic, textured synthetic plant imagery for the E2E catalog."""
    rng = random.Random(seed)
    side = FIXTURE_IMAGE_SIDE
    image = Image.new("RGB", (side, side))
    pixels = []

    for y in range(side):
        vertical = y * 18 // side
        for x in range(side):
            horizontal = x * 24 // side
            grain = rng.randrange(-42, 43)
            red = max(0, min(255, 66 + horizontal + grain // 2))
            green = max(0, min(255, 108 + vertical + grain))
            blue = max(0, min(255, 54 + vertical // 2 + grain // 3))
            pixels.append((red, green, blue))

    image.putdata(pixels)
    draw = ImageDraw.Draw(image)
    for _ in range(20):
        x = rng.randrange(-side // 4, side)
        y = rng.randrange(-side // 4, side)
        bend = rng.randrange(-side // 3, side // 3)
        color = (
            rng.randrange(120, 185),
            rng.randrange(135, 205),
            rng.randrange(75, 135),
        )
        draw.arc(
            (x, y, x + side // 2, y + side // 2),
            start=rng.randrange(0, 180),
            end=rng.randrange(180, 360),
            fill=color,
            width=rng.randrange(1, 4),
        )
        draw.line(
            (x, y, x + side // 2, y + bend),
            fill=color,
            width=rng.randrange(1, 3),
        )

    output = BytesIO()
    image.save(output, format="PNG", optimize=True)
    return output.getvalue()


def _copy_processed_variant(source: ProductImage, product: Product) -> None:
    """Copy one processed WebP pair to unique URLs without re-encoding it."""
    storage = source.image.storage
    with source.image.open("rb") as main_file:
        main_bytes = main_file.read()
    with storage.open(source.image.thumb_name, "rb") as thumb_file:
        thumb_bytes = thumb_file.read()

    main_name = None
    thumbnail_name = None
    try:
        main_name = storage.save(
            f"products/{new_name()}",
            ContentFile(main_bytes),
        )
        thumbnail_name = storage.save(
            thumb_name(main_name),
            ContentFile(thumb_bytes),
        )
        ProductImage.objects.create(
            product=product,
            image=main_name,
            order=0,
        )
    except Exception:
        if main_name:
            storage.delete(main_name)
        if thumbnail_name:
            storage.delete(thumbnail_name)
        raise


class Command(BaseCommand):
    help = (
        "Prepare at least 200 synthetic products, each with a processed image, "
        "in the isolated browser-E2E database."
    )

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
        product_type, _ = ProductType.objects.get_or_create(
            name=BROWSER_E2E_PRODUCT_TYPE_NAME
        )

        product_count = Product.objects.count()
        performance_product_count = Product.objects.filter(
            slug__startswith=PERFORMANCE_SLUG_PREFIX
        ).count()
        index = 1

        while (
            product_count < TARGET_PRODUCTS
            or performance_product_count < IMAGE_VARIANT_COUNT
        ):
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
                performance_product_count += 1
            index += 1
            if index > 1000:
                raise CommandError(
                    "Could not prepare the 200-product and 12-image-variant fixture."
                )

        variant_products = list(
            Product.objects.filter(slug__startswith=PERFORMANCE_SLUG_PREFIX)
            .order_by("slug")[:IMAGE_VARIANT_COUNT]
        )
        variant_product_ids = [product.pk for product in variant_products]
        variant_image_product_ids = set(
            ProductImage.objects.filter(product_id__in=variant_product_ids)
            .values_list("product_id", flat=True)
            .distinct()
        )

        for variant_index, product in enumerate(variant_products, start=1):
            if product.pk in variant_image_product_ids:
                continue
            upload = SimpleUploadedFile(
                f"performance-variant-{variant_index:02d}.png",
                _fixture_png(seed=10_000 + variant_index),
                content_type="image/png",
            )
            ProductImage.objects.create(
                product=product,
                image=upload,
                order=0,
            )

        variants_by_product = {}
        for image in (
            ProductImage.objects.filter(product_id__in=variant_product_ids)
            .order_by("product_id", "order", "pk")
        ):
            variants_by_product.setdefault(image.product_id, image)
        source_images = list(variants_by_product.values())
        if len(source_images) != IMAGE_VARIANT_COUNT:
            raise CommandError(
                f"Expected {IMAGE_VARIANT_COUNT} processed image variants; "
                f"found {len(source_images)}."
            )

        imaged_product_ids = set(
            ProductImage.objects.values_list("product_id", flat=True).distinct()
        )
        assigned_index = 0
        for product in Product.objects.order_by("pk").iterator():
            if product.pk in imaged_product_ids:
                continue
            source_image = source_images[assigned_index % len(source_images)]
            _copy_processed_variant(source_image, product)
            imaged_product_ids.add(product.pk)
            assigned_index += 1

        product_count = Product.objects.count()
        imaged_product_count = ProductImage.objects.values("product_id").distinct().count()
        if imaged_product_count != product_count:
            raise CommandError(
                f"Only {imaged_product_count} of {product_count} products have images."
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"Prepared {product_count} synthetic products; every product has an image. "
                f"Processed {len(source_images)} deterministic textured source variants "
                "through the normal WebP pipeline and copied them to unique per-product URLs."
            )
        )
