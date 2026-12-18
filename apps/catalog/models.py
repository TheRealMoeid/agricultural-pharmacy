"""The reference tables of the catalog: product types, crops and pests.

All three are short lists of names that Habibollah (or Moeid) types in by hand,
so they share the same care about spelling:

- The name is cleaned on save (Arabic yeh and kaf become Persian, spaces are
  tidied) but never "searchified": what is shown stays correctly spelled.
- A comparison key (`name_key`, made by `normalize_for_search()`) is stored next
  to it and has to be unique. This stops "قارچ‌کش" and "قارچکش", or a name typed
  on an Arabic keyboard, from becoming two different entries that search could
  not tell apart.
- The slug is made from the name once, when the row is created, and then stays
  the same, so a link does not break if someone later fixes a spelling.
"""
import calendar

from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models.signals import post_delete
from django.db import transaction
from django.dispatch import receiver
from django.utils.text import slugify

from apps.core.fields import WebPImageField
from apps.core.images import thumb_name, validate_image_upload
from apps.core.text import normalize_for_search, normalize_letters, normalize_text


class ReferenceItem(models.Model):
    """A named entry with a unique, normalized name and an automatic slug."""

    name = models.CharField("نام", max_length=100)
    slug = models.SlugField(
        "شناسه در نشانی",
        max_length=120,
        unique=True,
        allow_unicode=True,
        blank=True,
        help_text="خودکار از نام ساخته می‌شود و با تغییر نام عوض نمی‌شود.",
    )
    # Comparison key of the name. Set in _normalize(), never typed by a person.
    name_key = models.CharField(max_length=300, unique=True, blank=True, editable=False)

    class Meta:
        abstract = True

    def __str__(self):
        return self.name

    def _normalize(self):
        self.name = normalize_text(self.name)
        self.name_key = normalize_for_search(self.name)

    def _unique_slug(self) -> str:
        base = slugify(self.name, allow_unicode=True)[:110] or "item"
        others = type(self)._default_manager.exclude(pk=self.pk)
        slug, number = base, 1
        while others.filter(slug=slug).exists():
            number += 1
            slug = f"{base}-{number}"
        return slug

    def clean(self):
        super().clean()
        typed = self.name
        self._normalize()
        if len(self.name) > self._meta.get_field("name").max_length:
            raise ValidationError({"name": "نام خیلی طولانی است."})
        if not self.name_key:
            if typed:  # only spaces or invisible characters: the field check let it through
                raise ValidationError({"name": "نام را وارد کنید."})
            return  # truly empty: the field itself already reports it
        clash = (
            type(self)._default_manager.filter(name_key=self.name_key)
            .exclude(pk=self.pk)
            .first()
        )
        if clash:
            raise ValidationError({"name": f"«{clash.name}» از قبل ثبت شده است."})

    def validate_unique(self, exclude=None):
        # clean() already checks name_key, with a message a person can read.
        super().validate_unique(exclude={*(exclude or ()), "name_key"})

    def save(self, *args, **kwargs):
        self._normalize()
        if not self.slug:
            self.slug = self._unique_slug()
        super().save(*args, **kwargs)


class SearchTag(ReferenceItem):
    """A reference item that product search also matches by other names."""

    alternate_names = models.TextField(
        "نام‌های دیگر",
        blank=True,
        help_text="هر نام در یک خط. املاهای دیگر و نام‌های محلی که مشتری ممکن است جست‌وجو کند.",
    )

    class Meta:
        abstract = True

    def _normalize(self):
        super()._normalize()
        # One name per line, tidied, without repeats. A line that gives the same
        # search key as the name (or as an earlier line) adds nothing, so it goes.
        seen = {self.name_key}
        lines = []
        for line in self.alternate_names.splitlines():
            line = normalize_text(line)
            key = normalize_for_search(line)
            if key and key not in seen:
                seen.add(key)
                lines.append(line)
        self.alternate_names = "\n".join(lines)

    @property
    def alternate_name_list(self) -> list[str]:
        return [line.strip() for line in self.alternate_names.splitlines() if line.strip()]

    def search_keys(self) -> set[str]:
        """Every comparison key this entry answers to: its name and alternates."""
        keys = {normalize_for_search(self.name)}
        keys.update(normalize_for_search(name) for name in self.alternate_name_list)
        keys.discard("")
        return keys


