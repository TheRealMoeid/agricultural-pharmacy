"""Create deterministic, fake records for the isolated Playwright environment."""
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import BaseCommand, CommandError, call_command
from django.db import connection

from apps.catalog.models import Product, ProductImage, ProductType
from apps.core.constants import BROWSER_E2E_PRODUCT_TYPE_NAME


GALLERY_SLUG = "browser-e2e-gallery"
STOCK_SLUG = "browser-e2e-stock"
STAFF_USERNAME = "browser-staff"
STAFF_PASSWORD = "browser-e2e-only-password"


def _png_bytes(background, accent) -> bytes:
    """Return a small, distinct image without relying on committed binary assets."""
    image = Image.new("RGB", (320, 320), background)
    draw = ImageDraw.Draw(image)
    draw.rectangle((38, 38, 282, 282), outline=accent, width=18)
    draw.ellipse((94, 94, 226, 226), fill=accent)
    draw.line((70, 250, 250, 70), fill="white", width=12)
    output = BytesIO()
    image.save(output, format="PNG", optimize=True)
    return output.getvalue()


class Command(BaseCommand):
    help = "Prepare fake catalog records and a staff login in the isolated browser-E2E database."

    def handle(self, *args, **options):
        expected_media = (settings.BASE_DIR / ".e2e-media").resolve()
        actual_media = Path(settings.MEDIA_ROOT).resolve()
        database_name = str(connection.settings_dict["NAME"])

        if not settings.DEBUG or not getattr(settings, "BROWSER_E2E", False):
            raise CommandError("Use this command only with config.settings.e2e.")
        if not database_name.endswith("_e2e"):
            raise CommandError("Refusing to seed a database whose name does not end with '_e2e'.")
        if actual_media != expected_media:
            raise CommandError("Refusing to write browser-test images outside .e2e-media/.")
        if settings.TELEGRAM_BOT_TOKEN or settings.TELEGRAM_CHAT_ID:
            raise CommandError("Telegram notifications must remain disabled in browser E2E.")

        call_command("seed_sample_data", verbosity=0)

        product_type, _ = ProductType.objects.get_or_create(name=BROWSER_E2E_PRODUCT_TYPE_NAME)
        gallery, _ = Product.objects.update_or_create(
            slug=GALLERY_SLUG,
            defaults={
                "trade_name": "Browser E2E Gallery Product",
                "generic_name": "Browser-test compound",
                "product_type": product_type,
                "manufacturer": "E2E-only fixture",
                "importer": "",
                "country_of_origin": "E2E",
                "usage": "Fake data for browser tests only.",
                "is_available": True,
            },
        )

        for old_image in gallery.images.all():
            old_image.delete()

        palette = [
            ("#e6f4ef", "#167d62"),
            ("#fff1df", "#b65f20"),
        ]
        for order, (background, accent) in enumerate(palette):
            upload = SimpleUploadedFile(
                f"browser-e2e-gallery-{order + 1}.png",
                _png_bytes(background, accent),
                content_type="image/png",
            )
            ProductImage.objects.create(product=gallery, image=upload, order=order)

        Product.objects.update_or_create(
            slug=STOCK_SLUG,
            defaults={
                "trade_name": "Browser E2E Stock Product",
                "generic_name": "Browser-test stock item",
                "product_type": product_type,
                "manufacturer": "E2E-only fixture",
                "importer": "",
                "country_of_origin": "E2E",
                "is_available": True,
            },
        )

        user_model = get_user_model()
        staff, _ = user_model.objects.get_or_create(username=STAFF_USERNAME)
        staff.is_active = True
        staff.is_staff = True
        staff.is_superuser = False
        staff.set_password(STAFF_PASSWORD)
        staff.save(update_fields=["is_active", "is_staff", "is_superuser", "password"])
        permission = Permission.objects.get(
            content_type__app_label="catalog",
            codename="change_product",
        )
        staff.user_permissions.set([permission])

        self.stdout.write(
            self.style.SUCCESS(
                "Prepared fake E2E catalog data, a two-image gallery, and the browser-staff account."
            )
        )
