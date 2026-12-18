from django.contrib import admin
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q
from django.forms.models import BaseInlineFormSet
from django.utils.html import format_html

from apps.core.forms import JalaliDateField
from apps.core.text import normalize_for_search, normalize_text

from .models import Crop, Pest, Product, ProductImage, ProductType


class ReferenceAdmin(admin.ModelAdmin):
    # Only here so Django shows the search box; the lookup itself is below.
    search_fields = ("name",)
    readonly_fields = ("slug",)

    def get_fields(self, request, obj=None):
        fields = super().get_fields(request, obj)
        # A new row has no slug yet, so there is nothing to show.
        return fields if obj else [f for f in fields if f != "slug"]

    def get_search_results(self, request, queryset, search_term):
        """Search the way customers will: typing style and ZWNJ do not matter.

        Every word has to match. A word is compared with the stored name key,
        and with the alternate names where the model has them.
        """
        for word in search_term.split():
            key = normalize_for_search(word)
            if not key:
                continue
            match = Q(name_key__contains=key)
            if hasattr(self.model, "alternate_names"):
                match |= Q(alternate_names__icontains=normalize_text(word))
            queryset = queryset.filter(match)
        return queryset, False


@admin.register(ProductType)
class ProductTypeAdmin(ReferenceAdmin):
    fields = ("name", "slug", "order")
    list_display = ("name", "order")
    list_editable = ("order",)


class SearchTagAdmin(ReferenceAdmin):
    fields = ("name", "slug", "alternate_names")
    list_display = ("name", "alternates")

    @admin.display(description="نام‌های دیگر")
    def alternates(self, obj):
        return "، ".join(obj.alternate_name_list)


@admin.register(Crop)
class CropAdmin(SearchTagAdmin):
    pass


@admin.register(Pest)
class PestAdmin(SearchTagAdmin):
    pass


class ProductImageInlineFormSet(BaseInlineFormSet):
    """Validate the actual number of kept images, not just form rows."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.error_messages["too_many_forms"] = "حداکثر %(num)d ردیف قابل ثبت است."

    def clean(self):
        super().clean()
        if any(self.errors):
            return

        active_images = 0
        for form in self.forms:
            data = getattr(form, "cleaned_data", None)
            if not data or data.get("DELETE"):
                continue
            if data.get("image"):
                active_images += 1

        if active_images > ProductImage.MAX_IMAGES_PER_PRODUCT:
            raise ValidationError(
                f"هر محصول حداکثر می‌تواند {ProductImage.MAX_IMAGES_PER_PRODUCT} تصویر داشته باشد."
            )


class ProductImageInline(admin.StackedInline):
    model = ProductImage
    formset = ProductImageInlineFormSet
    fields = ("image", "order", "image_preview")
    readonly_fields = ("image_preview",)
    extra = 1
    # One extra form stays available when six images already exist, so staff
    # can delete an old image and upload its replacement in the same save.
    max_num = ProductImage.MAX_IMAGES_PER_PRODUCT + 1
    validate_max = True
    ordering = ("order", "pk")
    verbose_name = "تصویر"
    verbose_name_plural = "تصاویر محصول (حداکثر ۶ تصویر)"

    @admin.display(description="پیش‌نمایش")
    def image_preview(self, obj):
        if not obj or not obj.pk or not obj.image:
            return "—"
        return format_html(
            '<img src="{}" alt="" style="max-width:180px;max-height:180px;object-fit:contain">',
            obj.image.thumb_url,
        )


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    # Plain icontains for now: Moeid and Habibollah both read and write
    # Persian correctly, so this box does not need the same typing-style
    # tolerance as the public search (built with search.py in phase 2).
    search_fields = ("trade_name", "generic_name", "manufacturer", "importer")
    list_display = ("trade_name", "generic_name", "product_type", "is_available")
    list_filter = ("product_type", "is_available")
    list_editable = ("is_available",)
    autocomplete_fields = ("product_type",)
    filter_horizontal = ("crops", "pests")
    readonly_fields = ("slug",)
    inlines = (ProductImageInline,)
    # Production and expiry dates are typed and shown in Jalali (D23); the
    # field itself still stores a plain Gregorian date, as the model defines it.
    formfield_overrides = {models.DateField: {"form_class": JalaliDateField}}

    fieldsets = (
        (None, {"fields": ("trade_name", "generic_name", "slug", "product_type")}),
        ("مصرف", {"fields": ("usage", "dosage", "timing")}),
        ("ترکیبات", {"fields": ("composition",)}),
        ("تولیدکننده", {"fields": ("manufacturer", "importer", "country_of_origin")}),
        # The expiry year and the shelf life are for packs that print only a
        # year or "two years after production" (D52); the two dates stay Jalali.
        ("تاریخ‌ها", {"fields": ("production_date", "production_year", "production_month", "expiry_date", "expiry_year", "expiry_month", "shelf_life_months")}),
        ("جست‌وجو", {"fields": ("crops", "pests")}),
        ("وضعیت", {"fields": ("is_available",)}),
    )

    def get_fields(self, request, obj=None):
        fields = super().get_fields(request, obj)
        return fields if obj else [f for f in fields if f != "slug"]

    def get_fieldsets(self, request, obj=None):
        fieldsets = super().get_fieldsets(request, obj)
        if obj:
            return fieldsets
        # Same reasoning as get_fields(): nothing to show for a new row.
        trimmed = []
        for name, options in fieldsets:
            fields = tuple(f for f in options["fields"] if f != "slug")
            trimmed.append((name, {**options, "fields": fields}))
        return trimmed