class ProductType(ReferenceItem):
    """Fungicide, insecticide, herbicide, biological, booster fertilizer, ..."""

    order = models.PositiveSmallIntegerField(
        "ترتیب نمایش",
        default=0,
        help_text="عدد کمتر یعنی بالاتر در فهرست.",
    )

    class Meta:
        ordering = ["order", "name"]
        verbose_name = "نوع محصول"
        verbose_name_plural = "انواع محصول"


class Crop(SearchTag):
    """A plant a product is used on: wheat, rapeseed, citrus, ..."""

    class Meta:
        ordering = ["name"]
        verbose_name = "گیاه"
        verbose_name_plural = "گیاهان"


class Pest(SearchTag):
    """What a product is used against: a pest, a disease or a weed."""

    class Meta:
        ordering = ["name"]
        verbose_name = "آفت / بیماری / علف هرز"
        verbose_name_plural = "آفات، بیماری‌ها و علف‌های هرز"


def product_photo_path(instance: "Product", filename: str) -> str:
    # `filename` is already a random name ending in .webp, made by
    # WebPImageField (see apps/core/images.py), so a flat folder is enough.
    return f"products/{filename}"


def add_months(date, months: int):
    """The date `months` calendar months after `date`.

    A day that does not exist in the target month moves back to its last day
    (31 January plus one month is the end of February).
    """
    index = date.year * 12 + (date.month - 1) + months
    year, month = divmod(index, 12)
    month += 1
    day = min(date.day, calendar.monthrange(year, month)[1])
    return date.replace(year=year, month=month, day=day)


def _partial_text(year, month) -> str:
    """Return a year/month string, a year-only string, or an empty string."""
    if year is None:
        return ""
    return f"{year}/{month:02d}" if month is not None else str(year)


