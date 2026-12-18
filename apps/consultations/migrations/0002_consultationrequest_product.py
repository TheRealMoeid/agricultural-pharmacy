# Generated for the product-aware consultation flow.
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("catalog", "0005_real_product_data"),
        ("consultations", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="consultationrequest",
            name="product",
            field=models.ForeignKey(
                blank=True,
                help_text="برای پرسشی که از صفحه یک محصول آغاز شده، به‌صورت خودکار ثبت می‌شود.",
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="consultation_requests",
                to="catalog.product",
                verbose_name="محصول مرتبط",
            ),
        ),
    ]
