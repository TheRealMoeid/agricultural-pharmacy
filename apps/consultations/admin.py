from django.contrib import admin, messages
from django.db.models import Q
from django.utils.html import format_html

from apps.core.jalali import format_jalali_datetime
from apps.core.phone import format_display, to_international
from apps.core.text import normalize_digits, normalize_letters, normalize_text

from .models import ConsultationRequest

Status = ConsultationRequest.Status


@admin.register(ConsultationRequest)
class ConsultationRequestAdmin(admin.ModelAdmin):
    """The staff inbox. Customer details are read-only; staff change status only."""

    list_display = ("created_stamp", "name", "kind", "product", "phone_link", "status")
    list_display_links = ("name",)
    list_filter = ("status", "kind")
    list_select_related = ("product",)
    ordering = ("-status", "-created_at", "-pk")
    search_fields = ("name", "phone", "village_or_address", "message", "product__trade_name")
    actions = ("mark_handled", "mark_new")

    fieldsets = (
        (
            "درخواست",
            {"fields": ("kind", "name", "phone_link", "product", "crop", "village_or_address", "message")},
        ),
        ("پیگیری", {"fields": ("status",)}),
        (
            "اطلاعات ثبت",
            {"fields": ("created_stamp", "notification_status", "notification_detail")},
        ),
    )
    readonly_fields = (
        "kind",
        "name",
        "phone_link",
        "product",
        "crop",
        "village_or_address",
        "message",
        "created_stamp",
        "notification_status",
        "notification_detail",
    )

    def has_add_permission(self, request):
        return False

    @admin.display(description="زمان ثبت", ordering="created_at")
    def created_stamp(self, obj):
        return format_jalali_datetime(obj.created_at)

    @admin.display(description="شماره تماس")
    def phone_link(self, obj):
        number = to_international(obj.phone)
        if not number:
            return obj.phone
        return format_html('<a href="tel:+{}" dir="ltr">{}</a>', number, format_display(obj.phone))

    def get_search_results(self, request, queryset, search_term):
        """Every word has to match somewhere; digits and letters are typed any way."""
        for word in search_term.split():
            match = Q(phone__icontains=normalize_digits(word))
            clean = normalize_text(word)
            if clean:
                match |= (
                    Q(name__icontains=clean)
                    | Q(village_or_address__icontains=clean)
                    | Q(product__trade_name__icontains=clean)
                )
            letters = normalize_letters(word)
            if letters:
                match |= Q(message__icontains=letters)
            queryset = queryset.filter(match)
        return queryset, False

    @admin.action(description="علامت‌گذاری به‌عنوان «رسیدگی شد»", permissions=["change"])
    def mark_handled(self, request, queryset):
        count = queryset.filter(status=Status.NEW).update(status=Status.HANDLED)
        self.message_user(request, f"{count} درخواست «رسیدگی شد» شد.", messages.SUCCESS)

    @admin.action(description="برگرداندن به «جدید»", permissions=["change"])
    def mark_new(self, request, queryset):
        count = queryset.filter(status=Status.HANDLED).update(status=Status.NEW)
        self.message_user(request, f"{count} درخواست به «جدید» برگشت.", messages.SUCCESS)