class Product(models.Model):
    """A single product in the catalog.

    No price and no quantity (D7, confirmed requirements): Habibollah only
    flips `is_available`. Production and expiry dates are optional and, if
    both are empty, no date line is shown anywhere (D7) rather than hiding
    the product.

    Manufacturer and country of origin are required plain-text fields, one
    per product (D6). The importer is optional since D52: a product made in
    Iran has none.

    Product images live in the related ProductImage collection. The `photo`
    property below remains as a small Python compatibility adapter for older
    scripts that passed `photo=` to Product; it is not a database field or an
    admin field. New code should create ProductImage rows directly.
    """

    trade_name = models.CharField("نام تجاری", max_length=200)
    generic_name = models.CharField(
        "نام عمومی (ماده مؤثره)",
        max_length=200,
        help_text="نام ماده مؤثره، مثلاً «مانکوزب».",
    )
    slug = models.SlugField(
        "شناسه در نشانی",
        max_length=220,
        unique=True,
        allow_unicode=True,
        blank=True,
        help_text="خودکار از نام تجاری ساخته می‌شود و با تغییر نام عوض نمی‌شود.",
    )

    product_type = models.ForeignKey(
        ProductType,
        verbose_name="نوع محصول",
        on_delete=models.PROTECT,
        related_name="products",
    )

    usage = models.TextField("موارد مصرف", blank=True)
    composition = models.TextField(
        "ترکیبات و تجزیه ضمانت‌شده",
        blank=True,
        help_text="هر ترکیب یا درصد در یک خط، همان‌طور که روی بسته نوشته شده. مثلاً: پتاسیم محلول در آب 40%.",
    )
    dosage = models.TextField(
        "میزان مصرف",
        blank=True,
        help_text="هر روش مصرف یا گروه محصول در یک خط، با واحد روی بسته. برای بازه عددی از «تا» استفاده کنید، مثلاً: ۴ تا ۶ کیلوگرم در هکتار.",
    )
    timing = models.CharField("زمان مصرف", max_length=200, blank=True)

    manufacturer = models.CharField("شرکت تولیدکننده", max_length=150)
    importer = models.CharField(
        "شرکت واردکننده",
        max_length=150,
        blank=True,
        help_text="اگر محصول ساخت داخل است، خالی بگذارید.",
    )
    country_of_origin = models.CharField("کشور سازنده", max_length=100)

    production_date = models.DateField(
        "تاریخ تولید",
        null=True,
        blank=True,
        help_text="\u062a\u0627\u0631\u06cc\u062e \u06a9\u0627\u0645\u0644 \u0628\u0647 \u062a\u0642\u0648\u06cc\u0645 \u0634\u0645\u0633\u06cc\u061b \u0627\u06af\u0631 \u0631\u0648\u06cc \u0628\u0633\u062a\u0647 \u0641\u0642\u0637 \u0633\u0627\u0644 \u06cc\u0627 \u0633\u0627\u0644 \u0648 \u0645\u0627\u0647 \u0645\u06cc\u0644\u0627\u062f\u06cc \u062f\u0631\u062c \u0634\u062f\u0647\u060c \u0627\u06cc\u0646 \u0641\u06cc\u0644\u062f \u0631\u0627 \u062e\u0627\u0644\u06cc \u0628\u06af\u0630\u0627\u0631\u06cc\u062f \u0648 \u0641\u06cc\u0644\u062f\u0647\u0627\u06cc \u0633\u0627\u0644 \u0648 \u0645\u0627\u0647 \u0631\u0627 \u062a\u06a9\u0645\u06cc\u0644 \u06a9\u0646\u06cc\u062f.",
    )
    production_year = models.PositiveSmallIntegerField(
        "\u0633\u0627\u0644 \u062a\u0648\u0644\u06cc\u062f (\u0645\u06cc\u0644\u0627\u062f\u06cc)",
        null=True,
        blank=True,
        validators=[MinValueValidator(2000), MaxValueValidator(2100)],
        help_text="\u0633\u0627\u0644 \u0645\u06cc\u0644\u0627\u062f\u06cc \u062a\u0648\u0644\u06cc\u062f\u060c \u0645\u062b\u0644\u0627\u064b 2026. \u0641\u0642\u0637 \u0648\u0642\u062a\u06cc \u062a\u0627\u0631\u06cc\u062e \u06a9\u0627\u0645\u0644 \u062a\u0648\u0644\u06cc\u062f \u0631\u0627 \u0646\u062f\u0627\u0631\u06cc\u062f.",
    )
    production_month = models.PositiveSmallIntegerField(
        "\u0645\u0627\u0647 \u062a\u0648\u0644\u06cc\u062f (\u0645\u06cc\u0644\u0627\u062f\u06cc)",
        null=True,
        blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(12)],
        help_text="\u0627\u062e\u062a\u06cc\u0627\u0631\u06cc\u061b \u0634\u0645\u0627\u0631\u0647 \u0645\u0627\u0647 \u0645\u06cc\u0644\u0627\u062f\u06cc \u0627\u0632 1 \u062a\u0627 12. \u0645\u0627\u0647 \u0628\u062f\u0648\u0646 \u0633\u0627\u0644 \u0645\u0639\u0646\u06cc \u0646\u062f\u0627\u0631\u062f.",
    )
    expiry_date = models.DateField(
        "تاریخ انقضا",
        null=True,
        blank=True,
        help_text="\u062a\u0627\u0631\u06cc\u062e \u06a9\u0627\u0645\u0644 \u0628\u0647 \u062a\u0642\u0648\u06cc\u0645 \u0634\u0645\u0633\u06cc\u061b \u0627\u06af\u0631 \u0631\u0648\u06cc \u0628\u0633\u062a\u0647 \u0641\u0642\u0637 \u0633\u0627\u0644 \u06cc\u0627 \u0633\u0627\u0644 \u0648 \u0645\u0627\u0647 \u0645\u06cc\u0644\u0627\u062f\u06cc \u062f\u0631\u062c \u0634\u062f\u0647\u060c \u0627\u06cc\u0646 \u0641\u06cc\u0644\u062f \u0631\u0627 \u062e\u0627\u0644\u06cc \u0628\u06af\u0630\u0627\u0631\u06cc\u062f \u0648 \u0641\u06cc\u0644\u062f\u0647\u0627\u06cc \u0633\u0627\u0644 \u0648 \u0645\u0627\u0647 \u0631\u0627 \u062a\u06a9\u0645\u06cc\u0644 \u06a9\u0646\u06cc\u062f.",
    )

    expiry_year = models.PositiveSmallIntegerField(
        "سال انقضا (میلادی)",
        null=True,
        blank=True,
        validators=[MinValueValidator(2000), MaxValueValidator(2100)],
        help_text="فقط وقتی روی بسته فقط سال نوشته شده، مثلاً 2028. سال میلادی بنویسید، نه شمسی. اگر تاریخ انقضای کامل را وارد کنید، این لازم نیست.",
    )
    expiry_month = models.PositiveSmallIntegerField(
        "\u0645\u0627\u0647 \u0627\u0646\u0642\u0636\u0627 (\u0645\u06cc\u0644\u0627\u062f\u06cc)",
        null=True,
        blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(12)],
        help_text="\u0627\u062e\u062a\u06cc\u0627\u0631\u06cc\u061b \u0634\u0645\u0627\u0631\u0647 \u0645\u0627\u0647 \u0645\u06cc\u0644\u0627\u062f\u06cc \u0627\u0632 1 \u062a\u0627 12. \u0645\u0627\u0647 \u0628\u062f\u0648\u0646 \u0633\u0627\u0644 \u0645\u0639\u0646\u06cc \u0646\u062f\u0627\u0631\u062f.",
    )
    shelf_life_months = models.PositiveSmallIntegerField(
        "مدت اعتبار پس از تولید (ماه)",
        null=True,
        blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(120)],
        help_text="وقتی روی بسته نوشته «دو سال پس از تولید»، عدد 24 را بنویسید. اگر تاریخ تولید هم وارد شده باشد، تاریخ انقضا خودکار حساب و نمایش داده می‌شود.",
    )

    is_available = models.BooleanField("موجود است", default=True)

    crops = models.ManyToManyField(Crop, verbose_name="گیاهان", blank=True, related_name="products")
    pests = models.ManyToManyField(
        Pest, verbose_name="آفات / بیماری‌ها / علف‌های هرز", blank=True, related_name="products"
    )

    created_at = models.DateTimeField("تاریخ ثبت", auto_now_add=True)
    updated_at = models.DateTimeField("آخرین تغییر", auto_now=True)

    class Meta:
        ordering = ["trade_name"]
        verbose_name = "محصول"
        verbose_name_plural = "محصولات"

    def __str__(self):
        return self.trade_name

    def _normalize(self):
        self.trade_name = normalize_text(self.trade_name)
        self.generic_name = normalize_text(self.generic_name)
        self.manufacturer = normalize_text(self.manufacturer)
        self.importer = normalize_text(self.importer)
        self.country_of_origin = normalize_text(self.country_of_origin)
        self.timing = normalize_text(self.timing)
        # usage, composition and dosage can be multi-line, so only the letters
        # are unified and the ends trimmed; line breaks inside are left as typed
        # (normalize_text() would flatten them).
        self.usage = normalize_letters(self.usage)
        self.composition = normalize_letters(self.composition).strip()
        self.dosage = normalize_letters(self.dosage).strip()

    def _unique_slug(self) -> str:
        base = slugify(self.trade_name, allow_unicode=True)[:210] or "product"
        others = Product._default_manager.exclude(pk=self.pk)
        slug, number = base, 1
        while others.filter(slug=slug).exists():
            number += 1
            slug = f"{base}-{number}"
        return slug

    def _earliest_production(self):
        """Earliest possible production year/month from the available data."""
        if self.production_date:
            return (self.production_date.year, self.production_date.month)
        if self.production_year is not None:
            month = self.production_month if self.production_month is not None else 1
            return (self.production_year, month)
        return None

    def _latest_expiry(self):
        """Latest possible expiry year/month from the available data."""
        if self.expiry_date:
            return (self.expiry_date.year, self.expiry_date.month)
        if self.expiry_year is not None:
            month = self.expiry_month if self.expiry_month is not None else 12
            return (self.expiry_year, month)
        return None

    def clean(self):
        super().clean()
        self._normalize()
        errors = {}
        if self.production_date and self.expiry_date and self.expiry_date <= self.production_date:
            errors["expiry_date"] = "\u062a\u0627\u0631\u06cc\u062e \u0627\u0646\u0642\u0636\u0627 \u0628\u0627\u06cc\u062f \u0628\u0639\u062f \u0627\u0632 \u062a\u0627\u0631\u06cc\u062e \u062a\u0648\u0644\u06cc\u062f \u0628\u0627\u0634\u062f."

        for prefix, label in (
            ("production", "\u062a\u0648\u0644\u06cc\u062f"),
            ("expiry", "\u0627\u0646\u0642\u0636\u0627"),
        ):
            date = getattr(self, f"{prefix}_date")
            year = getattr(self, f"{prefix}_year")
            month = getattr(self, f"{prefix}_month")

            if month is not None and year is None:
                errors[f"{prefix}_month"] = (
                    f"\u0645\u0627\u0647 \u0628\u062f\u0648\u0646 \u0633\u0627\u0644 \u0645\u0639\u0646\u06cc \u0646\u062f\u0627\u0631\u062f. "
                    f"\u0633\u0627\u0644 {label} \u0631\u0627 \u0647\u0645 \u0648\u0627\u0631\u062f \u06a9\u0646\u06cc\u062f."
                )
            elif date and year is not None and date.year != year:
                errors[f"{prefix}_year"] = (
                    f"\u0633\u0627\u0644 {label} \u0628\u0627 \u062a\u0627\u0631\u06cc\u062e {label} "
                    f"\u0645\u0637\u0627\u0628\u0642\u062a \u0646\u062f\u0627\u0631\u062f."
                )
            elif date and month is not None and date.month != month:
                errors[f"{prefix}_month"] = (
                    f"\u0645\u0627\u0647 {label} \u0628\u0627 \u062a\u0627\u0631\u06cc\u062e {label} "
                    f"\u0645\u0637\u0627\u0628\u0642\u062a \u0646\u062f\u0627\u0631\u062f."
                )

        earliest = self._earliest_production()
        latest = self._latest_expiry()
        if earliest and latest and latest < earliest:
            key = "expiry_date" if self.expiry_date else "expiry_year"
            errors.setdefault(
                key,
                "\u0627\u0646\u0642\u0636\u0627 \u0646\u0645\u06cc\u200c\u062a\u0648\u0627\u0646\u062f \u067e\u06cc\u0634 \u0627\u0632 \u062a\u0648\u0644\u06cc\u062f \u0628\u0627\u0634\u062f.",
            )

        # Backwards compatibility only: older local scripts may still pass a
        # `photo=` upload to Product. Validate it with the same image pipeline.
        pending_photo = getattr(self, "_pending_photo_upload", None)
        if pending_photo is not None:
            try:
                validate_image_upload(pending_photo)
            except ValidationError as exc:
                errors["photo"] = exc.messages
        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        self._normalize()
        if not self.slug:
            self.slug = self._unique_slug()
        pending_photo = getattr(self, "_pending_photo_upload", None)
        super().save(*args, **kwargs)
        if pending_photo is not None:
            primary = self.primary_image
            if primary is None:
                ProductImage.objects.create(product=self, image=pending_photo, order=0)
            else:
                primary.image = pending_photo
                primary.save(update_fields=["image"])
            self._pending_photo_upload = None

    @property
    def primary_image(self):
        """The first image in the configured gallery order, or None."""
        images = self.images.all()
        return images[0] if images else None

    @property
    def photo(self):
        """Compatibility alias for the primary image's ImageFieldFile.

        This is deliberately not a model field: it cannot be used in ORM
        lookups. New code should use `primary_image` or `images`.
        """
        primary = self.primary_image
        return primary.image if primary else None

    @photo.setter
    def photo(self, value):
        self._pending_photo_upload = value

    @property
    def has_dates(self) -> bool:
        return bool(
            self.production_date
            or self.production_year
            or self.production_month
            or self.expiry_date
            or self.expiry_year
            or self.expiry_month
            or self.shelf_life_months
        )

    @property
    def production_partial_text(self) -> str:
        """Year or year/month printed on the product package."""
        return _partial_text(self.production_year, self.production_month)

    @property
    def expiry_partial_text(self) -> str:
        """Expiry year or year/month printed on the product package."""
        return _partial_text(self.expiry_year, self.expiry_month)

    @property
    def computed_expiry_date(self):
        """Production date plus the shelf life, when there is no expiry date of its own."""
        if self.expiry_date is None and self.production_date and self.shelf_life_months:
            return add_months(self.production_date, self.shelf_life_months)
        return None

    @property
    def shelf_life_text(self) -> str:
        """"2 سال" or "18 ماه" (ASCII digits; templates turn them into Persian ones)."""
        months = self.shelf_life_months
        if not months:
            return ""
        if months % 12 == 0:
            return f"{months // 12} سال"
        return f"{months} ماه"


class ProductImage(models.Model):
    """One processed photograph in a product's ordered gallery."""

    MAX_IMAGES_PER_PRODUCT = 6

    product = models.ForeignKey(
        Product,
        verbose_name="محصول",
        on_delete=models.CASCADE,
        related_name="images",
    )
    image = WebPImageField(
        "تصویر",
        upload_to=product_photo_path,
        max_side=800,
        quality=80,
        max_bytes=50_000,
        thumb_side=320,
        thumb_max_bytes=12_000,
        help_text="تصویر jpg، png یا webp تا ۱۰ مگابایت. تصویر به WebP کم‌حجم تبدیل می‌شود.",
    )
    order = models.PositiveSmallIntegerField(
        "ترتیب نمایش",
        default=0,
        help_text="عدد کمتر زودتر نمایش داده می‌شود؛ تصویر با کمترین عدد، تصویر اصلی است.",
    )

    class Meta:
        ordering = ["order", "pk"]
        verbose_name = "تصویر محصول"
        verbose_name_plural = "تصاویر محصول"

    def __str__(self):
        return f"{self.product.trade_name} — {self.order + 1}"

    def save(self, *args, **kwargs):
        old_name = None
        with transaction.atomic():
            if self.pk:
                old_name = type(self)._default_manager.filter(pk=self.pk).values_list("image", flat=True).first()
            elif self.product_id:
                # Lock the parent while checking the per-product count, so two
                # concurrent uploads cannot both take the sixth slot.
                Product.objects.select_for_update().only("pk").get(pk=self.product_id)
                existing = type(self)._default_manager.filter(product_id=self.product_id).count()
                if existing >= self.MAX_IMAGES_PER_PRODUCT:
                    raise ValidationError(
                        f"هر محصول حداکثر می‌تواند {self.MAX_IMAGES_PER_PRODUCT} تصویر داشته باشد."
                    )

            super().save(*args, **kwargs)

        # Replacing an image creates a new random WebP file. Delete the old
        # main/thumbnail pair only after the database change has committed.
        update_fields = kwargs.get("update_fields")
        image_was_saved = update_fields is None or "image" in update_fields
        if old_name and image_was_saved and old_name != self.image.name:
            storage = self.image.storage

            def remove_previous_files():
                if self.image.field.thumb_side:
                    storage.delete(thumb_name(old_name))
                storage.delete(old_name)

            transaction.on_commit(remove_previous_files)


@receiver(post_delete, sender=ProductImage)
def delete_product_image_files(sender, instance, **kwargs):
    """Remove a gallery image and its thumbnail after the row is committed deleted."""
    if not instance.image:
        return

    storage = instance.image.storage
    image_name = instance.image.name
    thumbnail_name = instance.image.thumb_name if instance.image.field.thumb_side else None

    def remove_files():
        if thumbnail_name:
            storage.delete(thumbnail_name)
        storage.delete(image_name)

    transaction.on_commit(remove_files)
